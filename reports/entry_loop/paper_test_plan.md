# Paper-test plan: entry_loop_best (NOT started)

**Rules:** exactly as config/frozen/entry_loop_best.yaml. No changes during the test. Signals are computed on closed M5 bars only. Fills are simulated as paper/demo orders, with real quoted spreads logged at entry.

**Start:** Monday 2026-11-23, at the start of the Asian session. Start only on boss's go-ahead.

**Duration:** expected rate ~0.25 trades/week/pair, about 1.25 trades a week across the 5 markets (~65 a year).
- Interim review at 30 trades (~6 months).
- Decision at 60 trades or 12 months, whichever comes first.

**Fail-fast (stop at any time):**
- cumulative R <= -10R, or
- after 30 trades, avg R <= -0.15R, or
- realised costs average more than 1.5x the model.

**Pass bar at 60 trades:**
- avg R after real costs > 0, and
- PF >= 1.0, and
- max DD better than -15R, and
- not carried by one market (still > 0 with the best market removed).

**Honest limit:** with ~60 trades the standard error of avg R is about 0.15R, so a pass means "not refuted", not "proven". A pass leads to extending to 150 trades before any real money. Failing ends the MOM family.
