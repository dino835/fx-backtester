// Minimal MQL5 -> C++ shim, ONLY for testing E3B_Core.mqh off-terminal (see README in mt5/tests).
// It is not part of the indicator/EA. Dynamic MQL arrays are mapped to DArr<T>.
#pragma once
#include <vector>
#include <string>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <algorithm>
#include <type_traits>

typedef std::string string;
typedef long long   datetime;
typedef long long   ulong_t;

template <class T> struct DArr
  {
   std::vector<T> v;
   T &operator[](long i) { return v[(size_t)i]; }
   const T &operator[](long i) const { return v[(size_t)i]; }
  };

template <class T> int ArrayResize(DArr<T> &a, long n, long reserve = 0) { a.v.resize((size_t)n); return (int)n; }
template <class T> int ArraySize(const DArr<T> &a) { return (int)a.v.size(); }
template <class T> void ArraySetAsSeries(DArr<T> &, bool) {}

template <class A, class B> typename std::common_type<A, B>::type MathMax(A a, B b) { return a > b ? a : b; }
template <class A, class B> typename std::common_type<A, B>::type MathMin(A a, B b) { return a < b ? a : b; }
template <class A> A MathAbs(A a) { return a < 0 ? -a : a; }
inline double MathRound(double x) { return std::round(x); }

enum ENUM_TIMEFRAMES { PERIOD_M5 = 5, PERIOD_H1 = 60 };
#define MQL_TESTER 1

struct MqlRates { datetime time; double open, high, low, close; long tick_volume; int spread; long real_volume; };

inline string IntegerToString(long x) { return std::to_string(x); }

// ---- test data hooks -----------------------------------------------------
struct TestFeed
  {
   std::vector<MqlRates> m5, h1;   // time = SERVER seconds
   long nowSrv = 0;
  };
extern TestFeed g_feed;

inline long TimeTradeServer() { return g_feed.nowSrv; }
inline long TimeGMT() { return 0; }
inline long MQLInfoInteger(int) { return 1; }

inline int CopyRates(const string &, ENUM_TIMEFRAMES tf, int, int count, DArr<MqlRates> &out)
  {
   std::vector<MqlRates> &src = (tf == PERIOD_M5 ? g_feed.m5 : g_feed.h1);
   std::vector<MqlRates> tmp;
   for(auto &r : src) if(r.time <= g_feed.nowSrv) tmp.push_back(r);   // bars that have started (incl. forming)
   long from = (long)tmp.size() - count; if(from < 0) from = 0;
   out.v.assign(tmp.begin() + from, tmp.end());
   return (int)out.v.size();
  }
