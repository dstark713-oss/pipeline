# DM-001 — Falsification review run

Run timestamp (UTC): 2026-11-30T19:43:09.278661+00:00

## Scope
- F1: future-price/outcome attrition by signal quintile and decile, period, and membership status at horizon end.
- F2: dependence on PIT TOP50 value-rank bands (top 10, ranks 11–25, ranks 26–50). No sector labeling or manual ticker classification.
- F5: inference sensitivity to longer HAC bandwidths and circular block-bootstrap lengths.
- F3 and F4 are deferred and are not part of this run.

## F1 — outcome coverage by signal quintile

| Formation | Horizon | Q1 coverage | Q5 coverage | Q5 − Q1 |
|---:|---:|---:|---:|---:|
| 20 | 5 | 99.298% | 99.201% | -0.097% |
| 20 | 20 | 97.415% | 97.335% | -0.080% |
| 20 | 60 | 92.931% | 93.625% | +0.694% |
| 60 | 5 | 99.438% | 99.462% | +0.024% |
| 60 | 20 | 97.750% | 97.899% | +0.148% |
| 60 | 60 | 93.743% | 93.929% | +0.185% |
| 120 | 5 | 99.494% | 99.470% | -0.024% |
| 120 | 20 | 97.913% | 97.932% | +0.018% |
| 120 | 60 | 94.121% | 93.762% | -0.360% |
| 240 | 5 | 99.494% | 99.401% | -0.094% |
| 240 | 20 | 97.925% | 97.687% | -0.239% |
| 240 | 60 | 94.081% | 93.464% | -0.617% |

The table is descriptive. Detailed period, signal-decile, source-row absence, invalid-close, and membership cross-tabs are in the machine outputs. Missing future outcomes are not imputed. Membership exit is not treated as proof of delisting or as the cause of missing prices.

## F2 — PIT selection strata (240-session formation / 60-session horizon)

| PIT VALUE rank band | Metric | Mean | q-value | Valid dates | Mean coverage |
|---|---|---:|---:|---:|---:|
| top_10 | rank_ic | 0.115128 | 0.02763 | 4321 | 93.97% |
| top_10 | signal_slope | 0.05363 | 0.0172 | 4321 | 93.97% |
| 11_25 | rank_ic | 0.115756 | 0.002755 | 3804 | 93.21% |
| 11_25 | signal_slope | 0.068424 | 0.003834 | 3804 | 93.21% |
| 26_50 | rank_ic | 0.0636013 | 0.0586 | 2691 | 91.45% |
| 26_50 | signal_slope | 0.035948 | 0.09919 | 2691 | 91.45% |

PIT rank bands are based only on trailing VALUE available in the membership snapshot. F2's 72-test secondary family is BH-adjusted jointly. Small/early cohorts and coverage differences remain relevant to interpretation.

## F5 — inference sensitivity

| HAC bandwidth | Tests | q < 0.05 |
|---:|---:|---:|
| 1x | 24 | 16 |
| 1.5x | 24 | 16 |
| 2x | 24 | 16 |

F5 bootstrap confidence intervals use the same calendar-date series with missing dates retained, 2,000 repetitions by default, and three predeclared block lengths (1.0x, 1.5x, 2.0x the base length). Detailed estimates and intervals are stored in the machine output. q-values are recalculated within each HAC bandwidth's 24-test family.

## Interpretation boundary

This run tests applicability and statistical inference only. It does not validate out-of-sample prediction, an alpha factor, a trading strategy, or net profitability. F3 remains deferred because no reliable historical PIT sector/capitalization source is specified; manual classification of historical tickers is explicitly excluded. F4 remains deferred because broad-period diagnostics have already been reviewed; rolling temporal analysis is conditional on a concrete unresolved question from F1/F2/F5.
