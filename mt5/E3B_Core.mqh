//+------------------------------------------------------------------+
//|                                                   E3B_Core.mqh   |
//|  Frozen E3-B signal logic, ported 1:1 from the Python live bot.   |
//|                                                                  |
//|  Source of truth (repo dino835/fx-backtester, main 95dfc8e):       |
//|    fxbt/signals/e3b.py      session_hunts(), sig_e3(), _anchor()   |
//|    scripts/e1_prereg.py     asia_ohlc, rejection_ok, bos_ok        |
//|    scripts/e2_prereg.py     cap_ok, correct_half, working range,   |
//|                             last_m15_swings                        |
//|    scripts/e1_htf_prereg.py d1_ema_dir (last COMPLETED D1 bar)    |
//|    fxbt/live/scan.py        entry = fill, TP = 1R reference        |
//|                                                                  |
//|  SIGNALS ONLY. This file never trades. It has no OrderSend/CTrade.|
//|  Cell E3-B: D1 EMA50/200 filter ON, stop = sweep +/- 0.15*ATR14,  |
//|  entry mode "market", no refinements.                            |
//|                                                                  |
//|  Conventions (identical to the Python):                          |
//|   * Bars are M5, closed bars only, Saturday/Sunday (UTC) dropped. |
//|   * All session logic runs on UTC converted to New York / London |
//|     wall clock with each region's own DST rules.                 |
//|   * Signal at bar j+1 is only known when bar j+1 has CLOSED      |
//|     (the Python re-checks cap, ATR and stop on the fill bar).     |
//|     entry = OPEN of bar j+1 (zero-cost fill, as in the bot).      |
//+------------------------------------------------------------------+

#define E3_SESS_AS 0
#define E3_SESS_LN 1
#define E3_SESS_NY 2

#define E3_MAX_LEGS   4        // MAX_LEGS: legs per NY day, across sessions
#define E3_CAP_P      0.15     // CAP_P
#define E3_CAP_Y      0.35     // CAP_Y
#define E3_STOP_ATR   0.15     // E3-B stop_atr
#define E3_ATR_N      14

const double E3_NA = 1.0e300;  // "not a number" marker (Python NaN)

//--- one signal --------------------------------------------------------
struct E3Sig
  {
   int      side;      // +1 buy, -1 sell
   int      sess;      // E3_SESS_*
   int      bar;       // index into the core bar arrays (fill bar j+1)
   long     barUtc;    // UTC seconds, open time of the fill bar
   long     barSrv;    // server-time seconds, open time of the fill bar
   double   entry;
   double   sl;
   double   tp;        // 1R reference target (E3_TpR * risk)
   double   atr;
   double   sweepExt;
   int      dayId;     // NY day key (days since 1970-01-01 of the hunt's NY date)
   long     flatUtc;   // session flatten time (UTC seconds)
   bool     rejection; // true = rejection candle, false = BOS
  };

//--- one hunt box (for drawing) ---------------------------------------
struct E3Box
  {
   int      sess;
   long     tStartSrv;
   long     tEndSrv;
   double   hi;
   double   lo;
  };

//--- configuration -----------------------------------------------------
int    g_srvBase = 0;      // server UTC offset in SECONDS (winter / standard time)
int    g_srvDst  = 0;      // 0 fixed, 1 +1h during EU DST (HeadWay), 2 +1h during US DST
double g_tpR     = 1.0;    // TP in R (the live bot's "1R reference target")

//--- M5 book (UTC, weekdays only, closed bars only) ---------------------
int      g_n = 0;
long     g_t[];            // UTC open time
long     g_srvT[];         // server open time
double   g_o[];
double   g_h[];
double   g_l[];
double   g_c[];
double   g_atr[];
double   g_swH[];          // confirmed swing high (M5, left=2 right=2), NA if none
double   g_swL[];
int      g_nyM[];          // minute of day, New York wall clock
int      g_lonM[];         // minute of day, London wall clock
long     g_lonD[];         // London local date (days since 1970)
long     g_nyD[];          // New York local date

//--- M15 resample (for last_m15_swings) --------------------------------
int      g_n15 = 0;
long     g_t15[];
double   g_h15[];
double   g_l15[];
double   g_sh15[];
double   g_sl15[];

//--- D1 (UTC days, weekdays only) ---------------------------------------
int      g_nd = 0;
long     g_dT[];           // UTC midnight of the day
double   g_dC[];
double   g_dE50[];
double   g_dE200[];
string   g_d1Sym = "";
long     g_d1Day = -1;     // UTC day number the cache was built for

//--- hunts ---------------------------------------------------------------
int      g_nh = 0;
int      g_hSess[];
int      g_hA[];
int      g_hZ[];
int      g_hCut[];
long     g_hDay[];

//--- per-day state (n legs, used fill bars) ------------------------------
int      g_ndKey = 0;
long     g_dkKey[];
int      g_dkN[];
int      g_nUsed = 0;
long     g_usedDay[];
int      g_usedBar[];

//--- outputs -----------------------------------------------------------
int      g_nSig = 0;
E3Sig    g_sig[];
int      g_nBox = 0;
E3Box    g_box[];
string   g_err = "";

