

## Independent audit and PM calibration — decision date 2026-12-22 (signal 22.12; finalized 2026-12-23 00:05 +05)

### Confirmed process failures
The external Qwen audit correctly identified omissions in the 22.12 PM report: it failed to show the proxy attribution already permitted by Governance §4/§9; omitted the mandate-attainability block required by §4; omitted visible incumbent de-anchoring and retention rationales; failed to show 20/60/252 shadow/benchmark comparisons; treated a sector-level factor-overlap hypothesis as if measured; and marked self-audit PASS despite missing alternatives/counterfactuals/falsifiers. It also used a stale intraday MOEX observation where the full-session close was available. These are PM execution failures, not missing governance permissions.

### Corrected quantitative interpretation
For the 21.12 and 22.12 owner-reported returns, under an explicitly labelled 8% equity / 92% SBMM proxy, the implied equity-sleeve returns are -1.085% and +1.405%. Exposure contributions to mix-relative performance are +0.798 pp and -0.718 pp; implied selection contributions are +0.062 pp and -0.027 pp. Exposure therefore explains 92.8% and 96.4% of the respective **mix-relative** observations. The residual is zero by construction because the sleeve return is inferred from portfolio return; this is not independent evidence of zero residual or proven selection skill.

The 8% equity allocation makes the max(SBMX,SBMM) hurdle structurally difficult on strong SBMX up-days. On 22.12 the implied equity sleeve would have needed +21.405% to produce non-negative daily Reward if reserve earned SBMM's +0.03%. This is not mathematical impossibility: sufficient alpha can overcome the hurdle. It is an exposure/mandate compatibility issue to surface to the owner, not a reason to silently alter the mandate or chase the index.

### Stale-snapshot correction
Qwen's SBER #10/#10 critique used the 21.12 Quant snapshot. The latest committed 22.12 snapshot is SBER RS #9 / Ridge #3, and the current 13-name union includes HYDR while HEAD is no longer present. Qwen's SBER reduction rationale is rejected as stated. Current RS/Ridge ranks remain relative evidence, not absolute forecasts or weights.

### Accepted operating corrections
- Always show actual attribution where available, otherwise clearly labelled proxy attribution with assumptions and residual caveat.
- Always show mandate attainability separately from realized skill, including 20/60/252 matched horizons where data exist and algebraic daily diagnostics when the hurdle changes benchmark.
- For every incumbent, record: would PM initiate from cash at current weight today; what is the explicit retention thesis; what would trigger HOLD/REDUCE/SELL; what transition costs/tax/liquidity data are missing. This is a diagnostic, not an automatic trade rule.
- Public valuation collection is a PM duty. If it is not completed, mark it as a PM work gap and do not claim the candidate universe has been fully investment-compiled.
- Sector/industry labels alone cannot establish portfolio concentration. Factor/covariance overlap must be measured; absent data, label the overlap hypothesis and do not use it as a decisive veto.
- Self-audit cannot PASS unless alternatives, counterfactuals, falsifiers, invalidation and open tasks are actually present in the report.
- Use full-session market observations when available and preserve signal_date, generated_at and decision_at separately.

### Rejected Qwen recommendations
- Do not reduce SBER from 3.5% to 2.5% on a stale #10/#10 premise; latest ranks are #9/#3.
- Do not initiate LKOH at 1.5% without the valuation and factor evidence that the same audit says is missing.
- Do not set YDEX to 0.5% by intuition. Its selector exit and negative short-horizon evidence block ADD and require a retention/REDUCE review, but do not derive an exact residual weight.
- Do not adopt a 7% equity target merely because it is one percentage point more defensive. No comparative portfolio evidence establishes it as superior.
- Do not describe the 8% equity mandate hurdle as mathematically impossible. It is difficult on SBMX-led up-days, not impossible.

### Current decision
HOLD, unchanged weights: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%. This is a no-trade decision pending completion of valuation, incumbent and shadow-comparison work; it is not a certification that the incumbent weights are optimal. The decision date is 22.12 and the latest available Quant signal is 22.12; the decision was finalized at approximately 00:05 (+05) on 23.12, without using any 23.12 performance or Quant data.

