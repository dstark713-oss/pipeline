# Layer 2 RV60 sizing — interpretation review

**Reviewed:** 2026-12-04  
**Source:** user-run full-history outputs pushed to `main`  
**Scope:** frozen RS 240/60 TOP10; equal-weight A vs RV60-sized B vs 250 within-date randomized assignments C. This is exploratory post-result judgment, not confirmatory testing against a predeclared numeric trade-off.

## Decision in brief

**Layer 2 survives as a targeted realized-volatility control, but not as a demonstrated risk-adjusted return enhancer.** The actual RV-to-weight assignment materially lowers realized portfolio volatility versus A and was lower-volatility than all 250 randomized assignments C. However, B did not improve CAGR, Sharpe or drawdown relative to the randomized assignment distribution. It should be described as a volatility-suppression overlay with a large cash allocation, not as a generally superior portfolio-sizing rule.

Proceed to **Layer 3 design only**: formulate a falsification design for predicting the direction of each selected instrument's own RV change and shifting the current quintile sizing one step up/down. No Layer 3 code until design approval. The Layer 3 test must compare against static B and random/no-skill direction controls, and evaluate whether it improves capital efficiency rather than merely further lowering exposure/volatility.

## Full-history portfolio comparison

| Metric | A: Equal-weight RS TOP10 | B: RV60 sizing | B minus A |
|---|---:|---:|---:|
| CAGR | 3.76% | 1.39% | -2.37 pp |
| Annualized volatility | 27.43% | 10.70% | -16.73 pp (-60.9%) |
| Maximum drawdown | -74.56% | -46.57% | +27.99 pp less deep |
| Sharpe, zero rf | 0.275 | 0.183 | -0.092 |
| Calmar | 0.0505 | 0.0299 | -0.0206 |
| Ending wealth, initial 1 | 2.160 | 1.334 | -38.2% vs A ending wealth |
| Mean invested weight | 100.0% | 40.88% | -59.12 pp |
| Mean cash weight | 0.00% | 59.12% | +59.12 pp |

Both paths report 5,255/5,255 valid days and complete marking. There were 70 recorded rebalances and 18 missed-signal rebalance dates in each deterministic variant. This is full marked-path coverage, not proof that every scheduled rebalance executed.

The absolute risk reduction is substantial: B lowers annualized volatility by about 16.7 percentage points and makes the full-history maximum drawdown about 28.0 points less deep. But it holds only about 41% of capital invested on average. CAGR falls by 2.37 pp, while both Sharpe and Calmar deteriorate. The result is a different exposure profile, not an improvement in return per unit of risk.

## Paired A/B inference

- Mean daily return difference A−B: 0.00022146 (about 2.21 bp/day).
- HAC, lag 59: SE 0.00017329, p=0.2013. No statistically persuasive mean-return difference.
- Circular block bootstrap, block 60: 95% CI for mean A−B = [-0.0001360, 0.0005429].
- Block 120: 95% CI = [-0.0000972, 0.0005177].
- Annualized volatility difference B−A bootstrap 95% CI:
  - block 60: [-20.06, -13.45] percentage points;
  - block 120: [-20.66, -13.15] percentage points.

The volatility reduction is large and stable under the reported block sensitivities. The return difference is not statistically resolved; it should not be represented as a proven return penalty estimate, even though B's realized CAGR is lower.

## Random-assignment control C

C permutes B's exact date-specific weight multiset across the same RS TOP10 names, retaining each rebalance's total invested capital/cash share and weight multiset. There are 250 fixed-seed full-path permutations.

| Metric | B | Mean/percentile of C |
|---|---:|---:|
| CAGR | 1.392% | C mean 1.374%; B percentile 50.0% |
| Annualized volatility | 10.704% | C mean 11.573%; B percentile 0.0% |
| Max drawdown | -46.570% | C mean -44.837%; B raw-value percentile 34.8% |
| Sharpe | 0.1830 | C mean 0.1757; B percentile 52.8% |

B's daily return difference versus the mean C path is -0.00000310/day; HAC p=0.934. Thus B's CAGR and Sharpe are essentially typical of randomized assignments, and its maximum drawdown is not better than the random-assignment distribution.

The standout is volatility: B's realized annualized volatility is below all 250 randomized assignments (reported percentile 0.0%). This supports that assigning lower weights specifically to higher-RV names suppresses realized variance beyond the cash/weight-multiset effect alone. It does **not** show improved Sharpe or drawdown. Percentiles from 250 randomizations are finite-simulation diagnostics, not a predeclared confirmatory p-value.

## Chronological stability

| Period | A CAGR / vol / MDD | B CAGR / vol / MDD |
|---|---|---|
| 2005–2012 | -2.85% / 32.36% / -74.56% | +0.93% / 14.19% / -46.57% |
| 2013–2019 | +17.99% / 18.13% / -25.75% | +6.37% / 7.93% / -7.64% |
| 2020–2026 | -2.63% / 29.74% / -61.20% | -2.96% / 8.93% / -30.83% |

B lowers volatility and drawdown magnitude in all three descriptive periods. It preserves positive CAGR in 2005–2012 and 2013–2019 but slightly trails A in the negative 2020–2026 period. The most striking result is still exposure reduction, not a stable risk-adjusted uplift. Period splits are descriptive, not independent out-of-sample validation.

## Research interpretation and handoff

- **Supported:** current cross-sectional RV60 quintile assignment is useful for suppressing realized portfolio volatility within the frozen RS TOP10, beyond random assignment of the same weight multiset.
- **Not supported:** it improves CAGR, Sharpe or maximum drawdown versus random assignment; or it is a superior general-purpose allocation rule.
- **Not established:** net profitability, total-return performance, live feasibility, or optimal sizing. Corporate-action price-scale adjustments are used but cash dividends are not reinvested; cash earns zero; fees, slippage, financing and capacity are excluded. Terminal zero recovery after 60 source sessions without a later valid quote remains an inferred proxy.
- **Decision:** retain B as the static risk-control baseline for the next experiment, but do not call it a validated portfolio strategy. Advance to Layer 3 design (not implementation): predict the direction of the instrument's own future RV change and test one-quintile adjustments against static B and random/no-skill controls. Require incremental risk/return efficiency, not just lower volatility or higher cash. Layer 4 remains deferred.

## Source artifacts

- `LAYER2_RV_SIZING_REPORT.md`
- `portfolio_metrics.csv`
- `paired_inference.csv`
- `period_summary.csv`
- `random_control_distribution.csv`
- `random_control_boolean_summary.csv`

The assistant reviewed the committed compact outputs and code. It did not independently rerun the user's local SQLite/Parquet experiment.
