# Stage III — Frozen baseline arithmetic: Dual Momentum and Markowitz sizing

**Status:** frozen design contract, 2026-12-25.  
**Scope:** mandatory deterministic Selector benchmark and its separate sizing benchmark.  
**Implementation status:** not implemented. This document authorizes later implementation of these exact baselines only after the four independent Selector proposals have been frozen and reviewed. It does not authorize implementation of any proposal.

## 1. Design decisions in one page

The notation `RS + MOM` means **relative-strength ranking plus an absolute-momentum eligibility gate**. It does not mean adding two raw return values.

- H5: lookback (L=20) usable observations.
- H20: lookback (L=60) usable observations.
- Raw momentum (M_{i,t,L}): cumulative log return over the last (L) valid observations.
- Relative strength (RS_{i,t,L}): cross-sectional percentile rank of that same cumulative return across the fixed ten-instrument universe.
- Absolute-momentum gate: eligible only when (M_{i,t,L}>0). Zero and negative momentum do not pass.
- Dual Momentum score: percentile rank for instruments passing the absolute gate; non-passing instruments are marked `MOM_FILTERED`, not assigned an artificial bottom score.
- If no instrument passes, the Selector abstains and the sizing baseline holds cash.

This is the standard two-part meaning of Dual Momentum: relative strength decides **which positive-trend assets lead**, while absolute momentum decides **whether any asset clears the zero-return hurdle**.

## 2. Why RS and MOM are not added arithmetically

The existing H1 RS specification defines RS20 as the sum of the previous 20 usable log returns. The existing `scripts/global_macro_research/h4_momentum.py` defines `momentum_20` using exactly the same sum over the previous 20 usable log returns. Therefore, for a given instrument/date with identical continuity and PIT inputs:

[
RS^{raw}_{20}=MOM_{20}
]

Adding the two raw values would simply double the same signal. It would not create a second source of information. The same issue applies to an RS60/MOM60 pair if both are defined as the same trailing 60-observation return.

The frozen construction therefore gives the two concepts distinct **roles**, not fictitious independent data:
- RS is the cross-sectional ordering transform.
- MOM is the absolute zero-hurdle eligibility test.

No z-scoring, volatility adjustment, optimized weights or learned thresholds are introduced.

## 3. Point-in-time and universe contract

- Fixed universe: IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper.
- Decision timestamp: 00:05 UTC on date D.
- Every feature uses observations strictly before D.
- (L) counts usable observations for that instrument, not calendar days or certified exchange sessions.
- All (L) returns must be finite and belong to one valid continuity segment.
- Latest prior usable close must be no more than three calendar days old, consistent with the frozen H1 pooled-RS operational contract.
- Require a complete valid ten-instrument cross-section for a baseline decision. Do not silently rank a changing subset.
- No forward fill, synthetic bars, zero-return imputation, ticker-order tie-break or continuity repair.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; this baseline does not claim verified same-contract futures returns or executable futures P&L.
- A failed input contract yields an explicit date-level `ABSTAIN_INCOMPLETE_CROSS_SECTION` status. The missing instrument and reason remain in output.

## 4. Exact Dual Momentum arithmetic

For each instrument (i), let (r_{i,s}=ln(P_{i,s}/P_{i,s-1})) be the valid close-to-close log return. At decision time (t), using only the last (L) valid returns strictly before the decision:

[
M_{i,t,L}=sum_{j=1}^{L}r_{i,t-j+1}
]

Use (L=20) for H5 and (L=60) for H20.

### 4.1 Relative-strength rank

On a complete ten-instrument date, rank (M_{i,t,L}) in ascending order, with rank 1 assigned to the lowest value and rank 10 to the highest. Exact ties receive average ranks.

[
RS^{pct}_{i,t,L}=rac{rank^{avg}_{i,t,L}-1}{10-1}
]

The score lies in [0,1]. Higher values indicate stronger trailing performance relative to the fixed cross-section. Ties remain ties.

### 4.2 Absolute-momentum gate

