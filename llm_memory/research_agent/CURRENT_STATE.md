# Current Research State

**Checkpoint:** 2026-12-25  
**Repository:** `dstark713-oss/pipeline`, `main`  
**Program:** Global Macro Research / Selector  
**Normative plan:** [Selector Concept E](../../docs/research/global_macro_trading/reports/selector/selector_concept_e_integrated.md)  
**History:** [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md)

## 1. Exact position

- Stage 0 data foundation and broad Stage 4 EDA: complete. Do not restart generic data audit, panel construction or EDA.
- Stage 1 source research: complete. Selector Stage I source audit accepted on 2026-12-25.
- Stage 2 hypothesis sequence H6 → C9: complete. C9.4 confirmatory OOS 8/8 KILLED.
- Selector Concept E: approved synthesis of A (typed experts), B (scientific synthesis), C (Qwen), D (owner). No concept gets priority by authorship.
- Selector Stage II Oracle: implementation, full historical run, matched-sample rebuild and descriptive T3/coverage refresh completed. Current report is in docs. Stage II interpretation / target choice remains open.
- Stage III Deterministic Selector has not started. Do not design or implement it until Stage II target interpretation is resolved and the next gate is agreed.

## 2. Current task and explicit exclusions

**Current task:** understand which target formulation is best for return expectancy, risk profile and statistical significance, and what evidence is still required.

Do not:
- run another data audit;
- add an instrument × year cross-tab. This would turn the current work back into a coverage/data-audit task and does not answer target selection;
- fix elapsed-time metadata. Owner explicitly said the timer is irrelevant;
- repeat SQLite loading, H3-B calculation, full Oracle, bootstrap or date metrics without a concrete defect and explicit need;
- repeatedly ask the user to restate decisions or reopen test status.

The current report has marginal coverage by instrument and by year, not a joint instrument × year table. This is a known boundary, not an open task.

## 3. Stage II source files and execution

- Design: `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_design.md`
- Report: `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_report.md`
- Implementation: `scripts/global_macro_research/selector/oracle.py`
- Tests: `scripts/global_macro_research/tests/test_selector_oracle.py`
- Local machine outputs: `data/gm_dataset/selector_oracle/`

Owner-reported full run: COMPLETED, 458,456 panel rows, approximately 1,486.57 seconds. Matched metrics and descriptive refresh were later regenerated from the saved row-level panel. Latest report commit: `87abf063c47f728c8a939d85d49777671aee21f3`.

`--refresh-descriptive` reads the saved panel and refreshes T3/coverage without reloading SQLite, rerunning H3-B, rebuilding matched date metrics or rerunning bootstrap. `--rebuild-matched` separately rebuilds matched date metrics/bootstrap from the saved panel.

## 4. What the current results say

### T1–T3

- T1 positive fraction by date: U10 H5 54.7%, H20 58.2%; exact-zero counts are separate. This is prevalence, not directional predictability.
- T2 realized top-minus-bottom tercile spread: U10 H5 0.0602, H20 0.1218 (decimal return units). This is hindsight cross-sectional dispersion, not a forecastable spread.
- T3 pooled realized mean log return: U10 H5 0.00170, H20 0.00708; observation-level positive share 54.24% / 57.35%. Descriptive target distribution, not regression forecast quality.
- T3 is `log(1 + simple_return)`; 0.01 is approximately 1%. No accepted target rows with simple return <= -1 appeared in the refreshed table.

### T4

- T4a = realized log return / ex-ante H3-B EWMA horizon volatility.
- T4c(lambda) = realized log return minus lambda × ex-ante EWMA volatility penalty; grid [0.25, 0.5, 1, 2].
- T4b Gaussian ES uses the same EWMA sigma as T4a and is a constant multiple; it is not an independent ranking candidate.
- On the matched H3-B-available cross-section, T4c lambda=0.25 has the smallest reported selection regret among tested T4 variants: U10 0.00049 (H5) / 0.00095 (H20); U7 0.00055 / 0.00110. This is hindsight evidence on a smaller sample (2,188 H5 / 2,173 H20 valid dates), not proven predictive or statistically significant superiority.
- T4a/T4c coverage is limited by H3-B expanding OOS availability. Only per-score matched hindsight comparisons are valid; comparing T4 against full-universe Oracle aggregates is invalid.

