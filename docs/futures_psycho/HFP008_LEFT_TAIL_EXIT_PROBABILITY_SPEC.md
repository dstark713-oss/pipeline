# H-FP-008 — Left-Tail Exit Probability

## Status and scope

- Owner accepted the revised hypothesis on 2026-12-25.
- Current implementation: owner-run TEST + SIGNAL runner is implemented; its macro input must be the refreshed working snapshot, never the frozen historical snapshot.
- The runner refuses to start when the working snapshot metadata is missing or stale.
- Direction: LONG-only research on the IMOEX proxy.
- Primary target: IMOEX daily index proxy, exactly one five-session holding horizon.
- This is not MIX futures PnL and cannot authorize a FORTS trade.

## Claim

When IMOEX is already in a deep negative 240-session return regime, the simultaneous presence of (i) a decelerating but still negative short-term decline, (ii) a positive five-session RGBI price-index return while IMOEX remains negative, and (iii) relatively compressed five-session realized volatility may identify dates with a higher subsequent five-session IMOEX return than ordinary LONG exposure and the unconditional left-tail regime.

The hypothesis is about the probability/distribution of exiting a deep negative-return regime. It is not a bottom call, classical mean reversion claim, rebound pattern, or sequential cascade. No temporal ordering between the trigger components is required: all conditions must be true at the same decision close.

## Frozen signal definitions

All calculations use completed daily observations only. No forward-fill, interpolation, or cross-segment return is allowed. All rolling thresholds exclude the current observation.

### A. Deep negative regime

Use the rolling 240-observation simple close-to-close return:

`R240(t) = Close(t) / Close(t-240) - 1`

Condition: `R240(t) <= -0.15`.

This is a trailing accumulated return threshold, not a drawdown-from-peak measure and not a percentile estimate.

### B. Decelerating decline

Calculate two adjacent, non-overlapping five-observation simple returns:

- `R5_prev(t) = Close(t-5) / Close(t-10) - 1`
- `R5_recent(t) = Close(t) / Close(t-5) - 1`

Conditions: both returns are strictly negative and `R5_recent(t) > R5_prev(t)`. The latest five-session decline must therefore be less negative than the immediately preceding five-session decline. No positive return or rebound is required.

### C. Cross-market sign divergence

Over the same latest five-observation window:

- `R5_IMOEX(t) < 0`
- `R5_RGBI(t) > 0`

Use the RGBI price index series, not a total-return variant. Align IMOEX and RGBI by exact common observation date. No nearest-date matching or forward-fill.

### D. Volatility compression

Daily log return: `r(t) = ln(Close(t) / Close(t-1))`, within one uninterrupted continuity segment.

Five-observation realized volatility:

`RV5(t) = sqrt(sum(r(t-i)^2, i=0..4))`.

Condition: `RV5(t) <= Q30(RV5(t-240), ..., RV5(t-1))`, using the preceding 240 valid RV5 observations only. Q30 is the 30th percentile with NumPy's linear quantile convention. The current RV5 is excluded from its own threshold. The threshold is fixed at Q30 before the run; it must not be tuned against outcomes.

The move from Q10 to Q30 deliberately relaxes the user's initial lower-decile filter. It remains a lower-volatility regime filter without demanding an extreme bottom-decile observation. This is a design choice, not a claim that Q30 is empirically optimal.

### Combined trigger

A LONG research event occurs only when A, B, C and D are all true on the same IMOEX decision date. Their order of appearance is irrelevant. No other discretionary condition is permitted.

## Entry, exit and target

- Signal is known after the close on date T.
- Entry: next usable common IMOEX session close, T+1.
- Exit: IMOEX close after five subsequent usable IMOEX observations, T+6.
- Holding period: exactly five IMOEX observations from entry close to exit close.
- Gross target: `IMOEX_Close(T+6) / IMOEX_Close(T+1) - 1`.
- Only H5 is tested. No alternate horizons are part of this confirmatory family.
- LONG only; no stops, scaling, leverage, or discretionary exits are modeled.

If an entry-to-exit interval crosses an IMOEX continuity break, the event is invalid and excluded. No signal may be entered if a complete five-observation forward target is unavailable.

## Constituents: diagnostics only

Inspect the following adjusted MOEX stock spot-price series separately:

- SBER
- GAZP
- LKOH
- ROSN
- NVTK

For each ticker, report coverage and diagnostics corresponding to the index features where available: trailing 240-observation return, previous/recent adjacent five-observation returns, RV5 and forward T+1-close to T+6-close return on accepted IMOEX event dates.