[
A_{i,t,L}=\mathbb{1}[M_{i,t,L}>0]
]

The hurdle is strictly greater than zero. Exact zero does not pass. Zero is the fixed cash-proxy hurdle because no admitted risk-free cash-return series is part of this Selector input contract. Do not substitute RGBI or a bond yield for cash.

### 4.3 Final baseline output

For a valid complete date:
- If (A_{i,t,L}=1), set `eligible=true` and `dual_momentum_score=RS_pct`.
- If (A_{i,t,L}=0), set `eligible=false`, `status=MOM_FILTERED`, and `dual_momentum_score=null`.
- Preserve `raw_momentum_log_return`, `RS_pct`, the absolute-gate result and all source lineage for every instrument.
- Rank all ten instruments by RS for diagnostic/ranking metrics. Separately expose the eligible positive-momentum subset as the selectable set. Do not confuse an ineligible asset with a missing observation.
- Within the selectable subset, preserve average-rank ties. If a downstream interface requires one selected name and the top eligible score is tied, abstain rather than breaking the tie by ticker or file order.
- If no instrument passes the absolute gate, emit `NO_POSITIVE_MOMENTUM` and a 100% cash sizing state.

The `+` in the shorthand `RS20 + MOM20` or `RS60 + MOM60` is therefore a conceptual conjunction: **relative rank, conditional on positive absolute momentum**. It is not numeric addition.

## 5. Evaluation contract for Dual Momentum

- Primary target remains T2, with H20 primary and H5 secondary.
- T2 tercile labels are formed using the canonical full eligible ten-instrument cross-section, not recalculated over only the positive-momentum subset.
- Report full-universe ranking metrics using the raw RS ordering on the same complete dates.
- Separately report selection metrics for the positive-momentum subset: selected-group outcome, top-k regret/spread, eligible count, positive-momentum coverage, no-positive-momentum frequency and abstention.
- Always show coverage beside conditional performance. A candidate may not claim superiority by abstaining on difficult dates without matched-coverage comparisons.
- Preserve the exact common dates, universe, PIT availability, T2 labels and evaluation implementation for all four proposals.
- The baseline is deterministic and has no fitted parameters. Historical evaluation is a forward-origin test, not an untouched holdout.

## 6. Separate sizing baseline: Dual Momentum + Markowitz

The sizing benchmark is a constrained mean-variance portfolio on the instruments that pass the Dual Momentum absolute gate. It is a specific point on the Markowitz efficient frontier:

**Minimize portfolio variance while requiring expected return to be no lower than the equal-weight Dual Momentum basket's estimated expected return.**

This avoids an arbitrary risk-aversion coefficient. It asks a precise question: can Markowitz reduce estimated variance without lowering the baseline basket's estimated return?

### 6.1 Expected-return estimate

Use the same trailing (L)-observation cumulative log return (M_{i,t,L}) that drives Dual Momentum. Let (Delta d_{i,t,L}) be the actual calendar-day distance between the first and last close in that (L)-return window.

[
\mu_{i,t}=365.25\times\frac{M_{i,t,L}}{\Delta d_{i,t,L}}
]

This is an annualized continuously compounded expected-return proxy, in annual log-return units. It is a deliberately simple momentum extrapolation, not a statistically calibrated forecast. No clipping, winsorization, fitted return model or post-hoc adjustment is permitted.

For the current eligible set (E_t), define the equal-weight reference return:

[
\mu^{EW}_t=\frac{1}{|E_t|}\sum_{i\in E_t}\mu_{i,t}
]

### 6.2 Covariance estimate

- Use a fixed weekly as-of grid at Monday 00:05 UTC.
- At each weekly timestamp, use the latest valid close strictly before the timestamp, provided its age is no more than three calendar days. This is point-in-time as-of sampling, not daily forward filling or synthetic-bar creation.
- Compute close-to-close weekly log returns between consecutive weekly snapshots.
- Estimate covariance from the trailing 104 weekly return vectors, requiring at least 52 **listwise-complete** weekly vectors for the current eligible set. A vector is retained only when every currently eligible instrument has a valid weekly return.
- Apply Ledoit–Wolf linear shrinkage toward a scaled-identity target to the sample covariance. Pairwise covariance assembled from different samples is not permitted.
- Annualize the shrunk weekly covariance:

