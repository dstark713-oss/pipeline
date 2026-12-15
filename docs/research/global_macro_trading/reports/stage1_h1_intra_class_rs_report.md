# H1 Intra-class Relative Strength — H20

**Run timestamp UTC:** 2026-12-15T07:58:13.131939+00:00
**Inference status:** FULL_FROZEN_INFERENCE

## Frozen design

- Lookback RS20: sum of the previous 20 usable log returns, strictly prior to decision timestamp.
- Forecast horizon H20 only; H5 was deliberately not added after pooled ML challengers failed.
- Select exactly one highest-RS20 instrument within each fixed class per eligible date.
- Classes: equities (IMOEX/Nasdaq100/S&P500), crypto (BTC/ETH), commodities (Copper/Brent/Gold), rates_fx (RGBI/CNYRUB).
- RGBI and CNY/RUB are combined solely to create a two-member relative-choice group; this is heterogeneous and exploratory, not a claim they are economically equivalent.
- Require complete class cross-section and valid H20 canonical forward targets. No partial group, ticker-order tie-break, forward fill or synthetic returns.
- If the highest RS20 score is tied, abstain for that class/date and exclude it from selected-winner inference.
- Primary metric: selected instrument H20 cumulative log return minus equal-weight class mean H20 cumulative log return.
- Secondary diagnostic: top-1 hit rate; future ties share credit fractionally. Annual/class diagnostics are descriptive.
- Inference: circular moving-block bootstrap over full canonical decision calendar, 40 calendar-day blocks, 9,999 repetitions; four-class confirmatory family with Holm FWER.
- Minimum inferential coverage: 800 eligible class-date observations per class. Equal-weight pooled class aggregate is descriptive confirmatory support, not a fifth Holm test.

## Coverage and class diagnostics

| class_name  | evaluated_dates | complete_dates | selection_tie_rate | mean_top1_excess | mean_top1_hit_rate |
| ----------- | --------------- | -------------- | ------------------ | ---------------- | ------------------ |
| commodities | 13387           | 4421           | 0                  | 0.00276078       | 0.349016           |
| crypto      | 13387           | 3270           | 0                  | 0.00665068       | 0.52844            |
| equities    | 13387           | 8394           | 0                  | 0.0012684        | 0.380986           |
| rates_fx    | 13387           | 4587           | 0                  | 0.00881234       | 0.581644           |

## Class-level inference

| class_name           | n    | mean       | ci95_low     | ci95_high  | p_one_sided | holm_p_family4 | minimum_coverage_pass | gate_pass |
| -------------------- | ---- | ---------- | ------------ | ---------- | ----------- | -------------- | --------------------- | --------- |
| equities             | 8394 | 0.0012684  | -0.00220416  | 0.00467894 | 0.2272      | 0.3678         | True                  | False     |
| crypto               | 3270 | 0.00665068 | -0.000755284 | 0.0146312  | 0.0496      | 0.1488         | True                  | False     |
| commodities          | 4421 | 0.00276078 | -0.00308745  | 0.00898909 | 0.1839      | 0.3678         | True                  | False     |
| rates_fx             | 4587 | 0.00881234 | 0.00436455   | 0.013815   | 0.001       | 0.004          | True                  | True      |
| equal_weight_classes | 8789 | 0.0042892  | 0.00101217   | 0.00763305 | 0.0065      |                | True                  | True      |

## Annual diagnostics