### Coverage

Aggregate H3-B/T4 coverage is diluted by years before H3-B OOS forecasts exist. In 2021–2026, T4 eligibility is roughly 66–79% of valid targets depending on universe/horizon/year; 2020 is about 6.6% due to partial warm-up coverage. Overall target coverage is also penalized by pre-inception `NO_PRIOR_ANCHOR` rows and is not a clean measure of data quality during each instrument's active history.

## 5. Target decision: unresolved

The hindsight Oracle does **not** answer which target is best by:
- expected return / expectancy;
- downside or tail-risk profile;
- forecast loss and calibration;
- OOS statistical superiority.

No T1–T4 candidate currently wins those criteria. Current interpretation:
- T2 is most directly aligned with cross-sectional selection.
- T3 preserves return magnitude and supports conditional-mean estimation.
- T1 is a coarse directional target.
- T4 changes the objective by incorporating ex-ante risk.
- T4c lambda=0.25 is the most efficient tested T4 hindsight selector on its matched sample, but predictive/economic superiority is unproven.

A proper decision requires chronological OOS predictions for all target families on matched dates/instruments:
- T1: log loss, Brier, calibration and directional diagnostics.
- T2: Spearman/Kendall, NDCG or pairwise ranking loss, top-k regret and long-short spread.
- T3: MAE/RMSE or robust regression loss, residual calibration and separate ranking utility.
- T4: risk-adjusted ranking, downside deviation, expected shortfall/tail loss, drawdown and negative-selection frequency.
- Common equal-weight/simple baselines; paired date-level inference with overlap-aware block bootstrap or HAC; chronological folds with purge/embargo; multiplicity correction across the full tried target/model/parameter family.
- Economic expectancy after a separately specified execution-cost model. Current Oracle returns are gross.

Do not force one target to serve every purpose. A plausible division is T2 for selection/ranking, T3 for return magnitude, and T4 for risk-aware utility/risk constraints. This is a hypothesis, not a decision.

## 6. Retained evidence map

- H1 pooled inter-class RS20/H20: relative-ranking candidate, not absolute direction; Logistic/Ridge challengers showed no incremental ranking value and were KILLED.
- H1 intra-class rates_fx RS20/H20: retained only for RGBI vs CNY/RUB.
- H3-A: volatility-state classification; State candidate.
- H3-B: EWMA(0.94) volatility estimator; Risk candidate. EWMA vs HAR comparison inconclusive at H5/H20.
- P5: NASDAQ100–S&P500 rolling-correlation persistence; Dependence candidate.
- C4: formal C4.4 tally 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT; EWMA-Gaussian separately retained as architectural reference; derived from H3-B.
- H6 EDA-States: four LOCAL_SURVIVORS only (NASDAQ100 H20 K2; NASDAQ100 H5 K3; GOLD H20 K2; SP500 H20 K2). Not admitted to Selector.
- C9.1–C9.4: confirmatory OOS 8/8 KILLED; no post-hoc rescue.
- Stage 2 Batches 1–4 and H2 ML: KILLED for tested specifications. C5 deferred; C7 deprioritized, neither scientifically KILLED.

## 7. Operating rules

- Refresh context using the mandatory sequence in Research Agent README. Do not merely say “context updated”.
- No repeated data audit without proof the prior audit was absent or a concrete material defect.
- No explicit FAILED/error report means the owner's syntax check passed. Do not repeatedly question this. Do not claim pytest/full suite/CI passed without confirmation.
- Human Markdown in `docs/`; machine-readable artifacts in `data/`. Selector Oracle paths are in section 3.
- Ignore timer metadata; owner said it is irrelevant.
- `KNOWLEDGE.md` is a separate Russian-equity track and remains untouched.
- Keep this checkpoint operational; preserve full experiment history in JOURNAL and source reports.
