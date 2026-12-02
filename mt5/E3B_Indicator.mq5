//+------------------------------------------------------------------+
//|                                              E3B_Indicator.mq5   |
//|  E3-B signal indicator (SIGNALS ONLY - it never trades).          |
//|                                                                  |
//|  Port of the live Python bot "E3-B" (repo dino835/fx-backtester,  |
//|  main 95dfc8e): Asia / London-open / NY-open range sweeps, E2     |
//|  sweep entries (market), D1 EMA50/200 filter on the last          |
//|  COMPLETED daily bar, stop = sweep +/- 0.15 ATR(14), TP = 1R      |
//|  reference, max 4 legs per New York day. No refinements.          |
//|                                                                  |
//|  Use on an M5 chart (XAUUSD, EURUSD, GBPUSD, USDJPY, USDCAD).     |
//|  Evaluated on CLOSED M5 bars only -> signals never repaint. A     |
//|  signal is only known after its fill bar closed, exactly like the |
//|  Python bot, so the alert arrives about 5 minutes after the entry |
//|  price printed. Entry shown = open of that fill bar.              |
//|                                                                  |
//|  Buffers (read with CopyBuffer/iCustom; 0.0 = no signal):         |
//|   0 buy arrow (entry price)   1 sell arrow (entry price)          |
//|   2 entry   3 stop-loss   4 take-profit (1R)                      |
//|   5 session code: 1 Asia, 2 London, 3 New York                    |
//|  All values sit on the chart bar that contains the fill bar.      |
//+------------------------------------------------------------------+
#property copyright   "E3-B port"
#property version     "1.00"
#property description "E3-B signals (Asia/London/NY sweeps + D1 EMA50/200). Signals only, never trades."
#property indicator_chart_window
#property indicator_buffers 6
#property indicator_plots   6

#property indicator_label1  "E3-B Buy"
#property indicator_type1   DRAW_ARROW
#property indicator_color1  clrLime
#property indicator_width1  2
#property indicator_label2  "E3-B Sell"
#property indicator_type2   DRAW_ARROW
#property indicator_color2  clrRed
#property indicator_width2  2
#property indicator_label3  "E3-B Entry"
#property indicator_type3   DRAW_NONE
#property indicator_label4  "E3-B SL"
#property indicator_type4   DRAW_NONE
#property indicator_label5  "E3-B TP"
#property indicator_type5   DRAW_NONE
#property indicator_label6  "E3-B Session"
#property indicator_type6   DRAW_NONE

#include "E3B_Common.mqh"

input group "Server time (see README)"
input bool         InpAutoDetectOffset   = true;          // Auto-detect server UTC offset (not in tester)
input double       InpServerUTCOffsetHours = 0.0;         // Manual server UTC offset in hours (standard/winter time)
input E3_ServerDst InpServerDST          = E3_DST_NONE;   // Server DST scheme (Exness: NONE, HeadWay: EU)
input group "History"
input int          InpHistoryDays        = 30;            // M5 history to evaluate (days)
input int          InpD1Days             = 800;           // H1 history used to build UTC daily closes (days)
input group "Strategy"
input double       InpTpR                = 1.0;           // TP in R (live bot: 1R reference target)
input group "Alerts"
input bool         InpAlertPopup         = true;          // Alert() popup
input bool         InpAlertPush          = true;          // SendNotification() push to phone
input bool         InpAlertLog           = true;          // Print to Experts log
input int          InpFreshMinutes       = 20;            // Only alert if the fill is this recent (Python: 20)
input group "Drawing"
input bool         InpDrawLevels         = true;          // Entry / SL / TP lines
input bool         InpDrawBoxes          = true;          // Session anchor range boxes
input int          InpDrawDays           = 10;            // Draw objects for the last N days
input color        InpColEntry           = clrDodgerBlue;
input color        InpColSL              = clrTomato;
input color        InpColTP              = clrLimeGreen;
input color        InpColAsia            = clrSteelBlue;
input color        InpColLondon          = clrDarkOrange;
input color        InpColNY              = clrOrchid;

double BufBuy[];
double BufSell[];
double BufEntry[];
double BufSL[];
double BufTP[];
double BufSess[];

const string PFX = "E3B_";
datetime g_lastM5 = 0;
datetime g_lastTry = 0;
bool     g_ready = false;
string   g_sym = "";
string   g_gvName = "";