Do not form an equal-weight basket, average these five names into a synthetic IMOEX, or use them as signal conditions. They are diagnostic context only. No contribution attribution is claimed without point-in-time IMOEX constituent weights.

## Data sources and preflight

Use existing local databases only, read-only:

1. `data/gm_dataset/global_macro_working_processed.sqlite`
   - table `observations`, approved `USABLE` rows and stored continuity segments;
   - exact series IDs `IMOEX` and `RGBI`;
   - table `metadata`, expected processing version `2026-12-14-mox-working-saturday-v5`.
2. `data/processed/moex_daily_adjusted.sqlite`
   - table `adjusted_daily_bars`;
   - `TQBR` / `EQBR` board rules and existing stock-panel exclusions/suspension treatment;
   - exact SECIDs SBER, GAZP, LKOH, ROSN, NVTK.

The lightweight access smoke test checks paths, schema, exact series/ticker availability, small metadata/count/date samples and basic overlap. It does not download full histories, write or refresh databases, calculate research outcomes, or produce a signal. Before each full run, the owner refreshes the working dataset with `python scripts/futures_psycho/dataset/refresh_working_dataset.py`. The full runner reads only `global_macro_working_processed.sqlite`, checks its generation timestamp and inclusive sample cutoff, and blocks if either is missing or more than seven calendar days stale. It never falls back to the frozen `global_macro_processed.sqlite` snapshot.

Full TEST + SIGNAL implementation is gated on the owner-reviewed smoke-test report confirming the required series, schema, history coverage and common-date alignment. If the required series or historical coverage is unavailable, revise the data design or mark the hypothesis blocked/insufficient before writing the full runner.

## Confirmatory evaluation design (to be implemented only after preflight)

- Chronological OOS: final 10 calendar years ending on the last synchronized feature-ready IMOEX/RGBI date. The OOS start is that last feature-ready date minus ten calendar years; all earlier feature-ready dates are pre-OOS history. All feature construction remains causal; thresholds use only prior observations.
- Primary round-trip cost: 20 bps. Sensitivity: 10/20/30/50 bps.
- Five-session cooldown between accepted entries. No overlapping event holding periods.
- Primary comparison 1: net event return versus cash.
- Primary comparison 2: net event return versus cost-matched unconditional LONG IMOEX returns over eligible OOS entry dates.
- Primary comparison 3: net event return versus the cost-matched left-tail baseline, defined as all eligible OOS dates with A true, whether or not B/C/D are true.
- Baselines use the same entry/exit convention, continuity rules, OOS boundary, costs and five-session non-overlap rule.
- Inference: 10,000 circular moving-block bootstrap replications, block length 5 accepted events; two-sample inference must include uncertainty in both event and benchmark means.
- Holm FWER 5% over the three pre-registered primary comparisons.
- Minimum 30 OOS trigger events and at least 30 observations in each comparison sample. If unmet, verdict is INSUFFICIENT; do not loosen filters or thresholds.
- SURVIVED requires positive net event mean with one-sided 95% lower bound above zero and Holm-adjusted p <= 0.05, plus positive excess over both unconditional LONG and left-tail baseline with one-sided 95% lower bounds above zero and Holm-adjusted p <= 0.05.
- With adequate sample but failed gates, verdict is KILLED.
- Win rate and constituent diagnostics are descriptive only, not survival gates.

## Current signal

A current proxy trigger may be reported only after the hypothesis has SURVIVED. Otherwise the state is always `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`. A surviving proxy trigger is not an executable FORTS signal.

## Limitations

1. IMOEX and RGBI are index proxies, not MIX/RGBI futures PnL.
2. Adjusted MOEX stock prices do not reinvest cash dividends.
3. Historical stock observations do not by themselves establish historical FORTS contract availability or liquidity.
4. The five diagnostic stocks are not a static representation of the IMOEX basket; no point-in-time contribution decomposition is performed.
5. The 240-observation -15% rule is a fixed economic threshold, not a statistical tail percentile.
6. Q30 is a pre-registered engineering choice to avoid an excessively restrictive Q10 filter; it is not selected by backtest optimization.
7. A surviving proxy result still requires actual MIX contract mapping/history, current quote, spread, liquidity, margin, multiplier, execution and Portfolio Agent compatibility.

## Outputs

- Access smoke test: `scripts/futures_psycho/experiments/08_check_hfp008_data_access.py`
- Access report: `docs/futures_psycho/HFP008_DATA_ACCESS_CHECK.md`
- Full TEST + SIGNAL runner: not yet authorized/implemented.
- Machine outputs, if later needed, remain local under ignored `data/futures_psycho/`; never commit CSV/JSON machine outputs.


