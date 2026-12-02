//+------------------------------------------------------------------+
//|                                                    E3B_EA.mq5    |
//|                                                                  |
//|  ***  SIGNALS-ONLY BY DEFAULT.  InpAllowTrading = false.  ***      |
//|  ***  TEST ON A DEMO ACCOUNT FIRST.  Never run it live until  ***  |
//|  ***  you have watched it on demo and understand the rules.   ***  |
//|                                                                  |
//|  Same E3-B logic as E3B_Indicator.mq5 (shared E3B_Core.mqh),      |
//|  ported from the live Python bot (dino835/fx-backtester main      |
//|  95dfc8e): Asia / London-open / NY-open sweeps, E2 market entry,  |
//|  D1 EMA50/200 filter on the last completed daily bar, stop =      |
//|  sweep +/- 0.15 ATR(14), TP = 1R reference, max 4 legs per NY day.|
//|                                                                  |
//|  InpAllowTrading = false (default): the EA only raises Alert(),   |
//|    SendNotification() push and Print(). It never calls OrderSend  |
//|    or CTrade. The Algo Trading button can stay OFF.               |
//|  InpAllowTrading = true : market order with SL/TP and a           |
//|    fixed-risk lot size (InpRiskPercent of equity), identified by  |
//|    InpMagic, flattened at the session end like the bot says.      |
//|    Real (non-demo) accounts are refused unless InpAllowLiveAccount|
//|    is also set to true.                                           |
//|                                                                  |
//|  Not financial advice. No result is guaranteed. A signal is only  |
//|  known after the fill bar closes, so the EA enters ~5 minutes     |
//|  after the Python "entry" price; trades are skipped if price has  |
//|  drifted more than InpMaxDriftATR * ATR from that entry.          |
//+------------------------------------------------------------------+
#property copyright "E3-B port"
#property version   "1.00"
#property description "E3-B signals EA. Alerts only by default (InpAllowTrading=false). Test on demo first."

#include <Trade\Trade.mqh>
#include "E3B_Common.mqh"

input group "SAFETY - read the header"
input bool         InpAllowTrading       = false;         // TRADING SWITCH (false = alerts/push only, never trades)
input bool         InpAllowLiveAccount   = false;         // Also required to trade on a REAL account
input group "Risk (only used when trading)"
input double       InpRiskPercent        = 0.5;           // Risk per trade, % of equity (live.yaml default 0.5)
input long         InpMagic              = 33100501;      // Magic number
input int          InpMaxPositions       = 4;             // Max open E3-B positions (all symbols)
input double       InpTpR                = 1.0;           // TP in R from the actual fill (0 = no TP)
input double       InpMaxDriftATR        = 0.5;           // Skip if price moved > this x ATR from the signal entry
input int          InpTradeMaxAgeMin     = 10;            // Skip trade if the signal fill is older than this (minutes)
input int          InpDeviationPoints    = 30;            // Max slippage in points
input bool         InpFlattenAtSession   = true;          // Close at the session end (08:00 NY Asia/London, 16:00 NY NY)
input group "Symbols"
input bool         InpScanList           = false;         // false = chart symbol only; true = scan the list below
input string       InpBaseSymbols        = "EURUSD,GBPUSD,USDJPY,XAUUSD,USDCAD"; // used when InpScanList = true
input string       InpSymbolSuffix       = "";            // broker suffix for the list, e.g. "m" (Exness Standard) or ""
input group "Server time (see README)"
input bool         InpAutoDetectOffset   = true;          // Auto-detect server UTC offset (not in tester)
input double       InpServerUTCOffsetHours = 0.0;         // Manual server UTC offset in hours (standard/winter time)
input E3_ServerDst InpServerDST          = E3_DST_NONE;   // Server DST scheme (Exness: NONE, HeadWay: EU)
input group "History"
input int          InpHistoryDays        = 30;            // M5 history to evaluate (days)
input int          InpD1Days             = 800;           // H1 history used to build UTC daily closes (days)
input group "Alerts"
input bool         InpAlertPopup         = true;          // Alert() popup
input bool         InpAlertPush          = true;          // SendNotification() push to phone
input bool         InpAlertLog           = true;          // Print to Experts log
input int          InpFreshMinutes       = 20;            // Only alert if the fill is this recent (Python: 20)

string   g_syms[];
datetime g_lastM5[];
long     g_lastKey[];
bool     g_loggedErr[];
int      g_nSym = 0;

