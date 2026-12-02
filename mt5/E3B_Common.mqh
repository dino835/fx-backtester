//+------------------------------------------------------------------+
//|                                                 E3B_Common.mqh   |
//|  Shared helpers for E3B_Indicator.mq5 and E3B_EA.mq5:             |
//|  server-time setup and signal text / alerts. No trading code.     |
//+------------------------------------------------------------------+
#include "E3B_Core.mqh"

// How the BROKER SERVER clock moves with daylight saving.
//  NONE : fixed offset all year           (Exness: always UTC+0)
//  EU   : +1h while Europe is on DST      (HeadWay: GMT+2 winter / GMT+3 summer, changes on EU dates)
//  US   : +1h while the US is on DST      (many "New York close" brokers: GMT+2 / GMT+3 on US dates)
enum E3_ServerDst
  {
   E3_DST_NONE = 0,   // fixed offset (Exness)
   E3_DST_EU   = 1,   // GMT+2/+3 following EU DST (HeadWay)
   E3_DST_US   = 2    // GMT+2/+3 following US DST
  };

//| Set up server-time conversion. Returns a one-line description.    |
string E3_SetupServerTime(const bool autoDetect, const double manualHours, const E3_ServerDst dst)
  {
   int base = (int)MathRound(manualHours * 3600.0);
   string how = "manual";
   if(autoDetect)
     {
      int cur = 0;
      if(E3_DetectServerOffset(cur))
        {
         base = E3_BaseFromCurrent(cur, (int)dst);
         how = "auto-detected (current offset " + DoubleToString(cur / 3600.0, 1) + "h)";
        }
      else
         how = "auto-detect unavailable (tester or bad clock) -> manual";
     }
   E3_ConfigureTime(base, (int)dst);
   string d = (dst == E3_DST_NONE ? "fixed" : (dst == E3_DST_EU ? "EU-DST" : "US-DST"));
   return("server base offset UTC" + (base >= 0 ? "+" : "") + DoubleToString(base / 3600.0, 1) + "h, " + d + ", " + how);
  }

string E3_Px(const string sym, const double p)
  {
   int dg = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   return(DoubleToString(p, dg));
  }

string E3_Stamp(const long srv, const long utc)
  {
   return(TimeToString((datetime)srv, TIME_DATE | TIME_MINUTES) + " server / " +
          TimeToString((datetime)utc, TIME_MINUTES) + " UTC");
  }

// symbol, direction, entry, SL, TP and time (kept well under the 255-char push limit)
string E3_SignalText(const string sym, const E3Sig &s)
  {
   string dir = (s.side > 0 ? "BUY" : "SELL");
   return("E3-B " + dir + " " + sym + " [" + E3_SessName(s.sess) + "] entry " + E3_Px(sym, s.entry) +
          " SL " + E3_Px(sym, s.sl) + " TP " + E3_Px(sym, s.tp) +
          " | bar " + E3_Stamp(s.barSrv, s.barUtc));
  }

long E3_SigKey(const E3Sig &s)
  {
   return(s.barUtc * 10 + s.sess * 2 + (s.side > 0 ? 1 : 0));
  }

//| Popup / push / log. Push needs Tools > Options > Notifications.  |
void E3_Notify(const string text, const bool popup, const bool push, const bool logIt)
  {
   if(logIt)
      Print(text);
   if(popup)
      Alert(text);
   if(push)
     {
      if(!SendNotification(text))
         Print("E3-B: SendNotification failed, error ", GetLastError(),
               " (set the MetaQuotes ID in Tools > Options > Notifications and enable push)");
     }
  }
//+------------------------------------------------------------------+
