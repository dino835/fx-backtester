# Paper-test plan: portfolio_loop_best (NOT started; replaces the entry_loop_best plan)

**Rules:** exactly as `config/frozen/portfolio_loop_best.yaml`. That's 6 fixed market cells: M5 momentum on XAU, EUR and GBP; M15 momentum on GBP, JPY and SPX. No changes during the test. Signals come from closed bars only. Orders are paper/demo limit orders, with real quoted spreads logged at entry.

**Start:** Monday 2026-11-23, at the start of the Asian session. Start only on boss's go-ahead.

**Duration:** the expected rate is about 2 trades a week (about 1 winner), roughly 100 trades a year.
- Interim review at 50 trades (about 6 months).
- Decision at 100 trades or 12 months, whichever comes first.

**Fail-fast (stop at any time):**
- cumulative R at or below −12R, or
- after 40 trades, avg R at or below −0.15R, or
- realised costs averaging more than 1.5× the model, or
- limit-fill rate below half the backtest's.

**Pass bar at 100 trades:**
- avg R after real costs above 0, and
- PF at least 1.0, and
- max DD better than −20R, and
- still above 0 with the best market removed.

**Honest limit:** at 100 trades the standard error of avg R is about 0.12R, so a pass means "not refuted". This setup reaches about 1 winner a week, not 10.