### Open work (not completed)
1. 20/60/252 session matched total-return comparison: actual portfolio, SBMX, SBMM, fixed 50/50 mix, mechanical RS TOP10, mechanical Ridge TOP10 and a passive equity/cash comparator at matched exposure and costs.
2. Public valuation matrix for the full current Quant union plus all incumbents; include date, source, denominator, corporate-action treatment and comparability caveats.
3. Incumbent de-anchoring and retention review for SBER, TATN and YDEX; include transition costs, taxes and liquidity only where supported.
4. NVTK gas/LNG/export factor decomposition; do not infer diversification or concentration from sector names.
5. Obtain owner-reported 18.12 return observation if available; do not interpolate.
6. Decide with owner whether up-day benchmark lag under the max(SBMX,SBMM) hurdle is an accepted cost of defensive exposure, whether exposure should be reconsidered, or whether the mandate itself should be reviewed. PM cannot choose this silently.


## PM cycle — signal date / decision date 2026-12-23

Owner supplied the missing 23.12 daily performance: portfolio +0.12%, SBMM +0.04%, SBMX +1.19%. Daily Reward = -1.07 pp; fixed 50/50 mix = +0.615%, mix-relative = -0.495 pp. On a matched 21–23.12 three-session compounded basis, portfolio +0.210038%, SBMM +0.110040%, SBMX +1.035823%, fixed daily-reset 50/50 mix +0.581743%; cumulative mandate Reward versus the compounded hurdle = -0.825785 pp and mix-relative = -0.371705 pp. This is not a 20/60/252 assessment; 18.12 remains missing.

Under the explicit 8% equity / 92% SBMM reserve proxy, 23.12 implied equity-sleeve return is +1.04%. Exposure contribution to mix-relative result is -0.483 pp; implied selection contribution -0.012 pp; residual zero by construction. The 8% sleeve would have needed +14.415% to clear the daily max(SBMX,SBMM) hurdle. These are algebraic diagnostics, not actual sleeve attribution or evidence that equity risk should be raised.

Latest Quant snapshot is signal/data date 23.12, generated 17:11:10 UTC: RS/Ridge HEALTHY; PIT TOP50 50 valid adjusted-close; 49 complete candidates; Ridge version ridge-b-h20-367bd44b2534; 151,003 training rows; last matured label 22.12. Current union expanded to 15. Historical OOS monitor remains 2,434 paired dates, latest bar 11.11 (42 calendar days old), so it is stale as fresh absolute-return validation. Current top dual-rank names are TATN (#3/#1), LKOH (#4/#2), and SIBN (#1/#6); CNRU is RS #2 / Ridge #9. YDEX remains outside the union.

Local regime remains negative, short moderately negative, long moderately negative toward neutral conditional on disinflation. Two-session MOEX recovery is not a confirmed regime reversal. CBR December survey raised 2026 CPI forecast to 7.4% and 2027 to 5.2%; key rate remains 14%. Brent's 23.12 intraday reversal after geopolitical de-escalation comments illustrates event sensitivity.

Decision: **HOLD**, unchanged SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%. No BUY/ADD/REDUCE/SELL. The strongest unheld dual-rank candidate LKOH still lacks a sufficiently comparable valuation/factor-risk case; TATN's rank leadership does not justify increasing an incumbent position without valuation and marginal contribution; YDEX's selector exit blocks ADD but does not alone establish an optimal reduction weight. Futures Psycho H-FP-001/H-FP-004/H-FP-005 remain killed for their tested specifications; no derivatives signal.

The −16.5% modeled-MDD working point is retained as a qualitative PM budget, not an empirical or certified scenario constraint. Self-audit remains **INCOMPLETE, not PASS** because 20/60/252 shadow comparisons, public valuation matrix, incumbent counterfactuals, complete NAV risk and factor decomposition remain open. No Research Agent or Quant Tool code was changed.