//+------------------------------------------------------------------+
//| helpers                                                           |
//+------------------------------------------------------------------+
bool E3_Ok(const double x)
  {
   return(x < 1.0e299 && x > -1.0e299);
  }

long E3_FloorDiv(const long a, const long b)
  {
   long q = a / b;
   if((a % b != 0) && ((a < 0) != (b < 0)))
      q--;
   return(q);
  }

long E3_FloorMod(const long a, const long b)
  {
   return(a - E3_FloorDiv(a, b) * b);
  }

// days since 1970-01-01 for a civil date (proleptic Gregorian)
long E3_DaysFromCivil(int y, const int m, const int d)
  {
   if(m <= 2)
      y -= 1;
   long era = (y >= 0 ? y : y - 399) / 400;
   long yoe = y - era * 400;
   long mp  = (m > 2 ? m - 3 : m + 9);
   long doy = (153 * mp + 2) / 5 + d - 1;
   long doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
   return(era * 146097 + doe - 719468);
  }

void E3_CivilFromDays(long z, int &y, int &m, int &d)
  {
   z += 719468;
   long era = (z >= 0 ? z : z - 146096) / 146097;
   long doe = z - era * 146097;
   long yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
   long yy  = yoe + era * 400;
   long doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
   long mp  = (5 * doy + 2) / 153;
   d = (int)(doy - (153 * mp + 2) / 5 + 1);
   m = (int)(mp < 10 ? mp + 3 : mp - 9);
   y = (int)(yy + (m <= 2 ? 1 : 0));
  }

// 0 = Monday ... 6 = Sunday (same as pandas day_of_week)
int E3_Dow(const long days)
  {
   return((int)E3_FloorMod(days + 3, 7));
  }

long E3_YearOfUtc(const long utc)
  {
   int y, m, d;
   E3_CivilFromDays(E3_FloorDiv(utc, 86400), y, m, d);
   return(y);
  }

long E3_NthSundayOnOrAfter(const int y, const int m, const int d)
  {
   long dd = E3_DaysFromCivil(y, m, d);
   int  dw = E3_Dow(dd);                 // Sunday = 6
   return(dd + (long)((6 - dw + 7) % 7));
  }

long E3_LastSunday(const int y, const int m, const int lastDay)
  {
   long dd = E3_DaysFromCivil(y, m, lastDay);
   int  dw = E3_Dow(dd);
   return(dd - (long)((dw - 6 + 7) % 7));
  }

// US DST: 2nd Sunday of March 02:00 EST (07:00Z) -> 1st Sunday of November 02:00 EDT (06:00Z)
bool E3_UsDst(const long utc)
  {
   int y = (int)E3_YearOfUtc(utc);
   long s = E3_NthSundayOnOrAfter(y, 3, 8) * 86400 + 7 * 3600;
   long e = E3_NthSundayOnOrAfter(y, 11, 1) * 86400 + 6 * 3600;
   return(utc >= s && utc < e);
  }

// EU/UK DST: last Sunday of March 01:00Z -> last Sunday of October 01:00Z
bool E3_EuDst(const long utc)
  {
   int y = (int)E3_YearOfUtc(utc);
   long s = E3_LastSunday(y, 3, 31) * 86400 + 3600;
   long e = E3_LastSunday(y, 10, 31) * 86400 + 3600;
   return(utc >= s && utc < e);
  }

long E3_NyOffset(const long utc)  { return(E3_UsDst(utc) ? -4 * 3600 : -5 * 3600); }
long E3_LonOffset(const long utc) { return(E3_EuDst(utc) ?  3600 : 0); }

// New York wall-clock seconds-of-epoch (local) -> UTC. Local times used here are never in the 01:00-03:00 gap.
long E3_NyLocalToUtc(const long localSecs)
  {
   long u = localSecs + 5 * 3600;
   if(E3_UsDst(u))
      u = localSecs + 4 * 3600;
   return(u);
  }

long E3_NyMidnightUtc(const long nyDay)
  {
   return(E3_NyLocalToUtc(nyDay * 86400));
  }

//--- server time <-> UTC --------------------------------------------------
void E3_ConfigureTime(const int baseOffsetSeconds, const int dstMode)
  {
   g_srvBase = baseOffsetSeconds;
   g_srvDst  = dstMode;
  }

long E3_SrvOffsetAtUtc(const long utc)
  {
   long off = g_srvBase;
   if(g_srvDst == 1 && E3_EuDst(utc))
      off += 3600;
   else
      if(g_srvDst == 2 && E3_UsDst(utc))
         off += 3600;
   return(off);
  }

long E3_SrvToUtc(const long srv)
  {
   long u = srv - g_srvBase;
   long off = E3_SrvOffsetAtUtc(u);
   return(srv - off);
  }

long E3_UtcToSrv(const long utc)
  {
   return(utc + E3_SrvOffsetAtUtc(utc));
  }

