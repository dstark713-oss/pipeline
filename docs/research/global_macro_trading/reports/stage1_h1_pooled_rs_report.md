# H1 pooled simple Relative Strength — historical forward ranking evaluation

**Run timestamp (UTC):** 2026-12-14T10:53:29.864634+00:00
**Status:** FULL FROZEN INFERENCE

## Frozen specification

- Fixed ten-instrument inter-class pool: IMOEX, BTC, ETH, NASDAQ100, SP500, COPPER, BRENT, GOLD, RGBI, CNYRUB.
- Primary score: cumulative trailing 20 usable log returns (RS20); RS60 is secondary descriptive only.
- Targets: future cumulative log returns H5 primary and H20 secondary, under the canonical usable-observation convention.
- PIT rule: latest strictly prior usable close, source age <= 3 calendar days; complete ten-name cross-section required.
- Each decision date is evaluated only if all ten assets have valid RS20 features and all ten forward targets for the horizon.
- Top-5 is selected by descending RS20; exact cutoff ties are excluded from Top5 spread inference, never broken by ticker order.
- Rank IC uses per-date Spearman; date-level metrics are equally weighted over the complete ordered decision calendar.
- Inference: circular moving-block bootstrap, block=40, repetitions=9999, seed base=20261214; missing dates remain missing.
- Confirmatory family: RS20 × (Rank IC, Top5-All, Top5-Bottom5) × (H5, H20), Holm FWER family size 6; one-sided positive-effect tests.
- Minimum inferential coverage: 800 eligible dates per metric/horizon.
- RS60, Hit Rate, annual breakdown and coverage diagnostics are secondary/descriptive and cannot rescue a failed RS20 gate.

## Important interpretation boundary

This is a deterministic ranking-rule test, not a fitted model test. No train/test fitting split is required: every score is computed strictly from information available before its decision timestamp, and the rule was frozen before the local confirmatory run. This is a historical forward-origin test, not an untouched holdout sample: every feature precedes its own label, but the hypothesis was selected during the broader research process. Chronological date-level inference accounts for serial dependence and overlapping forward labels. Holm correction covers only this registered six-test family, not all prior research hypotheses. The results are not a portfolio backtest and do not establish executable P&L.

No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.

## Coverage

- Decision dates in canonical calendar: 13,484
- Panel rows: 134,840
- Dates with complete ten-name RS20 features: 2,843

### Complete target dates by horizon

| horizon | status                          | dates |
| ------- | ------------------------------- | ----- |
| 5       | INCOMPLETE_TARGET_CROSS_SECTION | 30    |
| 5       | OK                              | 2813  |
| 20      | INCOMPLETE_TARGET_CROSS_SECTION | 111   |
| 20      | OK                              | 2732  |

### Feature exclusions

| reason                        | rows  |
| ----------------------------- | ----- |
| NO_PRIOR_OR_PIT_ROW           | 53623 |
| INSUFFICIENT_OR_BROKEN_RS60   | 7633  |
| PIT_STATUS_OR_AGE_OVER_3_DAYS | 1844  |

### Tie diagnostics

| horizon | rs20_cutoff_tie_dates | future_top_half_cutoff_tie_dates |
| ------- | --------------------- | -------------------------------- |
| 5       | 0                     | 0                                |
| 20      | 0                     | 0                                |

### Exclusions and data assumptions

- Maximum feature age: 3 calendar days.
- All ten instruments must be present. No partial-pool Top-5 comparisons are used.
- Brent, Copper and Gold targets retain the existing vendor-continuous-series assumption; this is not verified same-contract futures P&L.
- No forward-fill, synthetic bars, zero-return imputation or ticker-order tie-break.

## Confirmatory inference

| horizon | metric_label       | n    | mean       | ci95_low     | ci95_high  | p_one_sided | holm_p_family6 | gate_pass |
| ------- | ------------------ | ---- | ---------- | ------------ | ---------- | ----------- | -------------- | --------- |
| 5       | Rank IC RS20       | 2813 | 0.0200476  | -0.0133609   | 0.0520017  | 0.1112      | 0.1112         | False     |
| 5       | Top5 minus All10   | 2813 | 0.00129282 | 1.40617e-05  | 0.00265811 | 0.0307      | 0.0858         | False     |
| 5       | Top5 minus Bottom5 | 2813 | 0.00258563 | -1.35328e-05 | 0.00525719 | 0.0286      | 0.0858         | False     |
| 20      | Rank IC RS20       | 2732 | 0.0643773  | 0.0102127    | 0.119602   | 0.0103      | 0.0412         | True      |
| 20      | Top5 minus All10   | 2732 | 0.00548287 | 0.00148191   | 0.00949285 | 0.0046      | 0.0276         | True      |
| 20      | Top5 minus Bottom5 | 2732 | 0.0109657  | 0.00309206   | 0.019185   | 0.0055      | 0.0276         | True      |

Gate pass requires all of: at least the frozen minimum date count, positive mean, lower 95% CI above zero, and Holm-adjusted one-sided p < .05. This is a deliberately strict statistical gate; practical effect size and temporal stability are assessed separately and are not inferred from significance alone.

## Annual diagnostics