//+------------------------------------------------------------------+
int OnInit()
  {
   SetIndexBuffer(0, BufBuy,   INDICATOR_DATA);
   SetIndexBuffer(1, BufSell,  INDICATOR_DATA);
   SetIndexBuffer(2, BufEntry, INDICATOR_DATA);
   SetIndexBuffer(3, BufSL,    INDICATOR_DATA);
   SetIndexBuffer(4, BufTP,    INDICATOR_DATA);
   SetIndexBuffer(5, BufSess,  INDICATOR_DATA);
   for(int p = 0; p < 6; p++)
      PlotIndexSetDouble(p, PLOT_EMPTY_VALUE, 0.0);
   ArraySetAsSeries(BufBuy, false);
   ArraySetAsSeries(BufSell, false);
   ArraySetAsSeries(BufEntry, false);
   ArraySetAsSeries(BufSL, false);
   ArraySetAsSeries(BufTP, false);
   ArraySetAsSeries(BufSess, false);
   PlotIndexSetInteger(0, PLOT_ARROW, 233);          // up arrow
   PlotIndexSetInteger(1, PLOT_ARROW, 234);          // down arrow
   PlotIndexSetInteger(0, PLOT_ARROW_SHIFT, 12);
   PlotIndexSetInteger(1, PLOT_ARROW_SHIFT, -12);
   IndicatorSetString(INDICATOR_SHORTNAME, "E3-B");
   g_sym = _Symbol;
   g_gvName = "E3B_IND_" + g_sym + "_last";
   string info = E3_SetupServerTime(InpAutoDetectOffset, InpServerUTCOffsetHours, InpServerDST);
   Print("E3-B indicator on ", g_sym, ": ", info);
   if(Period() != PERIOD_M5)
      Print("E3-B: signals are computed on M5 bars regardless of the chart; M5 chart is recommended.");
   g_tpR = (InpTpR > 0.0 ? InpTpR : 1.0);
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   ObjectsDeleteAll(0, PFX);
   Comment("");
  }

//+------------------------------------------------------------------+
color SessColor(const int sess)
  {
   if(sess == E3_SESS_AS)
      return(InpColAsia);
   if(sess == E3_SESS_LN)
      return(InpColLondon);
   return(InpColNY);
  }

void PutText(const string name, const datetime t, const double price, const string txt, const color col)
  {
   ObjectCreate(0, name, OBJ_TEXT, 0, t, price);
   ObjectSetString(0, name, OBJPROP_TEXT, txt);
   ObjectSetInteger(0, name, OBJPROP_COLOR, col);
   ObjectSetInteger(0, name, OBJPROP_FONTSIZE, 8);
   ObjectSetInteger(0, name, OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, name, OBJPROP_ANCHOR, ANCHOR_LEFT_LOWER);
  }

void PutSeg(const string name, const datetime t1, const datetime t2, const double price,
            const color col, const ENUM_LINE_STYLE style)
  {
   ObjectCreate(0, name, OBJ_TREND, 0, t1, price, t2, price);
   ObjectSetInteger(0, name, OBJPROP_COLOR, col);
   ObjectSetInteger(0, name, OBJPROP_STYLE, style);
   ObjectSetInteger(0, name, OBJPROP_WIDTH, 1);
   ObjectSetInteger(0, name, OBJPROP_RAY_RIGHT, false);
   ObjectSetInteger(0, name, OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, name, OBJPROP_BACK, true);
  }

void DrawObjects()
  {
   ObjectsDeleteAll(0, PFX);
   long cutUtc = (long)TimeGMT() - (long)InpDrawDays * 86400;
   if(g_n > 0)
      cutUtc = g_t[g_n - 1] - (long)InpDrawDays * 86400;
   if(InpDrawBoxes)
     {
      for(int i = 0; i < g_nBox; i++)
        {
         if(E3_SrvToUtc(g_box[i].tStartSrv) < cutUtc)
            continue;
         string nm = PFX + "BOX_" + IntegerToString((long)g_box[i].tStartSrv) + "_" + IntegerToString(g_box[i].sess);
         ObjectCreate(0, nm, OBJ_RECTANGLE, 0, (datetime)g_box[i].tStartSrv, g_box[i].hi,
                      (datetime)g_box[i].tEndSrv, g_box[i].lo);
         ObjectSetInteger(0, nm, OBJPROP_COLOR, SessColor(g_box[i].sess));
         ObjectSetInteger(0, nm, OBJPROP_FILL, false);
         ObjectSetInteger(0, nm, OBJPROP_BACK, true);
         ObjectSetInteger(0, nm, OBJPROP_SELECTABLE, false);
         ObjectSetString(0, nm, OBJPROP_TOOLTIP, E3_SessName(g_box[i].sess) + " anchor range");
        }
     }
   if(InpDrawLevels)
     {
      for(int i = 0; i < g_nSig; i++)
        {
         if(g_sig[i].barUtc < cutUtc)
            continue;
         string id = PFX + IntegerToString((long)g_sig[i].barUtc) + "_" + IntegerToString(g_sig[i].sess);
         datetime t1 = (datetime)g_sig[i].barSrv;
         datetime t2 = (datetime)E3_UtcToSrv(g_sig[i].flatUtc);
         if(t2 <= t1)
            t2 = (datetime)(t1 + 3600);
         PutSeg(id + "_E", t1, t2, g_sig[i].entry, InpColEntry, STYLE_DOT);
         PutSeg(id + "_S", t1, t2, g_sig[i].sl, InpColSL, STYLE_SOLID);
         PutSeg(id + "_T", t1, t2, g_sig[i].tp, InpColTP, STYLE_SOLID);
         PutText(id + "_ES", t1, g_sig[i].entry, "E3-B " + (g_sig[i].side > 0 ? "BUY " : "SELL ") +
                 E3_SessName(g_sig[i].sess) + " " + E3_Px(g_sym, g_sig[i].entry), InpColEntry);
         PutText(id + "_SS", t1, g_sig[i].sl, "SL " + E3_Px(g_sym, g_sig[i].sl), InpColSL);
         PutText(id + "_TS", t1, g_sig[i].tp, "TP " + E3_Px(g_sym, g_sig[i].tp), InpColTP);
        }
     }
  }