//| Detect the CURRENT server offset (seconds, rounded to 30 min).    |
//| Returns false in the tester or if the PC clock looks wrong.       |
bool E3_DetectServerOffset(int &offsetSeconds)
  {
   if(MQLInfoInteger(MQL_TESTER) != 0)
      return(false);
   long gmt = (long)TimeGMT();
   long srv = (long)TimeTradeServer();
   if(gmt <= 0 || srv <= 0)
      return(false);
   long diff = srv - gmt;
   long r = (long)MathRound((double)diff / 1800.0) * 1800;
   if(r < -14 * 3600 || r > 14 * 3600)
      return(false);
   offsetSeconds = (int)r;
   return(true);
  }

//| Given the CURRENT offset and the DST scheme, return the standard  |
//| (winter) base offset so history before/after a DST change maps.   |
int E3_BaseFromCurrent(const int currentSeconds, const int dstMode)
  {
   long nowUtc = (long)TimeGMT();
   bool dstNow = false;
   if(dstMode == 1)
      dstNow = E3_EuDst(nowUtc);
   else
      if(dstMode == 2)
         dstNow = E3_UsDst(nowUtc);
   return(currentSeconds - (dstNow ? 3600 : 0));
  }

//+------------------------------------------------------------------+
//| search helpers over sorted long arrays                            |
//+------------------------------------------------------------------+
// first index with arr[i] >= v  (numpy searchsorted side="left")
int E3_LowerBound(const long &arr[], const int n, const long v)
  {
   int lo = 0, hi = n;
   while(lo < hi)
     {
      int mid = (lo + hi) / 2;
      if(arr[mid] < v)
         lo = mid + 1;
      else
         hi = mid;
     }
   return(lo);
  }

// first index with arr[i] > v   (numpy searchsorted side="right")
int E3_UpperBound(const long &arr[], const int n, const long v)
  {
   int lo = 0, hi = n;
   while(lo < hi)
     {
      int mid = (lo + hi) / 2;
      if(arr[mid] <= v)
         lo = mid + 1;
      else
         hi = mid;
     }
   return(lo);
  }

//+------------------------------------------------------------------+
//| load M5 (closed bars only, UTC weekdays only)                     |
//+------------------------------------------------------------------+
bool E3_LoadM5(const string sym, const int days)
  {
   MqlRates r[];
   ArraySetAsSeries(r, false);
   int want = days * 288 + 800;
   int got = CopyRates(sym, PERIOD_M5, 0, want, r);
   if(got < 120)
     {
      g_err = "M5 history not available yet for " + sym + " (got " + IntegerToString(got) + ")";
      return(false);
     }
   long nowSrv = (long)TimeTradeServer();
   ArrayResize(g_t, got);
   ArrayResize(g_srvT, got);
   ArrayResize(g_o, got);
   ArrayResize(g_h, got);
   ArrayResize(g_l, got);
   ArrayResize(g_c, got);
   int n = 0;
   for(int k = 0; k < got; k++)
     {
      long srv = (long)r[k].time;
      if(srv + 300 > nowSrv)
         continue;                       // bar still forming: closed bars only
      long u = E3_SrvToUtc(srv);
      long day = E3_FloorDiv(u, 86400);
      if(E3_Dow(day) >= 5)
         continue;                       // weekdays only, like the Python
      if(n > 0 && u <= g_t[n - 1])
         continue;
      g_t[n] = u;
      g_srvT[n] = srv;
      g_o[n] = r[k].open;
      g_h[n] = r[k].high;
      g_l[n] = r[k].low;
      g_c[n] = r[k].close;
      n++;
     }
   g_n = n;
   if(n < 120)
     {
      g_err = "too few closed M5 bars";
      return(false);
     }
   return(true);
  }