## Implementation freeze addendum (2026-12-25)

The owner-run TEST + SIGNAL implementation is registered at
`scripts/futures_psycho/experiments/09_run_hfp008_left_tail_exit_probability.py`.

Implementation details frozen before the owner run:
- OOS boundary is a fixed ten-calendar-year window ending on the last synchronized feature-ready IMOEX/RGBI decision date. The start is the last feature-ready date minus ten calendar years; earlier feature-ready dates are pre-OOS history. This replaces the earlier 70/30 date-count split because it produced only about 4.3 years of OOS evaluation despite more than 22 years of available feature-ready history. The trigger definitions and thresholds remain unchanged.
- Trigger, left-tail baseline (A true) and unconditional LONG baseline (all synchronized feature-ready dates) are each independently sampled on the same OOS date range.
- All three samples use T-close signal, next IMOEX usable close T+1 entry, T+6 close exit, complete same-continuity-segment target and a separate five-session non-overlap cooldown.
- The 20 bps round-trip cost is subtracted from event and both baseline returns. Cost sensitivity is reported for 10/20/30/50 bps.
- Net-vs-cash inference uses a circular moving-block bootstrap over accepted event returns. Excess comparisons use independent circular moving-block resampling of the event and corresponding benchmark return sequences; 10,000 replications, block length five observations. Holm correction covers exactly the three pre-registered primary comparisons.
- Minimum sample size is 30 accepted OOS trigger events and 30 accepted observations in each benchmark. Failure to meet any minimum is INSUFFICIENT, not KILLED and not a reason to relax the trigger.
- Five diagnostic stocks use the established approved-board market calendar, TQBR priority/EQBR fallback and no-forward-fill continuity. Their returns are measured only when exact T, T+1 and T+6 dates exist; they never enter the trigger or survival gate.
- The runner reads the refreshed working snapshot (`global_macro_working_processed.sqlite`) only; it validates snapshot generation metadata and the inclusive sample cutoff (maximum age seven calendar days) before computing any result. It reports a current proxy state only if latest IMOEX/RGBI source dates are synchronized and no more than seven calendar days stale. Any proxy result remains non-executable FORTS research.
- Human report: `docs/futures_psycho/HFP008_LEFT_TAIL_EXIT_PROBABILITY_REPORT.md`.
- Machine JSON: local ignored path `data/futures_psycho/hfp008_left_tail_exit_probability_results.json`; never commit it.


## Evaluation-window amendment (2026-12-25)

The first full run used the frozen final-30%-of-dates split and therefore evaluated only 2022-06-06 through 2026-09-18, approximately 4.3 calendar years. The run produced two trigger events and was correctly classified INSUFFICIENT. The available feature-ready history begins 2004-11-17, so the short OOS window was caused by the percentage split, not by a lack of historical data.

Owner-directed amendment: use a minimum ten-calendar-year chronological OOS window, ending at the last synchronized feature-ready date. Its start is calculated as the last feature-ready date minus ten calendar years. All earlier feature-ready dates remain pre-OOS history. No trigger component, threshold, entry/exit rule, cooldown, cost, benchmark, minimum sample size or statistical gate is changed.

The initial four-year OOS result is retained as an insufficient preliminary run. Because the ten-year window was selected after that preliminary output was observed, the expanded evaluation is an amended analysis rather than a pristine untouched confirmatory holdout. The report must disclose this chronology. No parameter tuning or rescue variants are permitted.


## Refreshed-data source correction (2026-12-25)

A code-path audit after the owner run found a source-path mismatch: `refresh_working_dataset.py` rebuilds `data/gm_dataset/global_macro_working_processed.sqlite`, while the H-FP-008 smoke test and full runner had been reading the frozen `global_macro_processed.sqlite` snapshot (whose processor default cutoff is 2026-12-01). Therefore running the refresh command did not update the database consumed by H-FP-008.

Correction: both H-FP-008 preflight and full runner now point to `global_macro_working_processed.sqlite`. The full runner requires processor metadata (`generated_at_utc`, `sample_upper_bound_inclusive`, and source fingerprint), and blocks if the snapshot cutoff, generation timestamp, or latest usable IMOEX/RGBI source date is more than seven calendar days old. No fallback to the frozen snapshot is permitted. The frozen research database and its historical cutoff remain unchanged.

The prior owner report remains a valid result for the older frozen input snapshot, but its source freshness/current proxy state is not current. Rerun after pulling these changes and executing the refresh command. This source-path correction does not change the registered trigger, OOS boundary, event sample, costs, or statistical gates.
