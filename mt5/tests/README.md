# Off-terminal tests for E3B_Core.mqh

No MT5 needed. These scripts check that the MQL5 core gives the same signals as the unchanged Python `fxbt.signals.e3b`.

1. `build.sh` converts `../E3B_Core.mqh` to C++ with three regexes (dynamic arrays -> `DArr<T>`) and builds `harness.cpp` against `mql_shim.h` (a tiny stub of `CopyRates`, `TimeTradeServer`, `MathMax`, ...). Needs a C++17 compiler (`CXX="python -m ziglang c++"` works).
2. `py_reference.py` runs the Python engine (`pack_book` + `sig_e3`, cell E3-B) on CSV bars.
3. `compare.py <repo_root> <testdata_dir> <build_dir>` runs both on `<INST>_m5.csv` / `<INST>_h1.csv` (UTC, `time,open,high,low,close`) for the five symbols, under UTC / EU-DST (GMT+2/+3) / US-DST server clocks and several truncated "now" times, and diffs every signal (side, session, entry, SL, TP, ATR, flatten time, rejection flag). `make_inputs.py` writes the server-time CSVs using `zoneinfo`, independent of the MQL DST code.

Price data is **not** stored in the repo (fetch it yourself, e.g. with yfinance as in `fxbt/live/yahoo.py`).
