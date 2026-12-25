# H-FP-008 — Left-Tail Exit Probability

- Generated UTC: 2026-12-25T18:34:46.543346+00:00
- Verdict: **INSUFFICIENT**

## Decision
H-FP-008 INSUFFICIENT; no signal or trade.

## Frozen design
- All A/B/C/D conditions are simultaneous on signal date T; no sequence is required.
- A: IMOEX trailing 240-observation simple return <= -15%; this is not drawdown from peak.
- B: adjacent non-overlapping IMOEX five-observation returns both negative; recent return is less negative than previous.
- C: IMOEX five-observation return < 0 and RGBI price-index five-observation return > 0; exact common signal date.
- D: RV5 = sqrt(sum of five daily squared log returns); RV5 <= Q30 of prior 240 valid RV5 observations, current excluded, linear quantile.
- Entry: next usable IMOEX close T+1; exit: IMOEX close T+6; one H5 holding period.
- Diagnostic stocks: SBER, GAZP, LKOH, ROSN, NVTK separately; not a basket and not signal inputs.
- Chronological OOS: final 10 calendar years, from 2016-09-18 through 2026-09-18; earlier feature-ready dates are pre-OOS history.
- Five-session cooldown; primary round-trip cost 20 bps; sensitivities (10.0, 20.0, 30.0, 50.0).
- Inference: 10,000 circular moving-block bootstrap replications, block length 5; Holm FWER 5% over three primary comparisons.
- Baselines: net event return vs cash, cost-matched unconditional LONG IMOEX, and cost-matched left-tail-only IMOEX (A true).
- Survival: at least 30 events and observations in each comparison sample; all three positive mean/lower-95% bounds and Holm p <= 0.05.

## Coverage

- exact_date_imoex_rgbi_overlap: 5898
- feature_ready_dates: 3383
- first_feature_date: 2004-11-17
- last_feature_date: 2026-09-18
- stock_diagnostics: SBER/GAZP/LKOH/ROSN/NVTK; separate names only; no equal-weight basket or index contribution attribution.

## OOS samples

- OOS start: 2016-09-18
- Feature-ready dates: 3383
- Trigger events after cooldown: 2
- Left-tail baseline after cooldown: 65
- Unconditional baseline after cooldown: 408

## Primary results

| Comparison | N event | N benchmark | Mean difference / net mean | One-sided L95 | Raw p | Holm p | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| Net event vs cash | 2 | — | -0.007716 | NA | NA | 1.000000 | INSUFFICIENT_SAMPLE |
| Net event excess vs unconditional LONG | 2 | 408 | -0.006351 | NA | NA | 1.000000 | INSUFFICIENT_SAMPLE |
| Net event excess vs left-tail baseline | 2 | 65 | -0.010196 | NA | NA | 1.000000 | INSUFFICIENT_SAMPLE |

### Net mean cost sensitivity

- 10 bps: -0.006716
- 20 bps: -0.007716
- 30 bps: -0.008716
- 50 bps: -0.010716

### OOS event rows

| Signal T | Entry T+1 | Exit T+6 | Gross return | Net return (20 bps) |
|---|---|---|---:|---:|
| 2022-11-29 | 2022-11-30 | 2022-12-07 | 0.008439 | 0.006439 |
| 2022-12-09 | 2022-12-12 | 2022-12-19 | -0.019870 | -0.021870 |

## Five-stock diagnostics (not signal inputs)

- **SBER:** event-date observations 2; forward returns available 2; mean forward return 0.002901.
- **GAZP:** event-date observations 2; forward returns available 2; mean forward return -0.028133.
- **LKOH:** event-date observations 2; forward returns available 2; mean forward return 0.002143.
- **ROSN:** event-date observations 2; forward returns available 2; mean forward return -0.004992.
- **NVTK:** event-date observations 2; forward returns available 2; mean forward return -0.016431.

## Current proxy state

- latest_source_dates: {'IMOEX': '2026-12-01', 'RGBI': '2026-12-01'}
- latest_common_feature_date: 2026-09-18
- latest_data_age_calendar_days: 24
- trigger_conditions_all_true: False
- hypothesis_status: INSUFFICIENT
- state: NO_SIGNAL_STALE_OR_UNSYNCHRONIZED_INPUTS
- execution_status: BLOCKED_PROXY_ONLY_NOT_VERIFIED_MIX_FUTURES_PNL_OR_EXECUTABLE_SIGNAL

## Limitations
- IMOEX and RGBI are index proxies, not MIX/RGBI futures PnL.
- Adjusted MOEX stock prices do not reinvest cash dividends; five stocks are diagnostic only.
- No point-in-time IMOEX constituent weights or contribution attribution are available in this test.
- The -15% threshold is a fixed trailing return condition, not a percentile or drawdown-from-peak statistic.
- Q30 is a pre-registered engineering choice, not an empirically optimized threshold.
- Historical revisions/source corrections and exchange-session timestamp conventions are not reconstructed.
- A surviving proxy result cannot authorize a trade; actual MIX contract mapping/history, current quote, spread, liquidity, margin, multiplier, execution and Portfolio Agent compatibility remain mandatory.
- No post-result parameter changes or rescue variants are permitted.

## Reproducibility

- Runner: scripts\futures_psycho\experiments\09_run_hfp008_left_tail_exit_probability.py
- Human report: docs\futures_psycho\HFP008_LEFT_TAIL_EXIT_PROBABILITY_REPORT.md
- Machine output (local/gitignored): data\futures_psycho\hfp008_left_tail_exit_probability_results.json
- No network access, API keys, database mutation or additional user uploads.
