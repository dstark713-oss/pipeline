# Level 1 — Stage 2: Price & Market Baseline Features v1

**Status:** approved implementation contract  
**Scope:** first compact price-derived cross-sectional baseline, not an assertion that the candidate feature space is exhausted.

## Research framing

Version 1 is **Price & Market Baseline**. Ten model features are sufficient for the first controlled experiment, but the represented information families are narrow: historical price path, market-relative behavior, volatility control, and PIT liquidity rank. Fundamental valuation, event/news data, and richer microstructure are outside this version and may be proposed later as distinct hypotheses.

Do not expand feature count merely for apparent comprehensiveness. Conversely, a weak baseline does not prove stock-picking information is exhausted.

## Ten model features

All inputs are independently cross-sectional rank-transformed on each formation date among that date's PIT TOP50 members. Average tie ranks map to [0,1]. Larger raw values map to larger percentile scores, except PIT rank where smaller numeric rank is better and maps to larger score. One valid observation maps to 0.5. Missing raw values remain missing.

| Feature | Definition |
|---|---|
| ret block 0–5 | cumulative log return close t−5 to close t |
| ret block 5–20 | cumulative log return close t−20 to close t−5 |
| ret block 20–60 | cumulative log return close t−60 to close t−20 |
| ret block 60–120 | cumulative log return close t−120 to close t−60 |
| ret block 120–240 | cumulative log return close t−240 to close t−120 |
| beta 120 | OLS beta with intercept over 120 complete paired daily log returns vs lagged-PIT LOO benchmark |
| residual 0–20 | own 0–20 log return minus beta(120) × LOO benchmark return over same block |
| residual 20–240 | own 20–240 log return minus beta(120) × LOO benchmark return over same block |
| sigma 60 | sqrt(sum of squared 60 adjacent daily log returns); control only |
| PIT rank | current PIT liquidity rank; control only |

A separate **reference_rs_240_60_rank** is emitted for the frozen 240/60 relative-strength reference (cumulative log return from t−240 to t−60), not included in the ten-feature combined candidate. This is intentionally not R(0,240), which would include the recent 60-session skip interval and would not reproduce the frozen 240/60 benchmark.

## Point-in-time benchmark

For close-to-close return session s, benchmark membership is taken from the PIT panel at the immediately preceding source-calendar session s−1, known before the return interval begins. Benchmark return is the arithmetic mean of valid constituent daily log returns. For a constituent, its own return is excluded (leave-one-out); a non-constituent uses the full contemporaneous lagged cohort mean. This applies to beta and residual features.

## Windows and missingness

- Windows use source-calendar sessions, not rows in a sparse per-security panel.
- Daily log return is valid only when both adjacent source-calendar closes are present and positive.
- No forward fill, gap bridging, partial windows, or arbitrary coverage thresholds.
- Block sums require every adjacent daily return in the block.
- Beta requires 120 complete paired security/LOO-benchmark returns and positive benchmark sample variance.
- Sigma requires 60 complete adjacent returns.
- Residual blocks require complete own and benchmark returns across the block plus valid beta(120).
- 0–5 is close t−5 through close t; 5–20 is close t−20 through close t−5, etc.
- Existing adjusted prices are used consistently with Stage 1 labels; they are not dividend-reinvested total returns.

## Data and outputs

- Existing PIT panel and read-only adjusted SQLite table only; no panel rebuild, ISS calls, SQLite writes, EDA rerun, or generic audit.
- One row per (formation_date, secid) PIT key; no horizon duplication and no target fields in feature construction.
- Parquet: data/interim/stock_picking/features/level1_features.parquet.
- Metadata: data/interim/stock_picking/features/run_metadata.json.
- Generated machine-readable artifacts are local and not committed.

## Tests

Synthetic tests cover one-to-one keys, exactly ten model features plus reference, bounded ranks, future-price perturbation invariance, complete-window missingness, and invariance to securities entering only after a tested formation date. Temporal purge/embargo and data-version stability are for the later model-validation stage.

## Exclusions

- Trading activity/VALUE: excluded from v1 after prior DM-002 weak non-significant standalone evidence; retain as a possible conditional-incrementality hypothesis.
- Cross-sectional context: reserved for Level 2 regime work.
- Movement magnitude × direction: excluded as redundant with return and magnitude/volatility representations.
- PIT membership duration/rank-change history: excluded as likely turnover proxies with left-censoring/redundancy.
- Correlation: not added beside beta in v1 as a scope choice, not because they are identical.
- No technical indicators, neural nets, sizing rules, volatility veto, or exposure control.

## Run

~~~bash
python -m scripts.experiments.stock_picking.cli.features --validate
python -m scripts.experiments.stock_picking.cli.features --build
python -m unittest scripts.experiments.stock_picking.tests.test_features -v
~~~