//+------------------------------------------------------------------+
//| derived arrays: ATR, swings, wall clocks, M15                     |
//+------------------------------------------------------------------+
void E3_BuildDerived()
  {
   int n = g_n;
   ArrayResize(g_atr, n);
   ArrayResize(g_swH, n);
   ArrayResize(g_swL, n);
   ArrayResize(g_nyM, n);
   ArrayResize(g_lonM, n);
   ArrayResize(g_lonD, n);
   ArrayResize(g_nyD, n);

   // Wilder ATR(14): seeded with the mean of the first 14 true ranges (indicators.wilder_atr_np)
   double tr0 = 0.0;
   for(int i = 0; i < n; i++)
     {
      double pc = (i == 0 ? g_c[0] : g_c[i - 1]);
      double tr = MathMax(g_h[i] - g_l[i], MathMax(MathAbs(g_h[i] - pc), MathAbs(g_l[i] - pc)));
      g_atr[i] = E3_NA;
      if(i < E3_ATR_N)
        {
         tr0 += tr;
         if(i == E3_ATR_N - 1)
            g_atr[i] = tr0 / E3_ATR_N;
        }
      else
         g_atr[i] = (g_atr[i - 1] * (E3_ATR_N - 1) + tr) / E3_ATR_N;
     }

   // confirmed_swings(h, l, left=2, right=2): value placed at i+right
   for(int i = 0; i < n; i++)
     {
      g_swH[i] = E3_NA;
      g_swL[i] = E3_NA;
     }
   for(int i = 2; i < n - 2; i++)
     {
      double mh = MathMax(g_h[i - 2], g_h[i - 1]);
      double mh2 = MathMax(g_h[i + 1], g_h[i + 2]);
      if(g_h[i] > mh && g_h[i] > mh2)
         g_swH[i + 2] = g_h[i];
      double ml = MathMin(g_l[i - 2], g_l[i - 1]);
      double ml2 = MathMin(g_l[i + 1], g_l[i + 2]);
      if(g_l[i] < ml && g_l[i] < ml2)
         g_swL[i + 2] = g_l[i];
     }

   for(int i = 0; i < n; i++)
     {
      long u = g_t[i];
      long ny = u + E3_NyOffset(u);
      long lo = u + E3_LonOffset(u);
      g_nyM[i]  = (int)(E3_FloorMod(ny, 86400) / 60);
      g_lonM[i] = (int)(E3_FloorMod(lo, 86400) / 60);
      g_nyD[i]  = E3_FloorDiv(ny, 86400);
      g_lonD[i] = E3_FloorDiv(lo, 86400);
     }

   // M15 resample, label=left, closed=left, empty groups dropped
   ArrayResize(g_t15, n);
   ArrayResize(g_h15, n);
   ArrayResize(g_l15, n);
   ArrayResize(g_sh15, n);
   ArrayResize(g_sl15, n);
   int m = 0;
   for(int i = 0; i < n; i++)
     {
      long key = E3_FloorDiv(g_t[i], 900) * 900;
      if(m > 0 && g_t15[m - 1] == key)
        {
         g_h15[m - 1] = MathMax(g_h15[m - 1], g_h[i]);
         g_l15[m - 1] = MathMin(g_l15[m - 1], g_l[i]);
        }
      else
        {
         g_t15[m] = key;
         g_h15[m] = g_h[i];
         g_l15[m] = g_l[i];
         m++;
        }
     }
   g_n15 = m;
   for(int i = 0; i < m; i++)
     {
      g_sh15[i] = E3_NA;
      g_sl15[i] = E3_NA;
     }
   for(int i = 1; i < m - 1; i++)       // confirmed_swings(left=1, right=1)
     {
      if(g_h15[i] > g_h15[i - 1] && g_h15[i] > g_h15[i + 1])
         g_sh15[i + 1] = g_h15[i];
      if(g_l15[i] < g_l15[i - 1] && g_l15[i] < g_l15[i + 1])
         g_sl15[i + 1] = g_l15[i];
     }
  }

//+------------------------------------------------------------------+
//| D1: UTC-day closes from H1, EMA50/EMA200 (pandas ewm adjust=False)|
//+------------------------------------------------------------------+
bool E3_BuildD1(const string sym, const int days, const long lastBarUtc)
  {
   long today = E3_FloorDiv(lastBarUtc, 86400);
   if(g_d1Sym == sym && g_d1Day == today && g_nd > 0)
      return(true);
   MqlRates r[];
   ArraySetAsSeries(r, false);
   int want = days * 24 + 48;
   int got = CopyRates(sym, PERIOD_H1, 0, want, r);
   if(got < 24 * 40)
     {
      g_err = "H1 history not available yet for the D1 filter (got " + IntegerToString(got) + ")";
      return(false);
     }
   long nowSrv = (long)TimeTradeServer();
   ArrayResize(g_dT, got);
   ArrayResize(g_dC, got);
   ArrayResize(g_dE50, got);
   ArrayResize(g_dE200, got);
   int nd = 0;
   long lastDay = -1;
   for(int k = 0; k < got; k++)
     {
      long srv = (long)r[k].time;
      if(srv + 3600 > nowSrv)
         continue;                        // forming H1 bar
      long u = E3_SrvToUtc(srv);
      long day = E3_FloorDiv(u, 86400);
      if(E3_Dow(day) >= 5)
         continue;
      if(day != lastDay)
        {
         g_dT[nd] = day * 86400;
         g_dC[nd] = r[k].close;
         nd++;
         lastDay = day;
        }
      else
         if(day == lastDay)
            g_dC[nd - 1] = r[k].close;    // last close of the UTC day
     }
   g_nd = nd;
   double a50 = 2.0 / 51.0, a200 = 2.0 / 201.0;
   double e50 = 0.0, e200 = 0.0;
   for(int i = 0; i < nd; i++)
     {
      if(i == 0)
        {
         e50 = g_dC[0];
         e200 = g_dC[0];
        }
      else
        {
         e50 = (1.0 - a50) * e50 + a50 * g_dC[i];
         e200 = (1.0 - a200) * e200 + a200 * g_dC[i];
        }
      g_dE50[i]  = (i >= 49 ? e50 : E3_NA);       // min_periods = 50
      g_dE200[i] = (i >= 199 ? e200 : E3_NA);     // min_periods = 200
     }
   g_d1Sym = sym;
   g_d1Day = today;
   if(nd < 205)
     {
      g_err = "not enough D1 history for EMA200 (" + IntegerToString(nd) + " days)";
      return(false);
     }
   return(true);
  }

// +1 if last completed D1 EMA50 > EMA200, -1 if <, 0 if undefined (d1_ema_dir)
int E3_D1Dir(const long tOpenUtc)
  {
   int idx = -1;
   for(int i = g_nd - 1; i >= 0; i--)
     {
      if(g_dT[i] + 86400 <= tOpenUtc)
        {
         idx = i;
         break;
        }
     }
   if(idx < 0)
      return(0);
   double a = g_dE50[idx], b = g_dE200[idx];
   if(!E3_Ok(a) || !E3_Ok(b))
      return(0);
   if(a > b)
      return(1);
   if(a < b)
      return(-1);
   return(0);
  }

