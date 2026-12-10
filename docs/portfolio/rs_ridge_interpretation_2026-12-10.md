# RS / Ridge interpretation for portfolio selection — 2026-12-10

## Scope and data cutoff

- Review date: 2026-12-10.
- Latest committed signal report: `docs/tools/rs_ru_stocks/latest.md`.
- Signal date and market-data cutoff: **2026-12-09**. The report was generated 2026-12-09 17:49 UTC.
- PIT TOP50: 50 valid adjusted-close securities; 49 complete-case candidates.
- Both current selectors report HEALTHY.
- This is an interpretation of the latest committed signal, not a new model run on the 10 Dec dataset. A new signal should only be published after the latest completed session and the PIT panel/database date are aligned.

## 1. Current ranks

### RS 240/60

| Rank | SECID | Score |
|---:|---|---:|
| 1 | SIBN | 1.000000 |
| 2 | TATN | 0.979167 |
| 3 | FLOT | 0.958333 |
| 4 | DOMRF | 0.937500 |
| 5 | CNRU | 0.916667 |
| 6 | POSI | 0.895833 |
| 7 | VSEH | 0.875000 |
| 8 | HEAD | 0.854167 |
| 9 | SBER | 0.833333 |
| 10 | NVTK | 0.812500 |

### Ridge Target B / H20

| Rank | SECID | Score |
|---:|---|---:|
| 1 | TATN | 0.567128 |
| 2 | SIBN | 0.562619 |
| 3 | SBER | 0.548643 |
| 4 | MOEX | 0.546352 |
| 5 | NVTK | 0.545479 |
| 6 | DOMRF | 0.545353 |
| 7 | YDEX | 0.542904 |
| 8 | POSI | 0.542338 |
| 9 | GMKN | 0.541847 |
| 10 | ROSN | 0.540858 |

The Ridge score is a cross-sectional prediction on the Target B/H20 rank scale. It is not a probability of positive return, a price target, or an expected-return percentage. RS and Ridge scores must not be averaged or directly compared.

## 2. What the signal says

### Highest convergence: TATN and SIBN

Both securities occupy the first two positions in both selectors. This is the strongest current quantitative confirmation in the universe.

- **TATN:** RS #2 / Ridge #1. Highest Ridge score and near-top RS. This reinforces the existing 5% investment holding. It does not by itself justify adding: the recent market tape has been cautious, and the fundamental review still has unresolved normalized FCF/capital-allocation reconciliation. The stock is a high-priority candidate for marginal-capital comparison, not an automatic add.
- **SIBN:** RS #1 / Ridge #2. The strongest RS and almost the strongest Ridge signal. The fundamental review does not support promoting it to long-term investment core: debt rose, cash remaining after fixed-asset capex and construction-financing repayment was limited, and Q3 margin benefited from a lower tax-payment base. The existing open SIBN-3.27 long is already the appropriate small speculative expression. Do not pyramid merely because the same signal remains high; assess total oil exposure alongside TATN.

### Strong two-model confirmation: SBER, DOMRF and POSI

- **SBER:** RS #9 / Ridge #3. A broad confirmation of relative strength and model ranking, consistent with the strongest fundamental bank franchise in the current core. Existing 7.5% weight already captures this thesis. No increase follows from rank alone; compare marginal expected return with SBMM and monitor capital/credit conditions.
- **DOMRF:** RS #4 / Ridge #6. Strong enough to move into active diligence, but not into the investment core yet. Its housing/project-finance concentration meets a sticky-rate and weak primary-housing backdrop. Existing research supports watch/no trade in the futures sleeve until the credit and housing timing case improves. Do not short solely because the macro is difficult while both selectors remain positive.
- **POSI:** RS #6 / Ridge #8. The clearest new equity candidate among the names not already in the investment sleeve: both selectors agree, and 9M26 operating growth is strong. However, shipments are not the same as recognized revenue or cash conversion; IFRS net income remains negative and R&D intensity is high. Promote to full fundamental/valuation underwriting, not directly to a portfolio weight. It may offer more diversification from the existing oil exposure than adding another oil name.

### Partial confirmation / watchlist

- **YDEX:** Ridge #7, outside RS TOP10. This is a Ridge-only nomination, weaker than dual confirmation. The 10 Dec intraday market report showed a sharp rise after the company restored its EBITDA guidance; that event can explain a one-day repricing but does not turn a Ridge-only rank into dual confirmation. Keep the existing 2.5% holding; do not chase the event move. Reassess guidance quality, data-centre capex and FCF.
- **NVTK:** Ridge #5 / RS #10. Positive but asymmetric confirmation: Ridge likes it more than the frozen RS selector. Add to research queue only after checking why the model ranks it above its observed RS position and refreshing normalized cash flow/netback.
- **FLOT:** RS #3 only. Relative strength without Ridge confirmation. Research candidate, not an immediate investment or futures action.
- **CNRU:** RS #5 only. Quant signal should be read alongside the separate tender/event-risk analysis. Do not treat its RS rank as evidence that the offer will complete or that the event spread is attractive.
- **VSEH and HEAD:** RS-only ranks. No promotion without a completed fundamental case and a fresh review of liquidity/valuation.
- **MOEX, GMKN and ROSN:** Ridge-only ranks. They are nominations for diligence, not portfolio actions.