| class_name  | year | eligible_dates | selected_excess_mean | hit_rate | selection_tie_rate |
| ----------- | ---- | -------------- | -------------------- | -------- | ------------------ |
| commodities | 2012 | 194            | 0.00228773           | 0.391753 | 0                  |
| commodities | 2013 | 45             | 0.00662094           | 0.533333 | 0                  |
| commodities | 2014 | 283            | 0.0166254            | 0.303887 | 0                  |
| commodities | 2015 | 286            | -0.0158374           | 0.241259 | 0                  |
| commodities | 2016 | 284            | -0.00933862          | 0.309859 | 0                  |
| commodities | 2017 | 355            | -0.00274182          | 0.346479 | 0                  |
| commodities | 2018 | 303            | 0.00681514           | 0.40264  | 0                  |
| commodities | 2019 | 301            | 0.0021837            | 0.385382 | 0                  |
| commodities | 2020 | 359            | 0.0274573            | 0.401114 | 0                  |
| commodities | 2021 | 357            | -0.00515791          | 0.277311 | 0                  |
| commodities | 2022 | 357            | 0.0112528            | 0.422969 | 0                  |
| commodities | 2023 | 357            | 0.000968269          | 0.319328 | 0                  |
| commodities | 2024 | 360            | -0.00269249          | 0.319444 | 0                  |
| commodities | 2025 | 280            | -0.00388487          | 0.389286 | 0                  |
| commodities | 2026 | 300            | 0.00623237           | 0.356667 | 0                  |
| crypto      | 2017 | 32             | -0.0139173           | 0.375    | 0                  |
| crypto      | 2018 | 365            | 0.020885             | 0.580822 | 0                  |
| crypto      | 2019 | 365            | 0.00453378           | 0.520548 | 0                  |
| crypto      | 2020 | 366            | -0.00158756          | 0.47541  | 0                  |
| crypto      | 2021 | 365            | 0.0127905            | 0.512329 | 0                  |
| crypto      | 2022 | 365            | 0.00801503           | 0.512329 | 0                  |
| crypto      | 2023 | 365            | -0.00401642          | 0.372603 | 0                  |
| crypto      | 2024 | 366            | 0.00175617           | 0.554645 | 0                  |
| crypto      | 2025 | 365            | 0.0142351            | 0.635616 | 0                  |
| crypto      | 2026 | 316            | 0.00484067           | 0.617089 | 0                  |
| equities    | 1997 | 70             | -0.0466296           | 0.314286 | 0                  |
| equities    | 1998 | 325            | 0.00211887           | 0.304615 | 0                  |
| equities    | 1999 | 313            | 0.0294737            | 0.520767 | 0                  |
| equities    | 2000 | 213            | -0.00989263          | 0.244131 | 0                  |
| equities    | 2001 | 160            | -0.00609539          | 0.29375  | 0                  |
| equities    | 2002 | 167            | 0.00103299           | 0.359281 | 0                  |
| equities    | 2003 | 92             | -0.026987            | 0.293478 | 0                  |
| equities    | 2004 | 347            | 0.00903369           | 0.43804  | 0                  |
| equities    | 2005 | 228            | 0.0333808            | 0.714912 | 0                  |
| equities    | 2006 | 230            | 0.00858943           | 0.5      | 0                  |
| equities    | 2007 | 252            | -0.00247686          | 0.289683 | 0                  |
| equities    | 2008 | 169            | 0.0193086            | 0.325444 | 0                  |
| equities    | 2009 | 314            | 0.0107345            | 0.557325 | 0                  |
| equities    | 2010 | 227            | -0.00637418          | 0.356828 | 0                  |
| equities    | 2011 | 285            | -0.00803425          | 0.280702 | 0                  |
| equities    | 2012 | 206            | -0.0025604           | 0.247573 | 0                  |
| equities    | 2013 | 350            | 0.0044903            | 0.385714 | 0                  |
| equities    | 2014 | 351            | -0.00679911          | 0.282051 | 0                  |
| equities    | 2015 | 349            | -0.00714464          | 0.266476 | 0                  |
| equities    | 2016 | 350            | -0.00282025          | 0.302857 | 0                  |
| equities    | 2017 | 353            | 0.00523956           | 0.416431 | 0                  |
| equities    | 2018 | 355            | 0.00241627           | 0.430986 | 0                  |
| equities    | 2019 | 355            | -0.00262888          | 0.388732 | 0                  |
| equities    | 2020 | 353            | -0.00174045          | 0.433428 | 0                  |
| equities    | 2021 | 354            | -0.00435024          | 0.338983 | 0                  |
| equities    | 2022 | 326            | -0.0180109           | 0.248466 | 0                  |
| equities    | 2023 | 355            | 0.00314686           | 0.459155 | 0                  |
| equities    | 2024 | 357            | 0.000239834          | 0.344538 | 0                  |
| equities    | 2025 | 357            | 0.00582606           | 0.462185 | 0                  |
| equities    | 2026 | 231            | 0.0094711            | 0.463203 | 0                  |
| rates_fx    | 2013 | 215            | -0.00371531          | 0.432558 | 0                  |
| rates_fx    | 2014 | 352            | 0.0317482            | 0.767045 | 0                  |
| rates_fx    | 2015 | 356            | 0.0184745            | 0.674157 | 0                  |
| rates_fx    | 2016 | 357            | 0.00399475           | 0.579832 | 0                  |
| rates_fx    | 2017 | 359            | 0.00231784           | 0.5961   | 0                  |
| rates_fx    | 2018 | 360            | -0.00454944          | 0.388889 | 0                  |
| rates_fx    | 2019 | 359            | 0.00252329           | 0.593315 | 0                  |
| rates_fx    | 2020 | 360            | 0.0124756            | 0.583333 | 0                  |
| rates_fx    | 2021 | 361            | 0.00192368           | 0.562327 | 0                  |
| rates_fx    | 2022 | 336            | 0.0353337            | 0.592262 | 0                  |
| rates_fx    | 2023 | 362            | 0.0073987            | 0.61326  | 0                  |
| rates_fx    | 2024 | 362            | 0.000818478          | 0.566298 | 0                  |
| rates_fx    | 2025 | 363            | 0.00707757           | 0.619835 | 0                  |
| rates_fx    | 2026 | 85             | -0.00775495          | 0.317647 | 0                  |

## Interpretation boundary

This is a historical forward-origin ranking-rule test, not an untouched holdout, portfolio backtest or executable P&L. Four class-specific confirmatory tests are Holm-adjusted. The rates_fx class is deliberately heterogeneous and its result must not be generalized to a natural asset class. Crypto has only two instruments; its pairwise choice is intrinsically narrow. Vendor continuous assumptions remain for Brent/Copper/Gold.

No Sharpe, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.

## Output files

- class_date_metrics.csv
- selected_top1.csv
- annual_metrics.csv
- inference.csv
- run_metadata.json

Commit presence does not imply local tests or SQLite execution have run.