//+------------------------------------------------------------------+
//| windows and anchors                                               |
//+------------------------------------------------------------------+
// window_bars(D, start_ns, end_i): bars with ts >= start and index < endI; needs >= 3 bars
bool E3_WindowHL(const long startUtc, const int endI, double &hi, double &lo)
  {
   int first = E3_LowerBound(g_t, g_n, startUtc);
   if(endI - first < 3)
      return(false);
   hi = -1.0e300;
   lo = 1.0e300;
   for(int k = first; k < endI; k++)
     {
      if(g_h[k] > hi)
         hi = g_h[k];
      if(g_l[k] < lo)
         lo = g_l[k];
     }
   return(true);
  }

// e1_prereg.asia_ohlc for FX/metals: previous NY wall date (absolute -24h from NY midnight), 19:00 NY, to bar a
bool E3_AsiaHL(const int a, double &hi, double &lo)
  {
   long mid = E3_NyMidnightUtc(g_nyD[a]);
   long prevAbs = mid - 86400;                         // pandas: Timestamp - Timedelta(days=1) is absolute
   long prevLocal = prevAbs + E3_NyOffset(prevAbs);
   long prevDay = E3_FloorDiv(prevLocal, 86400);
   long start = E3_NyLocalToUtc(prevDay * 86400 + 19 * 3600);
   return(E3_WindowHL(start, a, hi, lo));
  }

// e3b.prior_ny_ohlc: previous weekday 08:00-16:00 New York (same absolute-time quirks as pandas)
bool E3_PriorNyHL(const int a, double &hi, double &lo)
  {
   long mid = E3_NyMidnightUtc(g_nyD[a]);
   long prev = mid - 86400;
   while(true)
     {
      long loc = prev + E3_NyOffset(prev);
      int dw = E3_Dow(E3_FloorDiv(loc, 86400));
      if(dw < 5)
         break;
      prev -= 86400;
     }
   long start = prev + 8 * 3600;
   long end   = prev + 16 * 3600;
   int endI = E3_LowerBound(g_t, g_n, end);
   if(endI > a)
      endI = a;
   return(E3_WindowHL(start, endI, hi, lo));
  }

// e3b.london_morning_ohlc: 08:00 London to the NY-open bar aNy (exclusive)
bool E3_LondonMorningHL(const int aNy, double &hi, double &lo)
  {
   int start = MathMax(0, aNy - 12 * 12 - 8);
   int aLon = -1;
   for(int k = start; k < aNy; k++)
     {
      if(g_lonM[k] >= 8 * 60 && (k == 0 || g_lonM[k - 1] < 8 * 60 || g_lonM[k] < g_lonM[k - 1]))
         aLon = k;
     }
   if(aLon < 0 || aLon >= aNy)
      return(false);
   return(E3_WindowHL(g_t[aLon], aNy, hi, lo));
  }

// e2_prereg.last_m15_swings(t_open): 24h lookback, right=1
void E3_LastM15Swings(const long tOpen, double &hi, double &lo)
  {
   hi = E3_NA;
   lo = E3_NA;
   const long bar = 900;
   long t0 = tOpen - 86400;
   int endI = E3_UpperBound(g_t15, g_n15, tOpen);
   int startI = E3_LowerBound(g_t15, g_n15, t0 - bar);
   for(int i = endI - 1; i >= startI; i--)
     {
      long confEnd = g_t15[i] + bar;
      if(confEnd > tOpen)
         continue;
      long pivotT = g_t15[i] - bar;
      if(E3_Ok(g_sh15[i]) && !E3_Ok(hi) && pivotT >= t0)
         hi = g_sh15[i];
      if(E3_Ok(g_sl15[i]) && !E3_Ok(lo) && pivotT >= t0)
         lo = g_sl15[i];
      if(E3_Ok(hi) && E3_Ok(lo))
         break;
     }
  }

// e3b._anchor
bool E3_Anchor(const int sess, const int a, double &anH, double &anL)
  {
   double swH, swL;
   E3_LastM15Swings(g_t[a], swH, swL);
   double wh = 0.0, wl = 0.0;
   bool have = false;
   if(sess == E3_SESS_AS)
      have = E3_AsiaHL(a, wh, wl);
   else
      if(sess == E3_SESS_LN)
         have = E3_PriorNyHL(a, wh, wl);
      else
         have = E3_LondonMorningHL(a, wh, wl);
   bool anyH = false, anyL = false;
   double h = -1.0e300, l = 1.0e300;
   if(have)
     {
      h = wh;
      l = wl;
      anyH = true;
      anyL = true;
     }
   if(E3_Ok(swH))
     {
      if(!anyH || swH > h)
         h = swH;
      anyH = true;
     }
   if(E3_Ok(swL))
     {
      if(!anyL || swL < l)
         l = swL;
      anyL = true;
     }
   if(!anyH || !anyL)
      return(false);
   if(h <= l)
      return(false);
   anH = h;
   anL = l;
   return(true);
  }

