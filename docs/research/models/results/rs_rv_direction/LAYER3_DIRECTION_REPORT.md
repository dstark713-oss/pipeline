# Layer 3 — Volatility direction forecast

## Frozen benchmark
Equal-weight RS TOP10, 10% per selected name. Layer 2 cash-heavy sizing is not a primary benchmark.

## Portfolio metrics
             variant  valid    n  ending_wealth     cagr  annualized_vol  max_drawdown   sharpe   calmar  mean_invested  mean_cash
pure_equal_weight_RS   True 5255       2.159877 0.037618        0.274298     -0.745632 0.274880 0.050451       1.000000   0.000000
    dynamic_logistic   True 5255       1.534039 0.020732        0.120658     -0.465700 0.230789 0.044518       0.458001   0.541999
          dynamic_gb   True 5255       1.516470 0.020168        0.121508     -0.465700 0.225530 0.043307       0.455462   0.544538

## OOS forecast scores
   model  n_dates  n_rows  mean_brier  mean_baseline_brier
      gb       65    2633    0.221470             0.250929
logistic       65    2633    0.224063             0.250929

## Brier skill inference
    mean   ci_low  ci_high  p_one_sided    model  mean_brier_skill  n_oos_dates  holm_adjusted_p
0.026866 0.005496 0.049141     0.011988 logistic          0.026866           65         0.011988
0.029459 0.009902 0.052308     0.002997       gb          0.029459           65         0.005994

## Random direction controls
           control valid       n  ending_wealth        cagr  annualized_vol  max_drawdown      sharpe      calmar  mean_invested   mean_cash
count   250.000000   250   250.0     250.000000  250.000000      250.000000  2.500000e+02  250.000000  250.000000     250.000000  250.000000
unique         NaN     1     NaN            NaN         NaN             NaN           NaN         NaN         NaN            NaN         NaN
top            NaN  True     NaN            NaN         NaN             NaN           NaN         NaN         NaN            NaN         NaN
freq           NaN   250     NaN            NaN         NaN             NaN           NaN         NaN         NaN            NaN         NaN
mean    124.500000   NaN  5255.0       1.612263    0.023107        0.121064 -4.657005e-01    0.249671    0.049617       0.462686    0.537314
std      72.312977   NaN     0.0       0.083650    0.002537        0.000523  5.562251e-17    0.020582    0.005447       0.001502    0.001502
min       0.000000   NaN  5255.0       1.387491    0.015829        0.119625 -4.657005e-01    0.190721    0.033989       0.457286    0.532427
25%      62.250000   NaN  5255.0       1.553902    0.021362        0.120737 -4.657005e-01    0.235322    0.045870       0.461717    0.536373
50%     124.500000   NaN  5255.0       1.607142    0.023013        0.121082 -4.657005e-01    0.248740    0.049416       0.462665    0.537335
75%     186.750000   NaN  5255.0       1.667582    0.024826        0.121420 -4.657005e-01    0.263399    0.053309       0.463627    0.538283
max     249.000000   NaN  5255.0       1.879231    0.030715        0.122415 -4.657005e-01    0.311875    0.065954       0.467573    0.542714

## Limits
Gross historical comparison; zero-yield cash; no transaction costs, slippage, capacity or dividend reinvestment.
A publication of this implementation is not evidence the local full-history run or tests have completed.
