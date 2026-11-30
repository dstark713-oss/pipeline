# DM-001 — Relative-Return Persistence Across Instruments

**Category:** Direct Monetization  
**Status:** paused  
**Priority:** 1  
**Evidence state:** preliminary in-sample statistical support; limited applicability review completed at report level; not validated or rejected

## Hypothesis
Relative performance of an instrument versus the contemporaneous eligible universe over a past formation window contains information about its future relative return over a subsequent horizon.

## Economic mechanism
Information about businesses, sectors, and market conditions may be incorporated into prices at different speeds. Investor attention, heterogeneous expectations, and gradual portfolio adjustment can produce delayed relative repricing. This is a candidate explanation, not an established fact. Risk exposures, universe selection, liquidity, and survivorship/attrition are competing explanations.

## Expected behavior and direction
The initial hypothesis is positive persistence: instruments with higher past relative returns are expected to have higher subsequent relative returns. The effect may decay with horizon and vary by regime. Reversal is a competing alternative and must be reported, not hidden.

## Economic-value mechanism
Rank eligible instruments using information available at formation time and allocate capital toward instruments with higher estimated future relative returns. Monetization requires positive net performance after costs and constraints. No economic value has yet been demonstrated.

## Instruments and horizons
Initial scope: MOEX TOP50 PIT constituents. Approved formation windows: 20/60/120/240 sessions. Future horizons: 5/20/60 sessions.

## First statistical test — completed by user

Design: `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`  
Implementation: `scripts/experiments/dm001/01_relative_return_persistence.py`  
Results: `docs/research/hypothesis_research/results/dm001/`  
Interpretation and falsification review: `DM001_FALSIFICATION_REVIEW_01.md`

The user ran the script locally and pushed the compact result summaries in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`. Repository inspection is not an independent rerun.

The predeclared joint full-sample criterion (positive Rank IC and positive Q5–Q1 spread, each BH q < 0.05 across the combined 24-test family) passes for 7/12 combinations:
- 20/20;
- 120/5, 120/20, 120/60;
- 240/5, 240/20, 240/60.

The 240-session formation window is the strongest region: all three horizons have positive estimates in each of the three diagnostic periods (2005–2012, 2013–2019, 2020–2026). The spread magnitude declines across periods. The 120-session family weakens in 2020–2026; the 60-session family does not pass the full-sample joint gate. The 20-session family is mixed.

Available controls (60-session beta proxy, realized volatility, log trailing VALUE) leave positive signal coefficients in all twelve combinations, but historical PIT sector and capitalization controls are absent. Mean future-outcome coverage is approximately 92.8%–99.5%. The later report-level F1 review found modest Q1/Q5 coverage differences; it does not rule out informative missingness or terminal-return bias.

These results support a limited in-sample statistical association, not out-of-sample predictive generalization, causal explanation, alpha, or economic profitability. The user subsequently instructed that no further DM-001 checks be performed for now. The hypothesis is paused, not accepted or rejected.

## Confounders and unresolved limitations
- Market beta and common factors: only a beta proxy is currently controlled.
- Sector composition: historical PIT sectors are unavailable in the current data contract.
- Size/liquidity: trailing VALUE is included, but historical market capitalization and richer liquidity controls are not.
- Missing future prices: aggregate coverage is high but may be informative; delisting and terminal-return handling is unresolved.
- PIT TOP50 selection: membership is linked to trailing VALUE; conclusions do not automatically generalize beyond this selected universe.
- Regime dependence: long-window effects remain positive in broad periods, but magnitude declines and period tests are diagnostic, not independent OOS validation.
- Overlapping outcomes and serial dependence are handled with HAC/block bootstrap. The report-level F5 summary shows 16/24 significant tests by count across three HAC bandwidths, but detailed test identities and bootstrap intervals were not available in GitHub.

## Confirmation boundary
Statistical support within the defined PIT TOP50 sample requires the predeclared joint Rank IC / Q5–Q1 criterion. It does not confer predictive or economic validation.

Completed limited applicability review (human-readable report only):
- F1: Q1/Q5 coverage differences are modest; for 240/60, Q5 coverage is 93.464% versus 94.081% for Q1. This does not rule out informative missingness or terminal-return bias.
- F2: only 240/60 is summarized. Association is positive and BH-significant in VALUE ranks 1–10 and 11–25; positive but non-significant in ranks 26–50.
- F5: 16/24 tests have q<0.05 at each of 1x/1.5x/2x HAC bandwidths. Equal counts do not prove stable test identities; bootstrap interval details are unavailable in the human report.
- Machine outputs under local `data/interim/dm001/falsifications/` were not found in the GitHub tree. No local execution was performed by the Research Agent.
- User decision: stop further DM-001 checks for now.

Conditional/deferred:
- F3: sector/size/common-factor extensions only if a reliable historical PIT source becomes available or F1/F2/F5 leaves a material unresolved question. Manual classification of historical tickers is explicitly excluded.
- F4: rolling temporal analysis only if the current pass raises a specific temporal question. The three broad-period comparisons are already recorded.

Further promotion still requires independent walk-forward predictive validation and, later, a separate economic implementation study with realistic costs, liquidity, turnover, capacity, and benchmarks.

## Rejection / narrowing criteria
- The apparent spread is materially explained by differential future-outcome missingness, PIT selection, or common-factor/sector/size exposure.
- The effect is concentrated in a narrow historical interval and fails the predeclared stability checks.
- It disappears under reasonable predeclared inference or signal-definition sensitivities.
- A later walk-forward study fails to generalize.
- A later implementation study shows no net economic value after costs and constraints.

A failed applicability check may narrow the hypothesis to a particular window, horizon, or universe rather than automatically rejecting every form of relative-return persistence.

## EDA basis and origin
EDA2 provides descriptive context on return heterogeneity, dependence, rolling scale, and PIT membership. It did not test cross-sectional future relative-return persistence. DM-001 is a mechanism-driven hypothesis and a new predictive claim.
