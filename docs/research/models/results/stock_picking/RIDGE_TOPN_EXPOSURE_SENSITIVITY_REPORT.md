# Ridge H20 — TOP-N and Exposure Sensitivity

## Frozen experiment
- OOS signal dates: 1,904.
- Signal window: 2016-01-13 to 2024-10-10.
- Folds: wf1, wf2, wf3, wf4; final_lockbox excluded.
- Variants: 8 (TOP5/TOP10 x 0.25/0.50/0.75/1.00).
- Reference transaction cost: 10.0 bps per side.
- Holding: 20 source sessions; close signal, next-session adjusted-open execution.
- Same OOS dates, price source, holding mechanics and cost assumption across all variants.
- TOP-N selects by Ridge prediction only; future target values are never used for selection.
- Exposure fraction scales each daily vintage's normal 1/20 NAV allocation. Residual capital remains cash.
- Baseline: Ridge TOP10 x 1.00 (current configuration).

## Eight variants
| top_n | exposure_fraction | is_baseline | cagr   | annualized_volatility | sharpe_rf0 | max_drawdown | daily_cvar_95 | daily_cvar_99 | mean_gross_exposure | mean_cash_weight | annualized_turnover |
| ----- | ----------------- | ----------- | ------ | --------------------- | ---------- | ------------ | ------------- | ------------- | ------------------- | ---------------- | ------------------- |
| 5     | 0.2500            | False       | 0.0396 | 0.0462                | 0.8647     | -0.0983      | -0.0070       | -0.0115       | 0.2158              | 0.7842           | 2.2833              |
| 5     | 0.5000            | False       | 0.0782 | 0.0927                | 0.8590     | -0.1893      | -0.0141       | -0.0232       | 0.4308              | 0.5692           | 4.5466              |
| 5     | 0.7500            | False       | 0.1155 | 0.1396                | 0.8533     | -0.2735      | -0.0213       | -0.0352       | 0.6451              | 0.3549           | 6.8013              |
| 5     | 1.0000            | False       | 0.1511 | 0.1864                | 0.8486     | -0.3505      | -0.0285       | -0.0474       | 0.8560              | 0.1440           | 9.0263              |
| 10    | 0.2500            | False       | 0.0450 | 0.0429                | 1.0483     | -0.0879      | -0.0065       | -0.0107       | 0.2160              | 0.7840           | 1.7971              |
| 10    | 0.5000            | False       | 0.0896 | 0.0861                | 1.0390     | -0.1700      | -0.0132       | -0.0216       | 0.4310              | 0.5690           | 3.5735              |
| 10    | 0.7500            | False       | 0.1334 | 0.1299                | 1.0296     | -0.2465      | -0.0198       | -0.0328       | 0.6453              | 0.3547           | 5.3409              |
| 10    | 1.0000            | True        | 0.1759 | 0.1737                | 1.0203     | -0.3161      | -0.0265       | -0.0441       | 0.8567              | 0.1433           | 7.0936              |

## Baseline-relative differences
Differences below are variant minus the current TOP10 x 1.00 baseline.
| top_n | exposure_fraction | is_baseline | cagr_delta | mdd_delta | cvar95_delta |
| ----- | ----------------- | ----------- | ---------- | --------- | ------------ |
| 5     | 0.2500            | False       | -0.1363    | 0.2178    | 0.0195       |
| 5     | 0.5000            | False       | -0.0977    | 0.1268    | 0.0124       |
| 5     | 0.7500            | False       | -0.0604    | 0.0426    | 0.0052       |
| 5     | 1.0000            | False       | -0.0248    | -0.0344   | -0.0019      |
| 10    | 0.2500            | False       | -0.1309    | 0.2282    | 0.0200       |
| 10    | 0.5000            | False       | -0.0864    | 0.1461    | 0.0134       |
| 10    | 0.7500            | False       | -0.0425    | 0.0696    | 0.0067       |
| 10    | 1.0000            | True        | 0.0000     | 0.0000    | 0.0000       |

## Interpretation limits
- This is a fixed sensitivity comparison, not a search for a winning parameter combination.
- Lower exposure mechanically reduces market exposure and may reduce drawdown; it does not demonstrate improved selector quality.
- TOP5 is more concentrated than TOP10. Compare return and risk jointly, including CVaR and concentration diagnostics.
- Adjusted prices do not reinvest cash dividends. Market impact, taxes, capacity and actual cash yield are not modeled.
- The historical OOS folds were previously inspected; this is not untouched independent confirmation or a live-trading recommendation.