//+------------------------------------------------------------------+
//| e3b.session_hunts                                                 |
//+------------------------------------------------------------------+
int E3_FirstAtOrAfter(const int &minutes[], const int start, const int end, const int thresh)
  {
   for(int k = start; k < end; k++)
      if(minutes[k] >= thresh)
         return(k);
   return(end);
  }

void E3_AddHunt(const int sess, const int a, const int z, const int cut, const long day)
  {
   int k = g_nh;
   ArrayResize(g_hSess, k + 1);
   ArrayResize(g_hA, k + 1);
   ArrayResize(g_hZ, k + 1);
   ArrayResize(g_hCut, k + 1);
   ArrayResize(g_hDay, k + 1);
   g_hSess[k] = sess;
   g_hA[k] = a;
   g_hZ[k] = z;
   g_hCut[k] = cut;
   g_hDay[k] = day;
   g_nh = k + 1;
  }

void E3_BuildHunts()
  {
   g_nh = 0;
   int n = g_n;
   long seenDay[];
   int nSeen = 0;
   int i = 0;
   while(i < n)
     {
      if(g_lonM[i] < 8 * 60)
        {
         i++;
         continue;
        }
      long d = g_lonD[i];
      bool seen = false;
      for(int q = 0; q < nSeen; q++)
         if(seenDay[q] == d)
           {
            seen = true;
            break;
           }
      if(seen)
        {
         i++;
         continue;
        }
      nSeen++;
      ArrayResize(seenDay, nSeen);
      seenDay[nSeen - 1] = d;
      int aLon = i;
      int zNy = E3_FirstAtOrAfter(g_nyM, aLon, n, 8 * 60);
      int cutAs = E3_FirstAtOrAfter(g_nyM, aLon, (zNy > aLon ? zNy : n), 7 * 60);
      int zFlat = E3_FirstAtOrAfter(g_nyM, (zNy < n ? zNy : aLon), n, 16 * 60);
      int cutNy = E3_FirstAtOrAfter(g_nyM, (zNy < n ? zNy : aLon), (zFlat > zNy ? zFlat : n), 15 * 60);
      long dayId = g_nyD[aLon];
      // a hunt that starts on the first London date of the loaded data may be a partial day: skip it
      bool partial = (g_lonD[aLon] == g_lonD[0]);
      if(!partial)
        {
         if(zNy - aLon >= 8)
           {
            E3_AddHunt(E3_SESS_AS, aLon, zNy, cutAs, dayId);
            E3_AddHunt(E3_SESS_LN, aLon, zNy, cutAs, dayId);
           }
         if(zNy < n && zFlat - zNy >= 8)
            E3_AddHunt(E3_SESS_NY, zNy, zFlat, cutNy, dayId);
        }
      i = (zFlat > aLon ? zFlat : aLon + 1);
     }
  }

//+------------------------------------------------------------------+
//| E2 location rules                                                 |
//+------------------------------------------------------------------+
bool E3_CapOk(const double fill, const double sweep, const double width, const double atr)
  {
   if(!E3_Ok(fill) || !E3_Ok(sweep) || !E3_Ok(width) || !E3_Ok(atr))
      return(false);
   double dist = MathAbs(fill - sweep);
   return(dist <= E3_CAP_P * MathMax(width, 0.0) || dist <= E3_CAP_Y * MathMax(atr, 0.0));
  }

bool E3_CorrectHalf(const double fill, const double mid, const int side)
  {
   if(!E3_Ok(fill) || !E3_Ok(mid) || side == 0)
      return(false);
   return(side < 0 ? (fill >= mid) : (fill <= mid));
  }

bool E3_RejectionOk(const int j, const int side, const double wrH, const double wrL)
  {
   double h = g_h[j], l = g_l[j], c = g_c[j];
   double rng = h - l;
   if(rng <= 0.0)
      return(false);
   if(side < 0)
     {
      if(h < wrH)
         return(false);
      if(!(c < wrH && c > wrL))
         return(false);
      return(c <= l + 0.40 * rng);
     }
   if(l > wrL)
      return(false);
   if(!(c > wrL && c < wrH))
      return(false);
   return(c >= h - 0.40 * rng);
  }

double E3_LastConfirmed(const double &arr[], const int lo, const int hi)
  {
   if(hi < lo || lo < 0)
      return(E3_NA);
   for(int k = hi; k >= lo; k--)
      if(E3_Ok(arr[k]))
         return(arr[k]);
   return(E3_NA);
  }

bool E3_BosOk(const int j, const int side, const int sweepI)
  {
   int lo = MathMax(0, sweepI - 6);
   if(side < 0)
     {
      double sw = E3_LastConfirmed(g_swL, lo, j);
      return(E3_Ok(sw) && g_c[j] < sw);
     }
   double sw = E3_LastConfirmed(g_swH, lo, j);
   return(E3_Ok(sw) && g_c[j] > sw);
  }

// e2._working_range with a running session high/low
void E3_WorkingRange(const double sessH, const double sessL, const int minutes, const int openM,
                     const double anH, const double anL, double &wrH, double &wrL, double &mid)
  {
   bool aged = (minutes - openM) >= 30;
   wrH = (aged ? MathMax(anH, sessH) : anH);
   wrL = (aged ? MathMin(anL, sessL) : anL);
   mid = 0.5 * (wrH + wrL);
  }

