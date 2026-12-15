# Stage 2 / Batch 4 — P4 design proposal: IMOEX residual component → RGBI

**Date:** 2026-12-15  
**Status:** PROPOSED — pending owner review. Not approved, not frozen, not implemented.

## 1. Research question

Does the part of the IMOEX return that is not explained by a small, pre-defined set of external market drivers contain incremental out-of-sample information about future RGBI returns, beyond RGBI own-history and those same external controls?

This is a predictive-information test. It is not causal identification, a direct measure of monetary policy, or a bond/equity trading strategy.

## 2. Economic mechanism and interpretation

A broad Russian equity move may combine:
- external global risk appetite;
- global commodity conditions;
- the RUB exchange-rate channel;
- a residual component associated with domestic risk repricing, liquidity, local expectations or other omitted influences.

If the residual component systematically precedes RGBI repricing, it may provide a compact state feature for the Selector. The sign is not fixed ex ante: equity and government-bond returns can co-move or move in opposite directions depending on the underlying shock. The residual must not be labelled "domestic monetary-policy shock" or "pure domestic factor".

## 3. Proposed fixed universe and controls

- Source series: IMOEX.
- Target series: RGBI.
- External controls proposed: S&P 500 return (global risk), Brent return (commodity channel), CNY/RUB return (FX channel).
- No extra factors, alternate proxies, pair expansion or factor search in this batch.

This control set is a proposal, not a claim that the three factors fully explain IMOEX. The Stage 0 date-based availability convention and explicit observation ages apply. The data gate must confirm usable common intervals before the design is frozen.

## 4. Residual construction

For each eligible source interval t:
1. Fit a single expanding OLS model for IMOEX log return using only earlier eligible common-interval observations:
   `IMOEX_ret ~ S&P500_ret + Brent_ret + CNYRUB_ret`.
2. Require a pre-registered minimum training history (proposal: 756 eligible intervals).
3. Generate the one-step-ahead residual for interval t using coefficients fitted strictly before t.
4. Make that residual available only after the full source interval is closed and available under the accepted date-based convention.
5. Preserve interval start/end, source ages, model fit sample and residual timestamp.

No full-sample residualization, centered rolling window, same-row fitted residual or in-sample fitted value is allowed. No standardization using future observations.

## 5. Target and incremental test

- Primary target: RGBI forward cumulative log return H5.
- Secondary target: RGBI forward cumulative log return H20; cannot rescue H5.
- Baseline OLS: RGBI trailing returns H1/H5/H20 plus the contemporaneous S&P 500, Brent and CNY/RUB returns used as external controls.
- Extended OLS: identical baseline plus the lagged, PIT IMOEX residual.
- The only incremental feature is the residual. No sign split, threshold, interaction, alternative lag or model family search.

This setup asks whether the unexplained IMOEX component adds information after controlling for RGBI history and the same external market drivers. A raw IMOEX return or a rolling correlation is not substituted for the residual.

## 6. Alignment and PIT

- Decision timestamp: 00:05 UTC, using only fully closed observations strictly before the decision.
- Residual and external controls must refer to the same source interval. Do not align unlike intervals by date label alone.
- No forward-fill, synthetic zero, row-shift or future close.
- RGBI forward targets must use the canonical decision-panel target anchors and continuity rules.
- Maximum feature age proposal: 3 calendar days, subject to the focused data gate and explicit owner approval.
- If a common interval cannot be constructed without violating availability or freshness, the affected date is excluded and fully diagnosed; do not relax alignment after seeing results.

## 7. Walk-forward and inference proposal

- Monthly expanding walk-forward.
- Minimum 756 eligible training observations for both residual model and target model, with the exact nested fit procedure specified before implementation.
- Full target-end purge; baseline and extended models evaluated on identical OOS dates.
- Primary metric: relative OOS MSE reduction.
- Practical threshold proposal: at least 1% relative OOS MSE reduction.
- Paired circular moving-block bootstrap: 9,999 repetitions, block length 40 calendar days, seed 29.
- One confirmatory H5 relation; Holm family size 1 (equivalent to no multiplicity adjustment within this single registered test).
- H20 secondary only.
- Annual and five-year stability diagnostics; no post-hoc annual significance fishing.

## 8. Verdict rule proposal

**SURVIVED** only if:
1. H5 relative OOS MSE reduction is at least 1%;
2. paired inference rejects no improvement at one-sided 5%;
3. annual/five-year diagnostics do not show the result is isolated to one short period;
4. PIT alignment, nested residual estimation, target integrity and lineage all pass.

Otherwise **KILLED** under this fixed specification. If the data gate or runtime is invalid, no verdict is assigned until the defect is corrected without changing the hypothesis.

## 9. Data Gate required before freeze

Reuse Stage 0; do not repeat broad dataset audits. Check only:
- processed/panel lineage and source inventory fingerprint;
- instrument availability and usable common-interval count for IMOEX, S&P 500, Brent, CNY/RUB and RGBI;
- exact source interval start/end agreement;
- freshness and missingness under the proposed three-day cap;
- continuity breaks and forward-target coverage for RGBI H5/H20;
- whether 756-observation nested expanding fits leave adequate matched OOS coverage.

The Data Gate is descriptive/read-only. It must not select alternate proxies, features, thresholds or horizons.

## 10. Explicit exclusions

- No claim of causal transmission or monetary-policy identification.
- No residualization on the full sample or in-sample fitted residual.
- No rolling correlation, beta/Granger scan, lag search or all-pairs search.
- No change to killed P1/P2/P3 specifications.
- No portfolio metrics, strategy P&L, sizing or Selector integration.
- No implementation before explicit approval of the frozen design.

## 11. Approval questions

Owner approval is required for:
1. The proposed external control set: S&P 500, Brent and CNY/RUB.
2. The one-step-ahead expanding residual construction and 756-observation minimum.
3. H5 primary / H20 secondary, 1% MDE and one-test inference family.
4. Three-calendar-day maximum feature age and common-interval alignment rule.

A "yes" to the research question alone does not authorize implementation; the frozen design and focused Data Gate must be approved first.
