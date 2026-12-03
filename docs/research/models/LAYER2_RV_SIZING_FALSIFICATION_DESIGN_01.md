# Layer 2 — RS TOP10 Realized-Volatility Sizing Falsification Design 01

**Status:** user-approved and implemented; local full-data execution pending  
**Date:** 2026-12-04  
**Parent:** `docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md`  
**Previous layer:** frozen RS 240/60 TOP10 selector

## 1. Research question

Does assigning smaller weights to higher-current-volatility names within the already selected RS TOP10 improve portfolio risk characteristics relative to holding the same ten names at equal 10% weights?

This is an incremental portfolio-construction test. It does not retest RS, search for a better selector, or train a model.

The comparison must isolate the contribution of the volatility-based assignment, not merely the effect of holding more cash or fewer names.

## 2. Frozen upstream selector

Reuse the accepted RS selector without modification:
- At each rebalance date, construct the PIT TOP50 cohort using membership known at that date.
- Calculate the frozen 240-session RS score using the approved DM-001 definition.
- Select the ten highest-ranked eligible instruments with deterministic SECID tie-breaking.
- Do not change the selector, formation window, holding horizon, or selected names between portfolio variants.

The RS selector's historical evidence and limitations remain in the research checkpoint. Layer 2 does not upgrade that evidence into proof of standalone alpha.

## 3. Portfolio timing and return construction

- Signal is formed after the close of rebalance date t.
- Positions earn returns from t+1 onward.
- Rebalance on a fixed, non-overlapping 60-source-session schedule, consistent with the RS evaluation horizon.
- Anchor the schedule at the first date with a valid RS TOP10 signal; subsequent scheduled dates are every 60 source-calendar sessions. The anchor is determined mechanically by data availability, not selected by inspecting portfolio outcomes.
- Hold quantities between rebalances; weights drift naturally with realized returns. Do not reset weights daily.
- Use the full adjusted-price history for PIT constituents, including after they leave TOP50.
- Reuse the established adjusted-price and adjacent-return construction. Corporate-action price-scale adjustments are included; cash dividends are not reinvested.
- Signal returns use strict adjacent valid adjusted closes; no forward fill or gap bridging is used to construct RS or RV60.
- Portfolio valuation reuses the established RC-001 marking policy consistently across all variants: carry the last valid close through a pause, recognize the cumulative move when trading resumes, and infer zero recovery after 60 source sessions with no later valid quote. This is a proxy, not an official delisting feed. Report stale-price and terminal-event exposure.
- Cash earns zero in this gross comparison.
- Report turnover, but do not claim net-of-cost performance. No fees, slippage, financing or capacity model is included in this pass.

The rebalance anchor is the first mechanically available valid RS TOP10 date. The code records it in run metadata.

## 4. Volatility signal and quintile assignment

Proposed primary estimator: trailing 60-session realized volatility from daily adjacent log returns, using the same RV60 construction already used in RC-001.

At rebalance date t:
1. Calculate each PIT TOP50 member's RV60 using information available through close t only.
2. Form cross-sectional quintile cutoffs using the signal-valid PIT TOP50 cohort at t, not only the ten RS-selected names.
3. Assign each selected RS name to Q1–Q5 using those cutoffs. Q1 is lowest volatility; Q5 is highest.
4. Require the established minimum valid history for RV60. A selected name with unavailable RV60 must not be silently assigned a bucket or dropped. Its treatment must be explicit in output and coverage accounting.

Why rank against the full PIT cohort: the quintile then represents the name's current relative volatility state in the investable research universe, rather than a mechanically unstable rank among only ten selected names.

This proposal deliberately uses RV60 because it is already studied and available in the pipeline. No lookback search is proposed.

## 5. Frozen sizing schedule

Use the architecture's endpoints and a simple linear intermediate schedule:

| Current RV quintile | Target capital weight |
|---|---:|
| Q1 | 10.0% |
| Q2 | 7.5% |
| Q3 | 5.0% |
| Q4 | 2.5% |
| Q5 | 0.0% |

Each weight is a fraction of total portfolio capital, not a fraction of the invested sleeve. The residual remains in zero-yield cash. The weights are not renormalized to 100%.

This schedule is fixed for the primary test. No grid search over alternative schedules, quintile boundaries, or lookbacks.

## 6. Primary portfolio variants

All variants use identical dates, RS-selected names, price paths, terminal-event rules and rebalance timing.

**A. Equal-weight RS baseline**
- Ten RS names at 10% each.
- Fully invested at each rebalance, subject to valid-price constraints.

**B. RV-sized RS portfolio**
- Same ten RS names.
- Assign 10/7.5/5/2.5/0% according to current PIT TOP50 RV quintile.
- Residual capital remains cash.

Primary estimand is the paired difference between B and A in portfolio outcomes over the same historical path.

## 7. Control for the cash / fewer-holdings explanation

Add one random-assignment control:

**C. Randomized quintile-to-weight assignment**
- On each rebalance date, keep the same ten RS names.
- Randomly permute the five volatility-quintile weight labels across the ten selected names while preserving the exact multiset of weights assigned by variant B on that date.
- Use 250 permutations with fixed seed 20261204, recorded in the run metadata.
- Compare the actual volatility-based assignment with this within-date random assignment distribution.

