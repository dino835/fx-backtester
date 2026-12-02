// Off-terminal test harness: runs the REAL E3B_Core.mqh (mechanically converted to C++) on CSV bars.
//   harness <m5.csv> <h1.csv> <mode 0|1|2> <baseHours> <nowSrv>
// CSV: epoch_seconds(server),open,high,low,close
#include "mql_shim.h"
#include "E3B_Core_cpp.h"
TestFeed g_feed;

static void load(const char *p, std::vector<MqlRates> &out)
  {
   FILE *f = fopen(p, "r"); if(!f) { fprintf(stderr, "cannot open %s\n", p); exit(2); }
   char line[512];
   while(fgets(line, sizeof line, f))
     {
      MqlRates r{}; long long t;
      if(sscanf(line, "%lld,%lf,%lf,%lf,%lf", &t, &r.open, &r.high, &r.low, &r.close) == 5) { r.time = t; out.push_back(r); }
     }
   fclose(f);
  }

int main(int argc, char **argv)
  {
   if(argc < 6) { fprintf(stderr, "usage\n"); return 2; }
   load(argv[1], g_feed.m5); load(argv[2], g_feed.h1);
   int mode = atoi(argv[3]); int base = (int)(atof(argv[4]) * 3600);
   g_feed.nowSrv = atoll(argv[5]);
   E3_ConfigureTime(base, mode);
   bool ok = E3_Compute("TEST", 90, 800, true);
   if(!ok) { printf("ERR %s\n", g_err.c_str()); return 1; }
   for(int i = 0; i < g_nSig; i++)
     {
      const E3Sig &s = g_sig[i];
      printf("%lld,%d,%d,%.10f,%.10f,%.10f,%.10f,%lld,%d,%lld\n", (long long)s.barUtc, s.sess, s.side, s.entry, s.sl, s.tp, s.atr, (long long)s.flatUtc, s.rejection ? 1 : 0, (long long)s.barSrv);
     }
   fprintf(stderr, "bars=%d hunts=%d boxes=%d signals=%d d1days=%d\n", g_n, g_nh, g_nBox, g_nSig, g_nd);
   return 0;
  }
