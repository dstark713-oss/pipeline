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
- Selector Stage II Oracle: full historical run, matched-sample rebuild, T3/coverage refresh and final paired target comparison have been completed and reviewed. T2 is the primary ranking target; no tested T4 overlay is promoted. The owner-side report-label closeout is non-blocking and must not be used to hold Stage III design.

## 2. Current task and explicit exclusions

**Current task:** prepare Stage III implementation from the four frozen proposals using the clarified owner branch logic and the significance-only T2 comparison protocol. The four-way design review is complete; no candidate has been promoted.

Do not:
- run another data audit or add an instrument × year cross-tab;
- repeat SQLite loading, H3-B calculation, full Oracle, matched date metrics or coverage audits;
- fix elapsed-time metadata;
- implement candidates before the baseline contract and proposals are frozen;
- repeatedly ask the user to restate decisions or reopen test status.

The owner-side Stage II report-label closeout is non-blocking.

## 3. Stage II source files and execution

- Design: `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_design.md`
- Report: `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_report.md`
- Implementation: `scripts/global_macro_research/selector/oracle.py`
- Tests: `scripts/global_macro_research/tests/test_selector_oracle.py`
- Local machine outputs: `data/gm_dataset/selector_oracle/`

Owner-reported full run: COMPLETED, 458,456 panel rows. Matched metrics and descriptive refresh were regenerated from the saved row-level panel. Final target-decision implementation commits include `8cd3ce058ab51e68ed255d93ea7b6fe9bc38636c`, `e9ec9060eb7fa62150289b1a4e3aa27cf3479ee1`, `4bbe6c66c25095fdf8ec006dc3ce84eef32674f9`. The latest two fix candidate-label overwrite and add runtime validation that paired rows retain all expected T4 identifiers and expected row count.

Single final command: `python -m scripts.global_macro_research.selector.oracle --finalize-stage-ii`. It reads `data/gm_dataset/selector_oracle/oracle_target_panel.csv`, writes machine outputs `oracle_target_decision_summary.csv` and `oracle_target_paired_inference.csv` under `data/gm_dataset/selector_oracle/`, and appends the interpretation to the Markdown report under `docs/`. It does not reload SQLite, rerun H3-B, rebuild the full Oracle or require OOS predictions.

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
- Final paired common-sample summary: every tested T4 variant has lower selected-basket mean log return and worse ES5 than the T2 realized top-tercile reference in all U10/U7 × H5/H20 cells. T4c lambda=0.25 is the closest challenger, but still loses in all four cells. No T4 risk overlay is promoted. The T2 reference is hindsight, not an achievable strategy.
- T4a/T4c coverage is limited by H3-B expanding OOS availability. Only per-score matched hindsight comparisons are valid; comparing T4 against full-universe Oracle aggregates is invalid.

### Coverage

Aggregate H3-B/T4 coverage is diluted by years before H3-B OOS forecasts exist. In 2021–2026, T4 eligibility is roughly 66–79% of valid targets depending on universe/horizon/year; 2020 is about 6.6% due to partial warm-up coverage. Overall target coverage is also penalized by pre-inception `NO_PRIOR_ANCHOR` rows and is not a clean measure of data quality during each instrument's active history.

## 5. Target decision protocol

The finalizer compares T4a/T4c against a T2 realized top-tercile hindsight reference on the exact same H3-B-covered instruments and dates, separately for U10/U7 and H5/H20.