//+------------------------------------------------------------------+
int OnInit()
  {
   g_tpR = (InpTpR > 0.0 ? InpTpR : 1.0);   // alert text always shows a TP; the order TP is set in OpenTrade
   string info = E3_SetupServerTime(InpAutoDetectOffset, InpServerUTCOffsetHours, InpServerDST);
   Print("E3-B EA: ", info);
   g_nSym = 0;
   if(InpScanList)
     {
      string parts[];
      int k = StringSplit(InpBaseSymbols, ',', parts);
      for(int i = 0; i < k; i++)
        {
         string b = parts[i];
         StringTrimLeft(b);
         StringTrimRight(b);
         if(StringLen(b) == 0)
            continue;
         string nm = b + InpSymbolSuffix;
         if(!SymbolSelect(nm, true))
           {
            Print("E3-B EA: symbol not found on this server: ", nm, " (check the suffix; see Market Watch)");
            continue;
           }
         AddSymbol(nm);
        }
     }
   else
     {
      AddSymbol(_Symbol);
      string u = _Symbol;
      StringToUpper(u);
      if(StringFind(u, "EURUSD") < 0 && StringFind(u, "GBPUSD") < 0 && StringFind(u, "USDJPY") < 0 &&
         StringFind(u, "XAUUSD") < 0 && StringFind(u, "USDCAD") < 0)
         Print("E3-B EA: note - E3-B was only validated on EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD (chart is ", _Symbol, ")");
     }
   if(g_nSym == 0)
     {
      Print("E3-B EA: no symbols to scan");
      return(INIT_FAILED);
     }
   string mode = (InpAllowTrading ? "TRADING ENABLED" : "ALERTS ONLY (InpAllowTrading=false)");
   Comment("E3-B EA: ", mode, "  symbols: ", g_nSym);
   Print("E3-B EA: ", mode);
   if(InpAllowTrading && AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_REAL && !InpAllowLiveAccount)
      Print("E3-B EA: REAL account detected and InpAllowLiveAccount=false -> will NOT trade, alerts only.");
   EventSetTimer(2);
   return(INIT_SUCCEEDED);
  }

void AddSymbol(const string nm)
  {
   g_nSym++;
   ArrayResize(g_syms, g_nSym);
   ArrayResize(g_lastM5, g_nSym);
   ArrayResize(g_lastKey, g_nSym);
   ArrayResize(g_loggedErr, g_nSym);
   g_syms[g_nSym - 1] = nm;
   g_lastM5[g_nSym - 1] = 0;
   g_lastKey[g_nSym - 1] = 0;
   g_loggedErr[g_nSym - 1] = false;
   if(MQLInfoInteger(MQL_TESTER) == 0)
     {
      string gv = "E3B_EA_" + nm + "_last";
      if(GlobalVariableCheck(gv))
         g_lastKey[g_nSym - 1] = (long)GlobalVariableGet(gv);
     }
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   Comment("");
  }

void OnTick()  { Step(); }
void OnTimer() { Step(); }

//+------------------------------------------------------------------+
void Step()
  {
   for(int i = 0; i < g_nSym; i++)
      ProcessSymbol(i);
   if(InpAllowTrading)
      FlattenDue();                                   // trading code path only when enabled
  }

void ProcessSymbol(const int idx)
  {
   string sym = g_syms[idx];
   datetime m5 = iTime(sym, PERIOD_M5, 0);
   if(m5 == 0 || m5 == g_lastM5[idx])
      return;                                         // evaluate once per new M5 bar (closed bars only)
   if(!E3_Compute(sym, InpHistoryDays, InpD1Days, false))
     {
      if(!g_loggedErr[idx])
         Print("E3-B EA ", sym, ": waiting for data - ", g_err);
      g_loggedErr[idx] = true;
      return;                                         // retried on the next timer/tick
     }
   g_loggedErr[idx] = false;
   g_lastM5[idx] = m5;
   long nowUtc = E3_SrvToUtc((long)TimeTradeServer());
   long maxKey = g_lastKey[idx];
   for(int i = 0; i < g_nSig; i++)
     {
      long key = E3_SigKey(g_sig[i]);
      if(key <= g_lastKey[idx])
         continue;
      if(nowUtc - g_sig[i].barUtc > (long)InpFreshMinutes * 60)
         continue;
      E3_Notify(E3_SignalText(sym, g_sig[i]), InpAlertPopup, InpAlertPush, InpAlertLog);
      if(key > maxKey)
         maxKey = key;
      if(InpAllowTrading && (nowUtc - g_sig[i].barUtc <= (long)InpTradeMaxAgeMin * 60))
         OpenTrade(sym, g_sig[i]);
     }
   if(maxKey > g_lastKey[idx])
     {
      g_lastKey[idx] = maxKey;
      if(MQLInfoInteger(MQL_TESTER) == 0)
         GlobalVariableSet("E3B_EA_" + sym + "_last", (double)maxKey);
     }
  }

//+==================================================================+
//|  TRADING CODE BELOW - only reachable when InpAllowTrading = true  |
//+==================================================================+
int CountMyPositions()
  {
   int c = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0)
         continue;
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic)
         c++;
     }
   return(c);
  }

bool HaveSignalPosition(const string tag)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0)
         continue;
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic)
         continue;
      if(StringFind(PositionGetString(POSITION_COMMENT), tag) == 0)
         return(true);
     }
   return(false);
  }

