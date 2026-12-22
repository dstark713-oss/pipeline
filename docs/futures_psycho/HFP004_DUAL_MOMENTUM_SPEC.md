# H-FP-004 — Dual Momentum specification

**Status:** OWNER_APPROVED / IMPLEMENTED on `main`  
**Date:** 2026-12-22  
**Scope:** spot/underlying proxy research only. It is not a FORTS futures backtest and cannot independently authorize an executable futures position.

## Hypothesis

Combining relative momentum ranking with an absolute momentum eligibility gate improves the net LONG-only result over pure relative-strength TOP3, the equal-weight eligible universe and cash.

## Frozen rule

- Universe: the existing H-FP-001 proxy panel, restricted to the frozen 57-stock FORTS-underlying intersection plus the ten registered macro proxy series.
- Relative momentum: 20 observations, log return.
- Absolute momentum: the same 20-observation log return; eligible only when strictly greater than 0.
- Selection: rank eligible instruments by relative momentum and hold up to TOP3 LONG.
- If fewer than three instruments pass, hold only those passers; unused portfolio weight remains cash. If none pass, remain in cash.
- No SHORT positions; no parameter or threshold search.
- Horizons: 1 and 5 observations per instrument. They are two pre-registered horizons, not a grid. The mandate remains 1–5 days; no >5-day hold is introduced.
- Cost scenarios: 10, 20, 30, 40 and 50 bps all-in round trip. No scenario above 50 bps.
- Confirmatory cost: 10 bps round trip. The remaining costs are pre-registered robustness stresses, not separate hypothesis searches.

## Comparators and inference

At each common OOS cohort date, compare:
1. Dual Momentum TOP3.
2. Pure RS TOP3 without the absolute gate.
3. Equal-weight full eligible universe.
4. Cash / zero return.

The primary statistical test is cross-sectional Spearman Rank IC between momentum rank and forward return, calculated only among absolute-momentum passers. Its two-horizon family (H1/H5) is corrected with Holm FWER 5%. The economic paired comparisons are Dual Momentum minus pure RS, Dual Momentum minus equal-weight universe, and Dual Momentum minus cash; this separate six-test family (three comparisons × two horizons) is also corrected with Holm FWER 5%. Dependence-aware moving-block bootstrap uses 4,000 replications and block length 5. IC bootstrap preserves missing-date gaps; all portfolio strategies use identical greedily purged, non-overlapping OOS cohorts. The OOS sample is the latest 30% of panel dates, with pre-OOS observations used only to warm up the 20-observation features.

A horizon SURVIVES only if, at 10 bps round trip:
- mean Rank IC among absolute-momentum passers is positive, its one-sided 95% lower confidence bound is above zero, and its Holm-adjusted p-value is below 0.05 in the two-horizon IC family;
- all three paired excess-return lower one-sided 95% confidence bounds are above zero;
- all three Holm-adjusted p-values are below 0.05;
- Dual Momentum net mean return, Sharpe and Calmar are positive.

A horizon is KILLED when a required paired effect, Rank IC mean or net mean is non-positive with sufficient sample to evaluate it. Otherwise it is INSUFFICIENT. H1 and H5 are assessed separately under their pre-registered corrected families; no post-hoc best-horizon selection.

Portfolio diagnostics include net Sharpe, Calmar, CAGR, MDD, volatility, 5% VaR/CVaR, worst cohort return, average positions and estimated round-trip turnover. Turnover is a portfolio-level notional proxy (twice average invested fraction), not a reconstruction of actual contract-level fills.

## Implementation and performance

One owner-run invocation performs historical TEST and current SIGNAL from the same frozen rule and panel snapshot. Grouped shifts, pivoted matrices, NumPy ranking, portfolio construction and bootstrap resampling are vectorized. The script does not loop over instruments or dates for feature calculation/ranking. It fetches current MOEX ISS stock contract identifiers for context only; it does not fetch live futures prices, bid/ask, margin or execution data.

## Data boundary

The panel uses spot/underlying proxies. Macro proxy-to-FORTS mappings are not verified here. Current stock contract identifiers are not proof of liquidity or executable pricing. A surviving proxy result is evidence to justify a next-stage actual-futures validation, not permission to trade the proxy as a FORTS contract.

## Run

From repository root after pulling `main`:

\`\`\`powershell
python scripts/futures_psycho/experiments/03_run_hfp004_dual_momentum.py
\`\`\`

The script writes the human-readable report to `docs/futures_psycho/HFP004_DUAL_MOMENTUM_REPORT.md`, and machine-readable outputs to `data/futures_psycho/`. The owner runs locally; the assistant must not execute it.