// chart bar index (non-series, oldest = 0) of the bar containing server time t
int ChartIndexOf(const datetime &time[], const int total, const datetime t)
  {
   int lo = 0, hi = total - 1, res = -1;
   while(lo <= hi)
     {
      int mid = (lo + hi) / 2;
      if(time[mid] <= t)
        {
         res = mid;
         lo = mid + 1;
        }
      else
         hi = mid - 1;
     }
   return(res);
  }

void CheckAlerts()
  {
   long nowUtc = E3_SrvToUtc((long)TimeTradeServer());
   double lastKey = 0.0;
   if(GlobalVariableCheck(g_gvName))
      lastKey = GlobalVariableGet(g_gvName);
   double maxKey = lastKey;
   for(int i = 0; i < g_nSig; i++)
     {
      double key = (double)E3_SigKey(g_sig[i]);
      if(key <= lastKey)
         continue;
      if(nowUtc - g_sig[i].barUtc > (long)InpFreshMinutes * 60)
         continue;                                   // too old (e.g. indicator just attached)
      E3_Notify(E3_SignalText(g_sym, g_sig[i]), InpAlertPopup, InpAlertPush, InpAlertLog);
      if(key > maxKey)
         maxKey = key;
     }
   if(maxKey > lastKey)
      GlobalVariableSet(g_gvName, maxKey);
  }

//+------------------------------------------------------------------+
int OnCalculate(const int rates_total, const int prev_calculated, const datetime &time[],
                const double &open[], const double &high[], const double &low[], const double &close[],
                const long &tick_volume[], const long &volume[], const int &spread[])
  {
   if(rates_total < 10)
      return(0);
   datetime m5 = iTime(_Symbol, PERIOD_M5, 0);
   bool recompute = (prev_calculated == 0) || (m5 != g_lastM5) || !g_ready;
   if(recompute && !g_ready && prev_calculated > 0 && TimeLocal() - g_lastTry < 10)
      recompute = false;                              // data not ready: retry at most every 10 s

   if(!recompute)
     {
      int st = (prev_calculated > 0 ? prev_calculated : 0);
      for(int i = st; i < rates_total; i++)
        {
         BufBuy[i] = 0.0;
         BufSell[i] = 0.0;
         BufEntry[i] = 0.0;
         BufSL[i] = 0.0;
         BufTP[i] = 0.0;
         BufSess[i] = 0.0;
        }
      return(rates_total);
     }

   g_lastTry = TimeLocal();
   ArrayInitialize(BufBuy, 0.0);
   ArrayInitialize(BufSell, 0.0);
   ArrayInitialize(BufEntry, 0.0);
   ArrayInitialize(BufSL, 0.0);
   ArrayInitialize(BufTP, 0.0);
   ArrayInitialize(BufSess, 0.0);

   g_ready = E3_Compute(g_sym, InpHistoryDays, InpD1Days, InpDrawBoxes);
   if(!g_ready)
     {
      Comment("E3-B: waiting for data - ", g_err);
      return(rates_total);
     }
   g_lastM5 = m5;
   Comment("E3-B ", g_sym, "  signals in window: ", g_nSig, "   (signals only, never trades)");

   for(int i = 0; i < g_nSig; i++)
     {
      int ci = ChartIndexOf(time, rates_total, (datetime)g_sig[i].barSrv);
      if(ci < 0)
         continue;
      if(g_sig[i].side > 0)
         BufBuy[ci] = g_sig[i].entry;
      else
         BufSell[ci] = g_sig[i].entry;
      BufEntry[ci] = g_sig[i].entry;
      BufSL[ci] = g_sig[i].sl;
      BufTP[ci] = g_sig[i].tp;
      BufSess[ci] = g_sig[i].sess + 1;
     }
   DrawObjects();
   CheckAlerts();
   ChartRedraw();
   return(rates_total);
  }
//+------------------------------------------------------------------+
