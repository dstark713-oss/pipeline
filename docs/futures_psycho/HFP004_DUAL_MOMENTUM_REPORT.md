# H-FP-004 Dual Momentum: spot-proxy TEST + SIGNAL

- Generated UTC: 2026-12-22T18:32:08.659777+00:00
- OOS start: 2018-01-17
- Instruments: 67
- Panel date range: 1990-01-02 .. 2026-12-22
- Confirmatory cost: 10 bps round trip
- Cost stress: 10, 20, 30, 40, 50 bps round trip
- Horizons: 1, 5 observations

> Proxy research only. This report does not establish FORTS futures performance or an executable trade.

## Frozen rule

At each observation, calculate 20-observation log momentum. Keep instruments with absolute momentum strictly above 0; rank those passers by the same 20-observation momentum; hold up to TOP3 LONG. If fewer than three pass, only available passers are held and unused weight remains cash. No SHORT positions.

## Confirmatory results at 10 bps round trip

| Horizon | Status | IC mean | IC lower 95% | IC Holm p | Cohorts | Dual mean | Dual Sharpe | Dual Calmar | vs pure RS LB / Holm p | vs EW LB / Holm p | vs cash LB / Holm p |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | KILLED | -0.00971 | -0.01900 | 1.00000 | 2163 | -0.00016 | -0.09222 | -0.08496 | -0.00003 / 1.00000 | -0.00006 / 0.39890 | -0.00094 / 1.00000 |
| 5 | KILLED | -0.00551 | -0.01932 | 1.00000 | 435 | 0.00202 | 0.24954 | 0.06344 | -0.00007 / 1.00000 | -0.00194 / 1.00000 | -0.00185 / 0.99975 |

## Portfolio risk and turnover at 10 bps

| H | MDD | Volatility | VaR 5% | CVaR 5% | Worst cohort | Avg positions | Round-trip turnover |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | -0.75766 | 0.28460 | -0.03204 | -0.04724 | -0.12551 | 2.98012 | 1.98675 |
| 5 | -0.51342 | 0.27183 | -0.06218 | -0.09083 | -0.14116 | 2.98161 | 1.98774 |

## Cost sensitivity

| H | RT bps | Dual mean | Dual Sharpe | Dual Calmar | Dual CVaR 5% | Dual RT turnover | Pure RS mean | Equal-weight mean |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | -0.00016 | -0.09222 | -0.08496 | -0.04724 | 1.98675 | -0.00017 | -0.00077 |
| 1 | 20 | -0.00115 | -0.67556 | -0.21777 | -0.04824 | 1.98675 | -0.00117 | -0.00177 |
| 1 | 30 | -0.00214 | -1.25891 | -0.33089 | -0.04924 | 1.98675 | -0.00217 | -0.00277 |
| 1 | 40 | -0.00314 | -1.84225 | -0.43228 | -0.05024 | 1.98675 | -0.00317 | -0.00377 |
| 1 | 50 | -0.00413 | -2.42557 | -0.51926 | -0.05124 | 1.98675 | -0.00417 | -0.00477 |
| 5 | 10 | 0.00202 | 0.24954 | 0.06344 | -0.09083 | 1.98774 | 0.00202 | 0.00074 |
| 5 | 20 | 0.00102 | 0.12669 | -0.00239 | -0.09183 | 1.98774 | 0.00102 | -0.00026 |
| 5 | 30 | 0.00003 | 0.00384 | -0.05538 | -0.09283 | 1.98774 | 0.00002 | -0.00126 |
| 5 | 40 | -0.00096 | -0.11901 | -0.09647 | -0.09383 | 1.98774 | -0.00098 | -0.00226 |
| 5 | 50 | -0.00196 | -0.24186 | -0.12915 | -0.09483 | 1.98774 | -0.00198 | -0.00326 |

## Current proxy candidates

- Panel signal date: 2026-12-22
- Execution status: NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED
- Surviving horizons: []
- Entry trigger: At the latest completed panel observation: 20-observation log momentum > 0 and rank within the top 3 among all eligible passers.
- Holding/exit: Exit at the close after the selected horizon (1 or 5 observations); no discretionary extension or unregistered stop is part of this hypothesis.
- Invalidation: No new entry when absolute momentum is <= 0 or the instrument is outside TOP3; operationally blocked when a current FORTS contract and executable quote cannot be verified.
No current candidates are emitted.

## Limitations
- Historical prices are spot/underlying proxies, not actual FORTS futures prices or roll-adjusted futures returns.
- Current FORTS stock contract identifiers are informational only; no live futures quote, bid/ask, multiplier, margin or executable entry is verified.
- Macro proxy-to-FORTS contract mappings are not verified by this experiment.
- Current FORTS listing membership is used as a frozen eligibility proxy; historical point-in-time membership is not reconstructed.
- Holding horizons count each instrument's own observed rows, not a certified common FORTS session calendar.
- The primary confirmatory cost is 10 bps round trip; 20-50 bps are pre-registered stress scenarios, not additional hypothesis searches.