- Per-date equal-weight top-tercile basket expectancy, negative-basket frequency and 5% lower-tail expected shortfall are reported.
- Candidate-minus-T2 differences use paired circular moving-block bootstrap; Holm correction spans the full T4 candidate family across all four robustness cells, separately for each endpoint.
- **Decision:** T2 is the primary ranking target. T3 remains a continuous return-magnitude auxiliary label; T1 remains a direction auxiliary label. No tested T4a/T4c variant qualifies as the default risk overlay; T4 remains a separate risk input only. T2's realized top tercile is a hindsight reference, not an achievable model or strategy. The overlay gate's expectancy screen is not a formal non-inferiority/equivalence test.
- The first generated paired table had a candidate-label overwrite: numeric metric values replaced T4 identifiers. Fixed in commits `e9ec9060eb7fa62150289b1a4e3aa27cf3479ee1` and `4bbe6c66c25095fdf8ec006dc3ce84eef32674f9`. The final target decision has since been reviewed and T2 selected; any remaining report-label closeout is owner-side and non-blocking.
- T3 remains the continuous return-magnitude auxiliary target; T1 remains the direction auxiliary label. T4b is redundant with T4a.

This is an ex-post comparison of target transformations and their risk/expectancy geometry, not a forecast test. **No OOS is required inside the hindsight Oracle.** OOS belongs later, after the target definition is frozen, to test whether a model can predict it. Strategy-level net expectancy remains a separate downstream question requiring explicit execution costs.

The substantive target decision is closed: T2 is primary. Do not reopen Stage II or repeat the Oracle; only a non-blocking owner-side report closeout may remain.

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

## 7. Stage III — current approved direction

The owner approved the Stage III deterministic comparison framework on 2026-12-25. Design brief:
`docs/research/global_macro_trading/reports/selector/selector_stage_iii_deterministic_design.md`.

**Frozen common baseline contract:**
`docs/research/global_macro_trading/reports/selector/selector_stage_iii_baseline_contract.md`.

Dual Momentum:
- H5 uses L=20 usable observations; H20 uses L=60.
- Raw signal is cumulative trailing log return.
- RS is the percentile rank of that return across the fixed ten-instrument universe, using average ranks for ties.
- MOM is the strict positive-return gate (M>0).
- The notation RS + MOM means rank conditional on a positive absolute-momentum gate, not numeric addition. Existing H1 RS20 and H4 MOM20 code calculate the same raw trailing return; adding them would double-count one signal.
- Complete ten-name cross-section, canonical 00:05 UTC PIT, maximum 3-calendar-day source age, continuity and missingness behavior are frozen in the contract.
- No positive-momentum candidates means abstain / cash.

Separate Markowitz sizing baseline:
- expected return is annualized trailing cumulative log return from the same L=20/60 lookback;
- covariance uses up to 104 weekly as-of observations, at least 52 listwise-complete vectors and Ledoit–Wolf shrinkage;
- minimize annualized variance subject to expected return at least equal to the equal-weight Dual Momentum basket;
- long-only, fully invested among eligible names, fixed concentration cap, no leverage;
- equal-weight fallback for insufficient covariance history or solver failure; cash if no asset passes MOM.
This is a fixed research benchmark, not live allocation guidance. Sizing remains separate from Selector ranking.

Four independent deterministic proposals are required:
1. ChatGPT reasoning-based.
2. ChatGPT literature-based, grounded in cited research and an explicit evidence synthesis.
3. Qwen.
4. Owner-authored proposal, submitted last to reduce anchoring.

The two ChatGPT proposals and blind Qwen prompt are committed. The Qwen prompt was initially issued before the detailed baseline arithmetic was frozen; the baseline contract is a common addendum and must be provided equally to Qwen and the owner before their proposal versions are frozen. It does not disclose either ChatGPT proposal. Do not cross-review, majority-vote, average or merge any proposals before all four first versions are frozen.

No code or tests have been run for Stage III. The four-way review is complete; the owner branch boundaries and statistical evaluation framework have now been clarified.
## 8. Operating rules

- Refresh context using the mandatory sequence in Research Agent README. Do not merely say “context updated”.
- No repeated data audit without proof the prior audit was absent or a concrete material defect.
- No explicit FAILED/error report means the owner's syntax check passed. Do not repeatedly question this. Do not claim pytest/full suite/CI passed without confirmation.
- Human Markdown in `docs/`; machine-readable artifacts in `data/`. Selector Oracle paths are in section 3.
- Ignore timer metadata; owner said it is irrelevant.
- `KNOWLEDGE.md` is a separate Russian-equity track and remains untouched.
- Keep this checkpoint operational; preserve full experiment history in JOURNAL and source reports.