This control preserves the same total invested capital, same number of zero-weight positions, same weight concentration and same cash share. It tests whether assigning smaller weights specifically to higher-RV names matters, rather than merely holding less exposure.

The number of permutations and seed must be recorded before execution. If computationally convenient, report the exact/Monte Carlo benchmark method and its uncertainty. The randomization control is secondary; A versus B remains the primary comparison.

## 8. Outcomes and reporting

Report for A, B and C:
- CAGR / annualized return;
- annualized realized portfolio volatility;
- maximum drawdown;
- Sharpe ratio with zero risk-free rate, clearly labeled as gross;
- Calmar ratio;
- average invested and cash weights;
- turnover at rebalance dates;
- valid-day and full-path coverage;
- number of rebalances and effective observations;
- exposure to stale-price marks and inferred terminal disappearances.

Primary decision dimensions:
1. Does B reduce realized portfolio volatility versus A?
2. Does B improve maximum drawdown versus A?
3. What return is surrendered or retained while achieving any risk reduction?
4. Does B outperform the randomized assignment control C on risk-adjusted outcomes?

Do not declare success from a lower volatility number alone if it is obtained by materially sacrificing return. Present the return/risk trade-off directly. Do not optimize weights against CAGR, Sharpe or drawdown.

## 9. Inference and temporal stability

- Preserve the full source-session calendar and missing positions.
- Use paired daily portfolio return differences for inference.
- Because the portfolio is held in 60-session blocks and returns may remain serially dependent, use calendar-aware HAC and a circular moving-block bootstrap on the paired daily series. Predeclare a 60-session primary block and 120-session sensitivity; retain calendar gaps.
- Report uncertainty for mean daily return difference and realized-risk comparison where a defensible paired procedure is available. Maximum drawdown is path-dependent; report it as a descriptive path statistic and compare chronological subperiods rather than attaching a naive standard error.
- Report full-history results and fixed broad periods 2005–2012, 2013–2019, 2020–2026 as descriptive stability checks.
- No random train/test split, no parameter selection on later periods, and no leakage from future outcomes into rebalance weights.

## 10. Missingness and implementation rules

- RV60 uses only returns available through t.
- No selected name is removed retrospectively because it later exits TOP50.
- A missing future price/outcome is handled by the established source/terminal-event policy and reported by portfolio variant.
- Missing RV60 at formation is reported separately. A selected name with missing RV60 retains the baseline 10% weight in B; it is not treated as a sell signal. The name is flagged and the missing count is reported. The same selected names remain in A at 10%.
- Synthetic tests should cover quintile assignment, weight mapping, rebalance timing, drifting holdings, missing RV, cash accounting, and identical-path matching between variants.
- Implementation was authorized by the user after this design review; the published package and validation boundary are recorded in Section 13.

## 11. Decision rule

Layer 2 is useful only if:
- B reduces portfolio risk relative to A on the same selected names and dates;
- the reduction is not explained by cash share or fewer active positions alone, as assessed against C;
- the return sacrifice is proportionate to the risk reduction and the overall risk/return profile improves rather than merely shifting to cash;
- the direction is not entirely driven by one short subperiod or a small number of names;
- coverage and terminal-event treatment do not materially favor B.

If B only reduces risk because it holds more cash and does not beat C's random assignment control, conclude that the tested RV ranking does not add useful sizing information. If B fails, do not proceed to Layer 3 ML sizing forecasts.

No minimum Sharpe or CAGR target is invented here. The user explicitly rejected fixing a numeric risk/return compromise before seeing the experiment. After the run, review the observed changes in volatility, drawdown, CAGR, Sharpe/Calmar, cash share and the randomized assignment control, then decide from the evidence whether the trade-off is worthwhile. This is an exploratory research decision, not a confirmatory test with a predeclared numeric success threshold. Do not describe a post-result judgment as independent statistical confirmation.

## 12. Explicit non-goals

- No ML, volatility-direction forecasting or nonlinear veto in this experiment.
- No alternate RV windows, alternative quintile definitions, or weight-schedule optimization.
- No re-testing or modification of RS.
- No transaction-cost optimization, portfolio optimizer, GARCH, covariance model, macro/cross-market features, or live trading rule.
- No broad diagnostic expansion unless a concrete defect could reverse the Layer 2 decision.

## 13. Implementation boundary

Implementation published in `scripts/experiments/rs_rv_sizing/`:
- `config.py`: frozen experiment settings;
- `data.py`: read-only SQLite/PIT loading, strict adjacent returns, established portfolio marking;
- `signals.py`: frozen RS TOP10 and full-PIT RV60 quintiles;
- `portfolio.py`: A/B/C portfolio paths, drifting holdings, turnover and path metrics;
- `inference.py`: calendar-preserving HAC and circular block bootstrap;
- `run.py`: orchestration and report generation;
- `tests/test_layer2.py`: focused synthetic tests;
- `README.md`: execution instructions and output contract.

Six synthetic tests passed in the assistant's scratch environment. This is not a run against the user's local SQLite/Parquet history. The user must pull main, run the tests and full experiment, then push outputs for review. The assistant has not executed the full-data experiment. Working RS code and unrelated packages were not modified.