| horizon | year | n_dates | mean_rank_ic_rs20 | positive_fraction_rank_ic_rs20 | n_rank_ic_rs20 | mean_rs20_top5_all_spread | positive_fraction_rs20_top5_all_spread | n_rs20_top5_all_spread | mean_rs20_top5_bottom5_spread | positive_fraction_rs20_top5_bottom5_spread | n_rs20_top5_bottom5_spread | mean_top5_hit_rate | positive_fraction_top5_hit_rate | n_top5_hit_rate |
| ------- | ---- | ------- | ----------------- | ------------------------------ | -------------- | ------------------------- | -------------------------------------- | ---------------------- | ----------------------------- | ------------------------------------------ | -------------------------- | ------------------ | ------------------------------- | --------------- |
| 5       | 2017 | 31      | 0.0783969         | 0.612903                       | 31             | 0.0138885                 | 0.806452                               | 31                     | 0.0277771                     | 0.806452                                   | 31                         | 0.516129           | 1                               | 31              |
| 5       | 2018 | 320     | 0.0645833         | 0.553125                       | 320            | 0.00387797                | 0.596875                               | 320                    | 0.00775595                    | 0.596875                                   | 320                        | 0.52875            | 0.9875                          | 320             |
| 5       | 2019 | 316     | -0.0296509        | 0.477848                       | 316            | -0.000921659              | 0.468354                               | 316                    | -0.00184332                   | 0.468354                                   | 316                        | 0.505696           | 0.987342                        | 316             |
| 5       | 2020 | 353     | 0.0650528         | 0.560907                       | 353            | 0.00423755                | 0.555241                               | 353                    | 0.00847509                    | 0.555241                                   | 353                        | 0.508215           | 0.991501                        | 353             |
| 5       | 2021 | 354     | 0.0292758         | 0.539548                       | 354            | 0.000963111               | 0.531073                               | 354                    | 0.00192622                    | 0.531073                                   | 354                        | 0.511299           | 1                               | 354             |
| 5       | 2022 | 325     | 0.00923077        | 0.538462                       | 325            | 0.00107279                | 0.538462                               | 325                    | 0.00214558                    | 0.538462                                   | 325                        | 0.496              | 0.987692                        | 325             |
| 5       | 2023 | 355     | -0.0378489        | 0.44507                        | 355            | -0.00156744               | 0.461972                               | 355                    | -0.00313489                   | 0.461972                                   | 355                        | 0.490704           | 0.994366                        | 355             |
| 5       | 2024 | 357     | -0.00249554       | 0.507003                       | 357            | -0.000898472              | 0.509804                               | 357                    | -0.00179694                   | 0.509804                                   | 357                        | 0.517087           | 0.991597                        | 357             |
| 5       | 2025 | 299     | 0.0382892         | 0.541806                       | 299            | 0.00112684                | 0.535117                               | 299                    | 0.00225368                    | 0.535117                                   | 299                        | 0.518395           | 0.989967                        | 299             |
| 5       | 2026 | 103     | 0.0894969         | 0.621359                       | 103            | 0.00593458                | 0.660194                               | 103                    | 0.0118692                     | 0.660194                                   | 103                        | 0.559223           | 0.980583                        | 103             |
| 20      | 2017 | 28      | 0.0203463         | 0.464286                       | 28             | 0.0358676                 | 0.928571                               | 28                     | 0.0717351                     | 0.928571                                   | 28                         | 0.471429           | 1                               | 28              |
| 20      | 2018 | 302     | -0.0136063        | 0.460265                       | 302            | -0.000905871              | 0.466887                               | 302                    | -0.00181174                   | 0.466887                                   | 302                        | 0.519205           | 0.996689                        | 302             |
| 20      | 2019 | 296     | -0.017199         | 0.445946                       | 296            | -0.0049103                | 0.462838                               | 296                    | -0.00982059                   | 0.462838                                   | 296                        | 0.514865           | 0.976351                        | 296             |
| 20      | 2020 | 353     | 0.179191          | 0.699717                       | 353            | 0.0167205                 | 0.685552                               | 353                    | 0.033441                      | 0.685552                                   | 353                        | 0.565439           | 0.994334                        | 353             |
| 20      | 2021 | 354     | 0.0676596         | 0.564972                       | 354            | 0.00468769                | 0.590395                               | 354                    | 0.00937537                    | 0.590395                                   | 354                        | 0.533898           | 1                               | 354             |
| 20      | 2022 | 325     | -0.00180886       | 0.452308                       | 325            | 0.00548102                | 0.476923                               | 325                    | 0.010962                      | 0.476923                                   | 325                        | 0.494769           | 0.987692                        | 325             |
| 20      | 2023 | 355     | 0.109654          | 0.611268                       | 355            | 0.00458139                | 0.614085                               | 355                    | 0.00916279                    | 0.614085                                   | 355                        | 0.534085           | 0.988732                        | 355             |
| 20      | 2024 | 357     | 0.0196418         | 0.462185                       | 357            | 0.00129144                | 0.495798                               | 357                    | 0.00258288                    | 0.495798                                   | 357                        | 0.522689           | 0.997199                        | 357             |
| 20      | 2025 | 279     | 0.175062          | 0.655914                       | 279            | 0.0122517                 | 0.691756                               | 279                    | 0.0245034                     | 0.691756                                   | 279                        | 0.544086           | 0.996416                        | 279             |
| 20      | 2026 | 83      | 0.0374589         | 0.566265                       | 83             | 0.010279                  | 0.578313                               | 83                     | 0.0205579                     | 0.578313                                   | 83                         | 0.46988            | 0.975904                        | 83              |

## Secondary diagnostics

- Mean RS60 Rank IC H5: 0.027339
- Mean RS60 Rank IC H20: 0.0282741
- Mean Top-5 hit rate H5: 0.511198
- Mean Top-5 hit rate H20: 0.526647

## Files

- feature_target_panel.csv
- daily_metrics.csv
- date_coverage.csv
- annual_metrics.csv
- inference.csv
- run_metadata.json

## Runtime provenance

The script writes local outputs only. Committing this implementation does not imply that local unit tests or the SQLite experiment have run. The report is generated by the user's local execution.