## 9. Stage III independent proposal checkpoint — 2026-12-25

The first two proposal artifacts are committed on `main`:
- `docs/research/global_macro_trading/reports/selector/selector_stage_iii_chatgpt_reasoning_proposal.md`
- `docs/research/global_macro_trading/reports/selector/selector_stage_iii_chatgpt_literature_proposal.md`

Blind Qwen prompt:
- `docs/research/global_macro_trading/prompts/selector_stage_iii_qwen_independent_prompt.md`

Common baseline addendum:
- `docs/research/global_macro_trading/reports/selector/selector_stage_iii_baseline_contract.md`

The prompt itself remains the record of the initial blind brief. The baseline contract is supplied as a common addendum to Qwen and the owner before their proposals are frozen. It contains no ChatGPT proposal details.

The two ChatGPT proposals remain distinct and independently frozen. Neither changes Stage I source admission or authorizes implementation.


## 10. Stage III — four proposals frozen, reviewed and clarified (2026-12-25)

All four first-version deterministic Selector proposals are recorded:
- [ChatGPT reasoning](../../docs/research/global_macro_trading/reports/selector/selector_stage_iii_chatgpt_reasoning_proposal.md)
- [ChatGPT literature](../../docs/research/global_macro_trading/reports/selector/selector_stage_iii_chatgpt_literature_proposal.md)
- [Qwen](../../docs/research/global_macro_trading/reports/selector/selector_stage_iii_qwen_proposal.md)
- [Owner](../../docs/research/global_macro_trading/reports/selector/selector_stage_iii_owner_proposal.md)

Comparative review: [Stage III four-proposal comparison](../../docs/research/global_macro_trading/reports/selector/selector_stage_iii_comparative_review.md).

Recovered source facts:
- H1 pooled RS20 was calculated independently on the full U10 cross-section; it was not prefiltered by EWMA VaR. It passed the registered H20 confirmatory gate; H5 failed; RS60 was descriptive.
- H3-A is the existing pooled L2 Logistic Regression predicting whether future H-horizon realized variance exceeds past H-horizon realized variance. It emits OOS probabilities; it is not a price-direction classifier.
- C4 EWMA-Gaussian VaR reuses H3-B EWMA(0.94) and remains an architectural risk candidate, not proven Selector Alpha.
- The owner's VaR → H3-A → RS sequence is a new composition hypothesis, not a previously tested experiment.

Clarified owner group rules:
- Sort VaR by positive forecast loss magnitude, ascending from lowest risk to highest.
- U10: TOP5 / BOTTOM5.
- U7: TOP3 / BOTTOM4. The split is exhaustive; the fourth-through-seventh names are BOTTOM4, with no unassigned middle instrument.
- RS checks use the same U10 5+5 / U7 3+4 partition. TOP selects; BOTTOM rejects.
- H5 and H20 use their matching saved VaR and H3-A outputs.

Statistical evaluation is defined in the comparative review and deterministic design:
- T2 is the only target family; H20 primary, H5 secondary.
- Ranking track: paired per-date Spearman Rank IC versus Dual Momentum.
- Selection track: selected-set mean T2 ordinal class and top-tercile precision, with matched-coverage comparisons and native coverage/abstention reported.
- Paired date-level moving-block bootstrap preserves overlapping horizons; Holm correction controls the predeclared confirmatory family; two-sided family-wise alpha 0.05.
- No Sharpe, CAGR, MDD or portfolio-performance metrics are used to promote Selector candidates. Markowitz sizing remains separate.

No proposal is promoted. No Stage III code, tests or empirical comparison have been run. Do not repeat Stage I/II or generic data audits; proceed to implementation only under the frozen comparison protocol and owner branch rules.
