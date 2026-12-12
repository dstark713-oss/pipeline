# H3-B direct EWMA vs HAR-RV comparison — preregistered round

**Status:** protocol/code committed; user-side execution pending. No result or winner declared.

## Question

On the frozen H3-B out-of-sample forecast timestamps, does fixed EWMA(0.94) or pooled HAR-RV have lower QLIKE when compared directly on the same instrument/date/realized-target rows?

## Fixed scope

- Models only: EWMA(0.94) and existing pooled HAR-RV.
- No retraining, parameter search, lambda tuning, feature changes, asset-specific models, or rerun of GARCH.
- Source is the H3-B generated `oos_predictions.csv`; this preserves the original monthly walk-forward forecasts.
- Horizons: H5 and H20.
- Primary scheme: expanding WF.
- Robustness scheme: rolling 5Y WF.
- Universe: the ten approved tradable instruments; no universe changes.
- Primary aggregation: row-weighted QLIKE over matched instrument/date forecasts, matching the existing ALL_ASSETS metric convention.
- Delta definition: QLIKE(EWMA) − QLIKE(HAR). Negative favours EWMA; positive favours HAR.
- Inference: two-sided paired circular moving-block bootstrap over unique decision dates, 40-date blocks, 9,999 replications. Rows across instruments on a sampled date remain clustered together; date aggregates are row-count weighted.
- Confirmatory family: the two primary expanding-WF horizon comparisons (H5/H20), Holm correction across exactly two p-values.
- Rolling-5Y results are robustness only; raw p-values are shown without treating them as a second selection family.
- Winner criterion at a horizon: point delta sign, 95% block-bootstrap interval wholly on the corresponding side of zero, and Holm-adjusted primary p<0.05. Otherwise: inconclusive.

## Pairing and coverage

A row is included only when both models have a finite positive forecast and identical realized RV on the same decision_date/instrument_id. The script validates target equality after pairing and reports matched row/date counts. It does not penalize forecast coverage by imputation; coverage remains conditional and is stated explicitly.

## Interpretation boundaries

This is a forecast-loss comparison, not portfolio return, risk-adjusted performance, or Risk Module survival. H3-B's target remains cumulative future squared daily log returns, a daily close-to-close variance proxy rather than intraday realized volatility. Vendor continuous assumptions remain for Brent, Gold and Copper.

## Run

From repository root, after preserving the original H3-B output:

```powershell
git pull origin main
python -m unittest scripts.global_macro_research.volatility.tests.test_ewma_har -v
python -m scripts.global_macro_research.volatility.compare_ewma_har
```

The comparator reads existing local forecasts and writes a CSV under `data/gm_dataset/h3_b_volatility/` plus a dedicated Markdown report. It does not rerun H3-B. Default bootstrap count is 9,999; a smaller count is allowed only for a smoke test, not the final inference.
