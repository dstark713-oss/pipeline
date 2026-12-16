# Stage 3 / C4.0 — Marginal Tail Risk Data Gate

**Gate status: PASS**

Structural readiness and train-only tail-support diagnostics for all ten instruments × H5/H20.

## Automatic checks

- all_ten_instruments_loaded: PASS
- decision_calendar_nonempty: PASS
- target_panel_nonempty: PASS
- every_instrument_has_some_valid_h5_target: PASS
- every_instrument_has_some_valid_h20_target: PASS
- every_instrument_has_some_causal_ewma_h5_scale: PASS
- every_instrument_has_some_causal_ewma_h20_scale: PASS

## H3-B implementation audit

- EWMA lambda: 0.94
- GARCH architecture: one pooled omega/alpha/beta and pooled initial variance; separate instrument return sequences in likelihood/filter
- Previously recorded unique GARCH optimizer fits: 144
- Previously recorded optimizer failures: 19 (13.2%)
- Source: docs\research\global_macro_trading\reports\stage1_h3_b_volatility_report.md
- This is a review of the prior H3-B record, not a new GARCH refit.

## Instrument coverage

| Instrument | Usable observations | H5 targets | H20 targets | H5 EWMA scales | H20 EWMA scales |
|---|---:|---:|---:|---:|---:|
| IMOEX | 7262 | 7005 | 6505 | 7261 | 7261 |
| BTCUSDT_SPOT | 4459 | 4454 | 4439 | 4458 | 4458 |
| ETHUSDT_SPOT | 3310 | 3305 | 3290 | 3309 | 3309 |
| NASDAQ100_INDEX | 9297 | 9292 | 9277 | 9276 | 9276 |
| SP500_INDEX | 9297 | 9292 | 9277 | 9276 | 9276 |
| COPPER_FUT_YAHOO | 6293 | 5256 | 4060 | 6292 | 6292 |
| BRENT_FUT_YAHOO | 4746 | 4354 | 3723 | 4745 | 4745 |
| GOLD_FUT_YAHOO | 3750 | 3715 | 3614 | 3749 | 3749 |
| RGBI | 5916 | 5512 | 5035 | 5914 | 5914 |
| CNYRUB_TOM | 3429 | 3424 | 3409 | 3428 | 3428 |

## Per-instrument / horizon feasibility

| Instrument | H | Valid targets | EWMA scales | Standardized rows | Folds with train | Last train N | Last 90% exceedances | Last overlap clusters | Max year share | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| IMOEX | H5 | 7005 | 7261 | 7004 | 351 | 7003 | 701 | 212 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| IMOEX | H20 | 6505 | 7261 | 6504 | 350 | 6504 | 651 | 59 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| BTCUSDT_SPOT | H5 | 4454 | 4458 | 4453 | 147 | 4452 | 446 | 137 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| BTCUSDT_SPOT | H20 | 4439 | 4458 | 4438 | 146 | 4437 | 444 | 39 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| ETHUSDT_SPOT | H5 | 3305 | 3309 | 3304 | 109 | 3303 | 331 | 95 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| ETHUSDT_SPOT | H20 | 3290 | 3309 | 3289 | 109 | 3288 | 329 | 24 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| NASDAQ100_INDEX | H5 | 9292 | 9276 | 9271 | 442 | 9270 | 927 | 311 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| NASDAQ100_INDEX | H20 | 9277 | 9276 | 9256 | 441 | 9255 | 926 | 94 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| SP500_INDEX | H5 | 9292 | 9276 | 9271 | 442 | 9270 | 927 | 314 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| SP500_INDEX | H20 | 9277 | 9276 | 9256 | 441 | 9255 | 926 | 89 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| COPPER_FUT_YAHOO | H5 | 5256 | 6292 | 5256 | 315 | 5255 | 526 | 179 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| COPPER_FUT_YAHOO | H20 | 4060 | 6292 | 4060 | 314 | 4059 | 406 | 48 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| BRENT_FUT_YAHOO | H5 | 4354 | 4745 | 4353 | 232 | 4352 | 436 | 135 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| BRENT_FUT_YAHOO | H20 | 3723 | 4745 | 3722 | 232 | 3721 | 372 | 33 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| GOLD_FUT_YAHOO | H5 | 3715 | 3749 | 3714 | 179 | 3713 | 372 | 120 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| GOLD_FUT_YAHOO | H20 | 3614 | 3749 | 3613 | 178 | 3612 | 362 | 42 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| RGBI | H5 | 5512 | 5914 | 5511 | 287 | 5510 | 551 | 120 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| RGBI | H20 | 5035 | 5914 | 5034 | 286 | 5034 | 504 | 27 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| CNYRUB_TOM | H5 | 3424 | 3428 | 3423 | 164 | 3422 | 343 | 116 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |
| CNYRUB_TOM | H20 | 3409 | 3428 | 3408 | 163 | 3407 | 341 | 36 | 1.000 | DATA_AVAILABLE_REVIEW_REQUIRED |

## Method and limitations

- The forward target is the cumulative sum of the next H usable log returns, using the same decision/anchor/continuity geometry as H3-B.
- EWMA(0.94) uses the existing H3-B recursion. Its pooled initial variance is estimated strictly before each monthly fold start; each origin's recursion stops at its last source close available before that origin.
- For every monthly fold, the POT 90th-percentile threshold is calculated from admissible train rows only; all labels must have target-end dates strictly before the fold start.
- The overlap-cluster count groups exceedances whose forward target intervals overlap. It is a mechanical-overlap diagnostic, not a statistical independence test.
- No minimum independent-event count has been invented in C4.0. The report exposes counts for owner review before any model-specific sufficiency threshold is frozen.
- Vendor-continuous assumptions remain for Brent, Gold and Copper.

## Decision

- PASS authorizes the next implementation phase after owner review; it does not authorize OOS model fitting or claim statistical sufficiency.
- INSUFFICIENT_DATA is retained per asset × horizon; no instrument is silently dropped.
- No model is fitted and no OOS comparison is performed.
