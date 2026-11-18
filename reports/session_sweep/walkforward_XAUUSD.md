# Walk-forward: XAUUSD, session_sweep (relaxed base)

Grid {'max_closes_outside': [2, 99], 'fib_range': ['session', 'none'], 'entry_at': ['edge', 'mid']}; objective expectancy_r (min 10 train trades); 4y train / 1y test, rolling; tuning window only.

| train                  | test                   | best_params                                                         |   train_expectancy_r |   train_trades |   test_expectancy_r |   test_trades |   test_win_rate |   test_max_dd |
|:-----------------------|:-----------------------|:--------------------------------------------------------------------|---------------------:|---------------:|--------------------:|--------------:|----------------:|--------------:|
| 2012-01-01..2016-01-01 | 2016-01-01..2017-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |               -0.139 |             37 |               0.725 |             6 |           0.833 |        -0.008 |
| 2013-01-01..2017-01-01 | 2017-01-01..2018-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.047 |             38 |               0.671 |             2 |           1.000 |        -0.003 |
| 2014-01-01..2018-01-01 | 2018-01-01..2019-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.253 |             27 |              -0.379 |             4 |           0.500 |        -0.011 |
| 2015-01-01..2019-01-01 | 2019-01-01..2020-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.277 |             22 |               0.260 |             7 |           0.714 |        -0.006 |
| 2016-01-01..2020-01-01 | 2020-01-01..2021-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.333 |             20 |              -0.296 |            22 |           0.318 |        -0.042 |
| 2017-01-01..2021-01-01 | 2021-01-01..2022-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'} |               -0.046 |             61 |              -0.010 |            30 |           0.533 |        -0.021 |

Stitched out-of-sample trades:

|                |    value |
|:---------------|---------:|
| trades         |   71.000 |
| win_rate       |    0.521 |
| profit_factor  |    0.974 |
| expectancy_r   |   -0.011 |
| expectancy_usd |   -5.664 |
| avg_win_r      |    0.808 |
| avg_loss_r     |   -0.903 |
| net_pnl        | -402.177 |
| total_costs    |  714.899 |
| sum_r          |   -0.809 |