double LotsForRisk(const string sym, const ENUM_ORDER_TYPE type, const double price, const double sl)
  {
   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   double riskMoney = equity * InpRiskPercent / 100.0;
   double pl = 0.0;
   if(!OrderCalcProfit(type, sym, 1.0, price, sl, pl) || pl == 0.0)
      return(0.0);
   double lossPerLot = MathAbs(pl);
   double lots = riskMoney / lossPerLot;
   double step = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   double vmin = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   double vmax = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
   if(step <= 0.0)
      step = 0.01;
   lots = MathFloor(lots / step + 1e-9) * step;     // round DOWN: never exceed the risk budget
   if(lots < vmin)
      return(0.0);
   if(lots > vmax)
      lots = vmax;
   return(NormalizeDouble(lots, 8));
  }

void OpenTrade(const string sym, const E3Sig &s)
  {
   if(!InpAllowTrading)
      return;                                         // belt and braces
   if(AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_REAL && !InpAllowLiveAccount)
     {
      Print("E3-B EA: real account and InpAllowLiveAccount=false - trade skipped");
      return;
     }
   if(TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) == 0 || MQLInfoInteger(MQL_TRADE_ALLOWED) == 0)
     {
      Print("E3-B EA: Algo Trading is disabled in the terminal/EA settings - trade skipped");
      return;
     }
   if(CountMyPositions() >= InpMaxPositions)
     {
      Print("E3-B EA: max positions reached - skipped ", sym);
      return;
     }
   string tag = "E3B|" + IntegerToString(s.barUtc);
   if(HaveSignalPosition(tag))
      return;
   if(SymbolInfoInteger(sym, SYMBOL_TRADE_MODE) != SYMBOL_TRADE_MODE_FULL)
     {
      Print("E3-B EA: trading is not fully enabled for ", sym, " - skipped");
      return;
     }
   MqlTick tk;
   if(!SymbolInfoTick(sym, tk))
      return;
   ENUM_ORDER_TYPE type = (s.side > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
   double price = (s.side > 0 ? tk.ask : tk.bid);
   if(MathAbs(price - s.entry) > InpMaxDriftATR * s.atr)
     {
      Print("E3-B EA: price drifted too far from the signal entry - skipped ", sym);
      return;
     }
   double sl = s.sl;
   if((price - sl) * s.side <= 0.0)
     {
      Print("E3-B EA: price already beyond the stop - skipped ", sym);
      return;
     }
   double risk = (price - sl) * s.side;
   double tp = (InpTpR > 0.0 ? price + s.side * risk * InpTpR : 0.0);
   int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   double pt = SymbolInfoDouble(sym, SYMBOL_POINT);
   double minDist = (double)SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * pt;
   if(risk < minDist || (tp != 0.0 && risk * InpTpR < minDist))
     {
      Print("E3-B EA: stop/target inside the broker stop level - skipped ", sym);
      return;
     }
   sl = NormalizeDouble(sl, digits);
   if(tp != 0.0)
      tp = NormalizeDouble(tp, digits);
   double lots = LotsForRisk(sym, type, price, sl);
   if(lots <= 0.0)
     {
      Print("E3-B EA: lot size below the broker minimum for ", InpRiskPercent, "% risk - skipped ", sym);
      return;
     }
   double margin = 0.0;
   if(OrderCalcMargin(type, sym, lots, price, margin) && margin > AccountInfoDouble(ACCOUNT_MARGIN_FREE))
     {
      Print("E3-B EA: not enough free margin - skipped ", sym);
      return;
     }
   CTrade trade;
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviationPoints);
   trade.SetTypeFillingBySymbol(sym);
   string cmt = tag + "|" + IntegerToString(s.flatUtc);
   bool ok = (s.side > 0 ? trade.Buy(lots, sym, 0.0, sl, tp, cmt) : trade.Sell(lots, sym, 0.0, sl, tp, cmt));
   if(!ok)
      Print("E3-B EA: order failed on ", sym, " retcode ", trade.ResultRetcode(), " ", trade.ResultRetcodeDescription());
   else
      Print("E3-B EA: order sent ", sym, " ", (s.side > 0 ? "BUY " : "SELL "), DoubleToString(lots, 2), " lots, SL ",
            DoubleToString(sl, digits), " TP ", DoubleToString(tp, digits));
  }

// close this EA's positions once the session flatten time has passed (comment "E3B|<barUtc>|<flatUtc>")
void FlattenDue()
  {
   if(!InpAllowTrading || !InpFlattenAtSession)
      return;
   long nowUtc = E3_SrvToUtc((long)TimeTradeServer());
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0)
         continue;
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic)
         continue;
      string c = PositionGetString(POSITION_COMMENT);
      string p[];
      if(StringSplit(c, '|', p) < 3 || p[0] != "E3B")
         continue;
      long flat = StringToInteger(p[2]);
      if(flat > 0 && nowUtc >= flat)
        {
         CTrade trade;
         trade.SetExpertMagicNumber(InpMagic);
         trade.SetDeviationInPoints(InpDeviationPoints);
         if(!trade.PositionClose(tk))
            Print("E3-B EA: flatten failed ticket ", tk, " retcode ", trade.ResultRetcode());
        }
     }
  }
//+------------------------------------------------------------------+