[
\Sigma^{ann}_t=52\,\widehat{\Sigma}^{LW}_{weekly,t}
]

Listwise completeness and shrinkage keep the covariance matrix coherent and positive-semidefinite/regularized rather than constructing a potentially invalid matrix from unrelated pairwise samples.

### 6.3 Optimization problem

For (k=|E_t|) eligible instruments, solve:

[
\begin{aligned}
\min_{w_t}\quad & w_t^\top\Sigma^{ann}_t w_t \\
\text{s.t.}\quad
& \sum_{i\in E_t}w_{i,t}=1,\\
& \mu_t^\top w_t\geq\mu^{EW}_t,\\
& 0\leq w_{i,t}\leq w_{max}(k).
\end{aligned}
]

The per-instrument cap is:

[
w_{max}(k)=\min\left(1,\max\left(0.40,\frac{1}{k}+0.10\right)\right)
]

This gives a 40% cap for baskets of four or more assets, allows modest flexibility for smaller baskets, and remains feasible for a single eligible asset. There is no shorting, leverage or gross exposure above 100%.

The equal-weight portfolio satisfies the expected-return floor by construction and is feasible under the cap, so the primary optimization problem has a known feasible reference point whenever covariance is available.

### 6.4 Fallback and rebalance rules

- (k=0): 100% cash; status `NO_POSITIVE_MOMENTUM`.
- (k=1): 100% in the only eligible asset; covariance optimization is unnecessary.
- Fewer than 52 complete weekly return vectors: equal-weight the eligible set; status `EQUAL_WEIGHT_FALLBACK_COVARIANCE_HISTORY`.
- Solver failure, non-finite inputs or infeasible numerical result: equal-weight the eligible set; status `EQUAL_WEIGHT_FALLBACK_OPTIMIZER`.
- Successful optimization: publish weights, expected-return floor, estimated variance, covariance window, shrinkage intensity and solver status.
- Recompute at each canonical daily decision timestamp. No hidden hysteresis or discretionary rebalance override.
- No turnover penalty or transaction costs in this sizing benchmark. Turnover and execution costs belong to the subsequent economic strategy evaluation and must be applied identically to all sizing candidates.
- Cash earns 0% in this gross reference benchmark. This is a declared simplifying convention, not a claim about actual cash yield.

## 7. Interpretation and limits

- The Markowitz output is a research sizing benchmark, not a live allocation recommendation.
- Its expected-return estimate is momentum extrapolation and will be noisy; the covariance estimator is shrinkage-based but does not eliminate estimation risk.
- The return floor is anchored to the equal-weight Dual Momentum basket, not chosen to maximize historical performance.
- The 40% concentration cap and weekly covariance geometry are fixed conventions, not optimized parameters.
- No transaction costs, taxes, financing, liquidity, slippage, futures margin or contract-roll execution are represented.
- The sizing benchmark is evaluated separately from Selector ranking. It cannot be used to claim that a Selector has better T2 ranking quality.
- No parameter search over lookbacks, covariance windows, shrinkage methods, return floors or caps is authorized within this baseline.

## 8. Implementation boundary

This document freezes the arithmetic and the sizing benchmark contract. It does **not** authorize implementation yet. First freeze all four independent Selector proposals, including the owner's last-submitted version. Then review the proposals and baseline contracts together, resolve any interface conflicts without changing the baseline opportunistically, and only then implement the common baseline and candidates.

The original blind Qwen prompt remains a record of the shared problem as first issued. If Qwen has already started from that prompt, provide this contract as the same common baseline addendum to Qwen and the owner proposal before either proposal is finalized. Do not expose either ChatGPT proposal as part of that addendum.