## 3. Cross-check against the seven fundamental candidates

| Candidate | Latest quant evidence | Interpretation for investment layer |
|---|---|---|
| SBER | RS #9 / Ridge #3 | Strong confirmation; keep 7.5%, no rank-driven increase |
| TATN | RS #2 / Ridge #1 | Strongest convergence; keep 5%, compare before any add |
| YDEX | Ridge #7 only | Keep 2.5%; no chase after event-driven rebound |
| BAZA | Outside both TOP10 | Fundamental candidate remains possible, but no quant confirmation; cash conversion/receivables remain gating issues |
| OZPH | Outside both TOP10 | Defensive fundamental thesis is not invalidated by selector absence; no momentum confirmation, revisit valuation and physical volumes |
| LKOH | Outside both TOP10 | No current selector confirmation; do not infer a negative business verdict from absence in TOP10 |
| T (T-Technologies) | Outside both TOP10 | No current selector confirmation; fundamental thesis must stand on its own |

Absence from a TOP10 is not a sell signal and does not falsify business quality. It only means the name is not currently among the strongest candidates under these two selectors.

## 4. Implications for the speculative sleeve

1. **SIBN remains the strongest signal-led speculative idea**, and the existing small open long is consistent with that. No add without a fresh signal, execution-time liquidity/margin check and whole-portfolio oil concentration review.
2. **TATN has the strongest Ridge score**, but it is already a 5% spot holding and shares oil/export/macro drivers with SIBN. Adding a TATN future would increase common-factor exposure, not create clean diversification.
3. **POSI is the next interesting speculative research candidate** because it has dual quant confirmation and a different economic driver. It still requires a contract liquidity/margin check and a defined fundamental/timing thesis before any trade.
4. **DOMRF remains watch/no trade**: positive dual signal does not erase the rate/housing headwind.
5. No directional short is justified by these ranks. The selectors identify relative leaders, not a complete short thesis or hedge ratio.

The speculative capital budget is not a deployment quota. No trade or size is authorized by this signal report.

## 5. Model reliability and interpretation limits

- Current run status is HEALTHY for both sources: current data, coverage, training and cross-sectional dispersion checks passed.
- Ridge was refit on 150,317 eligible rows, with training period 2005-12-21 to 2026-11-16 and latest matured H20 label 2026-12-08. The model uses ten features and alpha 1000.
- Historical Ridge OOS evidence is **STALE**: latest available paired OOS observation is 2024-10-10, 790 calendar days old. This does not mechanically invalidate the current refit, but confidence in live incremental edge should be discounted.
- Historical research supports Ridge as a better cross-sectional selector than frozen RS on the tested OOS sample. It does not establish a live absolute-return forecast. The historical Ridge TOP10 portfolio test still had a maximum drawdown of about -31.6% at 10 bps per side and omitted important real-world frictions and dividend reinvestment.
- RS/Ridge ranks are candidate-selection evidence only. They do not determine valuation, absolute direction, execution, portfolio fit, leverage or position size.
- No LR/R² trend filter is added. The separate experiment did not validate one.

## 6. Decision tree

- If the name is in both TOP10 and has an underwritten fundamental case: advance to marginal-capital and portfolio-risk comparison.
- If the name is in both TOP10 but fundamental risk is unresolved: active diligence/watchlist, no automatic allocation.
- If the name is in only one TOP10: research nomination; require a reason for selector disagreement and stronger independent evidence.
- If the name is outside both TOP10 but has a fundamental thesis: retain it on fundamental grounds, but do not claim quantitative momentum confirmation.
- If a signal remains high but the existing position already creates concentrated factor exposure: do not add without comparing marginal contribution and stress loss.
- If the latest completed session is not reflected in the report: do not call the old ranks current for a new entry.

## 7. Portfolio conclusion at this cutoff

- Investment sleeve: maintain SBER 7.5%, TATN 5%, YDEX 2.5% pending a separate marginal-capital review. Advance POSI and DOMRF to deeper fundamental underwriting; keep BAZA/OZPH/LKOH/T as fundamental cases whose absence from TOP10 is not a sell signal.
- Speculative sleeve: retain the existing small SIBN long without automatic pyramiding; POSI is the next research candidate; DOMRF remains no trade. No new futures entry is recommended from the 9 Dec snapshot alone.
- SBLB is outside the equity RS/Ridge universe. Any trim must be justified by the separate duration/curve thesis review, not these stock selectors.

## Sources and repository references

- Current signal report: `docs/tools/rs_ru_stocks/latest.md`.
- Signal methodology and validation limits: `docs/tools/rs_ru_stocks/README.md`.
- Fundamental re-underwriting: `docs/portfolio/fundamental_review_2026-12-10.md`.
- SIBN/DOMRF speculative decision: `docs/portfolio/speculative_decision_2026-12-10.md`.
- Short-horizon market context: `docs/portfolio/local_market_sentiment_2026-12-10.md`.
- Market reaction on 10 Dec, including YDEX intraday move: Vedomosti market snapshot, 10 Dec 2026, 12:00 Moscow time.