//+------------------------------------------------------------------+
//| per-day state                                                     |
//+------------------------------------------------------------------+
int E3_DayN(const long day)
  {
   for(int i = 0; i < g_ndKey; i++)
      if(g_dkKey[i] == day)
         return(g_dkN[i]);
   return(0);
  }

void E3_SetDayN(const long day, const int nv)
  {
   for(int i = 0; i < g_ndKey; i++)
      if(g_dkKey[i] == day)
        {
         g_dkN[i] = nv;
         return;
        }
   g_ndKey++;
   ArrayResize(g_dkKey, g_ndKey);
   ArrayResize(g_dkN, g_ndKey);
   g_dkKey[g_ndKey - 1] = day;
   g_dkN[g_ndKey - 1] = nv;
  }

bool E3_IsUsed(const long day, const int bar)
  {
   for(int i = 0; i < g_nUsed; i++)
      if(g_usedDay[i] == day && g_usedBar[i] == bar)
         return(true);
   return(false);
  }

void E3_AddUsed(const long day, const int bar)
  {
   g_nUsed++;
   ArrayResize(g_usedDay, g_nUsed);
   ArrayResize(g_usedBar, g_nUsed);
   g_usedDay[g_nUsed - 1] = day;
   g_usedBar[g_nUsed - 1] = bar;
  }

long E3_FlattenUtc(const long fillUtc, const int sess)
  {
   long ny = fillUtc + E3_NyOffset(fillUtc);
   long mid = E3_NyMidnightUtc(E3_FloorDiv(ny, 86400));
   return(mid + (sess == E3_SESS_NY ? 16 : 8) * 3600);
  }

void E3_PushSig(const E3Sig &s)
  {
   g_nSig++;
   ArrayResize(g_sig, g_nSig);
   g_sig[g_nSig - 1] = s;
  }

