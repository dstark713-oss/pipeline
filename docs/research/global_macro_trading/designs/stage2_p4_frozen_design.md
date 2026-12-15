# Stage 2 / Batch 4 — P4 frozen design: IMOEX residual component → RGBI

**Date frozen:** 2026-12-15  
**Status:** APPROVED / FROZEN by owner after removal of the unauthorized S&P 500 factor.  
**Hypothesis owner:** user.  
**Implementation status:** not implemented. Focused Data Gate is required before implementation.

## 1. Owner's original economic hypothesis

The owner-defined decomposition is:

`IMOEX = Oil + Currency + Domestic component`

The domestic component is the part of IMOEX not explained by Brent and CNY/RUB. The owner’s shorthand is:

`Domestic monetary/financial component ≈ RGBI ≈ IMOEX − Oil − Currency`

The empirical test operationalizes the subtraction as an expanding, point-in-time linear residual, not literal unit-coefficient arithmetic. The residual is **not automatically pure monetary policy**: it may also contain domestic risk repricing, liquidity, local expectations and omitted domestic influences. RGBI is a market-based proxy for domestic bond/rate/financial conditions, not monetary policy itself.

The hypothesis is that the IMOEX component left after accounting for oil and currency contains information associated with subsequent RGBI dynamics.

## 2. Research question and expected tool contribution

Does the PIT IMOEX residual after accounting only for Brent and CNY/RUB add out-of-sample information about future RGBI returns beyond RGBI own-history and those same two external channels?

Expected output: a state/information feature describing the domestic component of Russian equity repricing that is not explained by oil and FX. No causal claim and no direct trading rule.

## 3. Fixed variables

- Source: IMOEX log return.
- External explanatory factors: Brent log return and CNY/RUB log return.
- Domestic residual: IMOEX component not explained by those two factors.
- Target/proxy: RGBI forward cumulative log return.
- **S&P 500 is excluded.** It is not part of the owner-defined mechanism or this frozen test. It must not be added as a control, feature, robustness variable or substitute without a separately approved hypothesis and explicit owner notification.

## 4. Residual construction

For each eligible source interval t:
1. Fit expanding OLS using only eligible observations strictly earlier than t:
   `IMOEX_ret ~ Brent_ret + CNYRUB_ret`.
2. Require at least 756 eligible training observations.
3. Calculate the one-step-ahead residual for t using coefficients fitted strictly before t.
4. Make the residual available only after the full source interval has closed under the accepted date-based availability convention.
5. Preserve interval start/end, source ages, fit sample and residual availability timestamp.

No full-sample residualization, centered rolling window, same-row fitted residual, in-sample fitted value or future-based standardization is allowed.

## 5. Target and incremental test

- Primary target: RGBI forward cumulative log return H5.
- Secondary target: RGBI forward cumulative log return H20; it cannot rescue H5.
- Baseline OLS: RGBI trailing returns H1/H5/H20 plus contemporaneous Brent and CNY/RUB returns.
- Extended OLS: identical baseline plus the lagged, PIT IMOEX residual.
- The only incremental feature is the residual. No sign split, threshold, interaction, alternative lag or model-family search.

This tests whether the IMOEX domestic residual adds information beyond RGBI own-history and the same oil/FX channels. It does not test whether S&P 500 explains Russian assets.

## 6. Alignment and PIT

- Decision timestamp: 00:05 UTC, using only fully closed observations strictly before the decision.
- IMOEX, Brent and CNY/RUB returns used in residual construction must refer to the same eligible source interval; do not align unlike intervals by date label alone.
- No forward-fill, synthetic zero, row-shift or future close.
- RGBI forward targets use canonical decision-panel anchors and continuity rules.
- Maximum feature age: 3 calendar days.
- If a common interval cannot be constructed without violating availability or freshness, exclude and diagnose the affected date; do not relax alignment after seeing results.

## 7. Walk-forward and inference

- Monthly expanding walk-forward.
- Minimum 756 eligible training observations for both nested residual and target models.
- Full target-end purge; baseline and extended models use identical OOS dates.
- Primary metric: relative OOS MSE reduction.
- Practical threshold: at least 1% relative OOS MSE reduction.
- Paired circular moving-block bootstrap: 9,999 repetitions, block length 40 calendar days, seed 29.
- One confirmatory H5 relation; Holm family size 1.
- H20 secondary only.
- Annual and five-year stability diagnostics; no post-hoc annual significance fishing.

## 8. Verdict rule

**SURVIVED** only if:
1. H5 relative OOS MSE reduction is at least 1%;
2. paired inference rejects no improvement at one-sided 5%;
3. annual/five-year diagnostics do not show the result is isolated to one short period;
4. PIT alignment, nested residual estimation, target integrity and lineage all pass.

Otherwise **KILLED** under this fixed specification. If the Data Gate or runtime is invalid, no empirical verdict is assigned until the defect is corrected without changing the hypothesis.

## 9. Focused Data Gate

Reuse Stage 0; do not repeat broad dataset audits. Check only:
- processed/panel lineage and source inventory fingerprint;
- coverage and common-interval counts for IMOEX, Brent, CNY/RUB and RGBI;
- exact source interval start/end agreement;
- freshness and missingness under the three-day cap;
- continuity breaks and forward-target coverage for RGBI H5/H20;
- whether nested 756-observation expanding fits leave adequate matched OOS coverage.

The Data Gate is descriptive/read-only. It must not select alternate proxies, factors, thresholds or horizons. Implementation and experiment are allowed only after the focused gate passes.

## 10. Explicit exclusions

- S&P 500 and every other unapproved external factor.
- Claim of causal transmission or exact monetary-policy identification.
- Full-sample or in-sample residualization.
- Rolling correlation, beta/Granger scan, lag search or all-pairs search.
- Changes to killed P1/P2/P3 specifications.
- Portfolio metrics, strategy P&L, sizing or Selector integration.

Any proposed change to this frozen mechanism must be raised to the owner before implementation, with its economic rationale, expected impact on the hypothesis and explicit approval recorded first.
