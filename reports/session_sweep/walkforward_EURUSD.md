# Walk-forward: EURUSD, session_sweep (relaxed base)

Grid {'max_closes_outside': [2, 99], 'fib_range': ['session', 'none'], 'entry_at': ['edge', 'mid']}; objective expectancy_r (min 10 train trades); 4y train / 1y test, rolling; tuning window only.

| train                  | test                   | best_params                                                           |   train_expectancy_r |   train_trades |   test_expectancy_r |   test_trades |   test_win_rate |   test_max_dd |
|:-----------------------|:-----------------------|:----------------------------------------------------------------------|---------------------:|---------------:|--------------------:|--------------:|----------------:|--------------:|
| 2012-01-01..2016-01-01 | 2016-01-01..2017-01-01 | {'max_closes_outside': 99, 'fib_range': 'session', 'entry_at': 'mid'} |               -0.175 |             32 |              -0.507 |            12 |           0.333 |        -0.036 |
| 2013-01-01..2017-01-01 | 2017-01-01..2018-01-01 | {'max_closes_outside': 2, 'fib_range': 'session', 'entry_at': 'mid'}  |                0.033 |             10 |              -1.080 |             1 |           0.000 |        -0.010 |
| 2014-01-01..2018-01-01 | 2018-01-01..2019-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}    |               -0.355 |             47 |              -0.089 |            14 |           0.429 |        -0.031 |
| 2015-01-01..2019-01-01 | 2019-01-01..2020-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}    |               -0.317 |             50 |              -0.425 |            11 |           0.364 |        -0.030 |
| 2016-01-01..2020-01-01 | 2020-01-01..2021-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'}   |               -0.289 |            126 |              -0.301 |            30 |           0.333 |        -0.047 |
| 2017-01-01..2021-01-01 | 2021-01-01..2022-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'}   |               -0.231 |            125 |              -0.155 |            27 |           0.444 |        -0.034 |

Stitched out-of-sample trades:

|                |      value |
|:---------------|-----------:|
| trades         |     95.000 |
| win_rate       |      0.379 |
| profit_factor  |      0.554 |
| expectancy_r   |     -0.277 |
| expectancy_usd |   -137.713 |
| avg_win_r      |      0.917 |
| avg_loss_r     |     -1.005 |
| net_pnl        | -13082.739 |
| total_costs    |   2324.825 |
| sum_r          |    -26.298 |