//+------------------------------------------------------------------+
//| e3b.sig_e3 for cell E3-B (d1 = True, stop_atr = 0.15)             |
//+------------------------------------------------------------------+
void E3_Scan()
  {
   g_nSig = 0;
   ArrayResize(g_sig, 0);
   g_ndKey = 0;
   g_nUsed = 0;
   int n = g_n;
   for(int hi = 0; hi < g_nh; hi++)
     {
      int sess = g_hSess[hi];
      int a = g_hA[hi];
      int z = g_hZ[hi];
      int cut = g_hCut[hi];
      long dayId = g_hDay[hi];
      if(z - a < 8 || cut <= a)
         continue;
      long tOpen = g_t[a];
      int d1Side = E3_D1Dir(tOpen);
      if(d1Side == 0)
         continue;
      double anH, anL;
      if(!E3_Anchor(sess, a, anH, anL))
         continue;
      int huntEnd = (cut < z ? cut : z);
      bool sweepOn = false;
      double sweepExt = E3_NA;
      int sweepI = -1;
      int side = d1Side;
      bool haveLast = false;
      double lastExt = 0.0;
      int nDay = E3_DayN(dayId);
      if(nDay >= E3_MAX_LEGS)
         continue;
      const bool useNy = (sess == E3_SESS_NY);
      const int openM = 8 * 60;
      double sessH = -1.0e300, sessL = 1.0e300;
      for(int j = a; j < huntEnd; j++)
        {
         if(g_h[j] > sessH)
            sessH = g_h[j];
         if(g_l[j] < sessL)
            sessL = g_l[j];
         double atr = g_atr[j];
         int minutes = (useNy ? g_nyM[j] : g_lonM[j]);
         double wrH, wrL, mid;
         E3_WorkingRange(sessH, sessL, minutes, openM, anH, anL, wrH, wrL, mid);
         if(!E3_Ok(atr) || atr <= 0.0 || (wrH - wrL) < 0.5 * atr)
            continue;
         bool hiS = g_h[j] > wrH;
         bool loS = g_l[j] < wrL;
         if(!sweepOn)
           {
            int cand = 0;
            if(d1Side < 0 && hiS)
               cand = -1;
            else
               if(d1Side > 0 && loS)
                  cand = 1;
            if(cand == 0)
               continue;
            if(haveLast)
              {
               if(cand < 0 && g_h[j] <= lastExt)
                  continue;
               if(cand > 0 && g_l[j] >= lastExt)
                  continue;
              }
            side = cand;
            sweepOn = true;
            sweepI = j;
            sweepExt = (side < 0 ? g_h[j] : g_l[j]);
           }
         else
           {
            if(side < 0)
               sweepExt = MathMax(sweepExt, g_h[j]);
            else
               sweepExt = MathMin(sweepExt, g_l[j]);
           }

         double width = wrH - wrL;
         bool rej = E3_RejectionOk(j, side, wrH, wrL);
         bool bos = false;
         if(!rej)
           {
            bos = E3_BosOk(j, side, sweepI);
            if(bos)
              {
               if(side < 0 && !(g_c[j] < wrH))
                  bos = false;
               if(side > 0 && !(g_c[j] > wrL))
                  bos = false;
              }
           }
         if(!(rej || bos))
            continue;
         if(j + 1 >= n || j + 1 >= z)
            continue;
         double nxt = g_o[j + 1];
         if(!E3_CapOk(g_c[j], sweepExt, width, atr) || !E3_CorrectHalf(g_c[j], mid, side) ||
            !E3_CapOk(nxt, sweepExt, width, atr) || !E3_CorrectHalf(nxt, mid, side))
           {
            sweepOn = false;
            sweepExt = E3_NA;
            sweepI = -1;
            continue;
           }
         // fill = open of bar j+1 (zero-cost fill). jb = j+1.
         int jb = j + 1;
         double fillPx = g_o[jb];
         double sH2 = MathMax(sessH, g_h[jb]);
         double sL2 = MathMin(sessL, g_l[jb]);
         int minutes2 = (useNy ? g_nyM[jb] : g_lonM[jb]);
         double wrH2, wrL2, mid2;
         E3_WorkingRange(sH2, sL2, minutes2, openM, anH, anL, wrH2, wrL2, mid2);
         double width2 = wrH2 - wrL2;
         double atrF = (E3_Ok(g_atr[jb]) && g_atr[jb] > 0.0 ? g_atr[jb] : atr);
         if(!E3_CapOk(fillPx, sweepExt, width2, atrF) || !E3_CorrectHalf(fillPx, mid2, side))
           {
            sweepOn = false;
            sweepExt = E3_NA;
            sweepI = -1;
            continue;
           }
         double stop = (side < 0 ? sweepExt + E3_STOP_ATR * atrF : sweepExt - E3_STOP_ATR * atrF);
         double dist0 = (fillPx - stop) * side;
         if(!E3_Ok(dist0) || dist0 <= 0.0 || dist0 < 0.3 * atrF)
           {
            sweepOn = false;
            sweepExt = E3_NA;
            sweepI = -1;
            continue;
           }
         if(nDay >= E3_MAX_LEGS || E3_IsUsed(dayId, jb))
            continue;
         E3Sig s;
         s.side = side;
         s.sess = sess;
         s.bar = jb;
         s.barUtc = g_t[jb];
         s.barSrv = g_srvT[jb];
         s.entry = fillPx;
         s.sl = stop;
         s.tp = fillPx + side * dist0 * g_tpR;
         s.atr = atrF;
         s.sweepExt = sweepExt;
         s.dayId = (int)dayId;
         s.flatUtc = E3_FlattenUtc(g_t[jb], sess);
         s.rejection = rej;
         E3_PushSig(s);
         E3_AddUsed(dayId, jb);
         nDay++;
         haveLast = true;
         lastExt = sweepExt;
         sweepOn = false;
         sweepExt = E3_NA;
         sweepI = -1;
         if(nDay >= E3_MAX_LEGS)
            break;
        }
      E3_SetDayN(dayId, nDay);
     }
   // sort by fill time (insertion sort; list is short)
   for(int i = 1; i < g_nSig; i++)
     {
      E3Sig key = g_sig[i];
      int k = i - 1;
      while(k >= 0 && g_sig[k].barUtc > key.barUtc)
        {
         g_sig[k + 1] = g_sig[k];
         k--;
        }
      g_sig[k + 1] = key;
     }
  }

//+------------------------------------------------------------------+
//| range boxes for drawing (anchor range of each hunt)               |
//+------------------------------------------------------------------+
void E3_BuildBoxes()
  {
   g_nBox = 0;
   ArrayResize(g_box, 0);
   for(int hi = 0; hi < g_nh; hi++)
     {
      int a = g_hA[hi];
      int z = g_hZ[hi];
      int cut = g_hCut[hi];
      double anH, anL;
      if(!E3_Anchor(g_hSess[hi], a, anH, anL))
         continue;
      int e = (cut < z ? cut : z);
      if(e <= a)
         continue;
      int lastBar = MathMin(e, g_n - 1);
      g_nBox++;
      ArrayResize(g_box, g_nBox);
      g_box[g_nBox - 1].sess = g_hSess[hi];
      g_box[g_nBox - 1].tStartSrv = g_srvT[a];
      g_box[g_nBox - 1].tEndSrv = g_srvT[lastBar] + 300;
      g_box[g_nBox - 1].hi = anH;
      g_box[g_nBox - 1].lo = anL;
     }
  }

//+------------------------------------------------------------------+
//| full evaluation for one symbol                                    |
//+------------------------------------------------------------------+
bool E3_Compute(const string sym, const int historyDays, const int d1Days, const bool wantBoxes)
  {
   g_err = "";
   g_nSig = 0;
   g_nBox = 0;
   if(!E3_LoadM5(sym, historyDays))
      return(false);
   E3_BuildDerived();
   if(!E3_BuildD1(sym, d1Days, g_t[g_n - 1]))
      return(false);
   E3_BuildHunts();
   E3_Scan();
   if(wantBoxes)
      E3_BuildBoxes();
   return(true);
  }

string E3_SessName(const int sess)
  {
   if(sess == E3_SESS_AS)
      return("Asia");
   if(sess == E3_SESS_LN)
      return("London");
   return("New York");
  }
//+------------------------------------------------------------------+
