# H3-B: Direct EWMA vs HAR-RV comparison

This report is generated locally from the frozen OOS forecast artifact.

## Protocol

- Uses the frozen H3-B OOS prediction file; does not refit either model or rerun the full walk-forward.
- Paired rows require same decision date, instrument and realized target, with both forecasts valid.
- Primary: monthly expanding WF, row-weighted QLIKE over matched instrument/date rows.
- Confirmatory family: two two-sided tests, H5 and H20; Holm correction across these two p-values.
- Robustness: rolling-5Y WF, reported separately and not used to select the primary winner.
- Circular moving-block bootstrap: 9,999 replications, contiguous blocks of 40 unique decision dates; resampling is date-clustered and row-count weighted.
- Delta is QLIKE(EWMA) minus QLIKE(HAR): negative favors EWMA; positive favors HAR.
- No lambda tuning, feature changes, horizon selection or asset-specific model changes.

Input: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\h3_b_volatility\oos_predictions.csv

## Primary expanding-window results

| H | matched rows | dates | EWMA QLIKE | HAR QLIKE | delta EWMA-HAR | 95% CI | p | Holm p | Point winner |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| H5 | 15763 | 2188 | 0.598904 | 0.603314 | -0.004410 | [-0.044431, +0.030631] | 0.817100 | 0.817100 | EWMA |
| H20 | 15397 | 2173 | 0.467345 | 0.438463 | +0.028882 | [-0.007697, +0.065681] | 0.121800 | 0.243600 | HAR |

## Rolling-5Y robustness

| H | matched rows | dates | EWMA QLIKE | HAR QLIKE | delta EWMA-HAR | 95% CI | p (uncorrected) | Point winner |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| H5 | 15763 | 2188 | 0.598804 | 0.618344 | -0.019541 | [-0.082624, +0.028383] | 0.489100 | EWMA |
| H20 | 15397 | 2173 | 0.466985 | 0.506746 | -0.039761 | [-0.168999, +0.046751] | 0.484300 | EWMA |

## Decision rule

- EWMA supported at a horizon only if delta<0, the primary 95% block-bootstrap interval is entirely below zero, and Holm-adjusted p<0.05.
- HAR supported under the symmetric rule (delta>0, interval entirely above zero, Holm p<0.05).
- Otherwise the direct comparison is inconclusive at that horizon.
- Rolling-5Y consistency is robustness evidence, not a second opportunity to select the winner.

## Limitations

- This is forecast-loss comparison, not portfolio return, risk-adjusted performance or Risk Module survival.
- The daily close-to-close cumulative squared-return proxy is not intraday realized volatility.
- Brent, Gold and Copper remain under VENDOR_CONTINUOUS_ASSUMPTION.
- The comparison is conditional on the original H3-B OOS design and its forecast coverage.
