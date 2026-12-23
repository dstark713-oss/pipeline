# H-FP-005 — Breadth-confirmed recovery

- Generated UTC: 2026-12-23T17:45:25.856337+00:00
- Verdict: **KILLED**

## Decision
H-FP-005 did not pass all frozen OOS economic gates. No signal and no trade.

## Frozen specification
- PIT TOP50 membership by prior 60-session turnover.
- Breadth = advancers / (advancers + decliners); unchanged constituents excluded.
- Minimum valid constituents: 30; missing/non-consecutive returns excluded, never forward-filled.
- Trigger: breadth above its trailing 252-valid-session 75th percentile on two consecutive sessions.
- Threshold is shifted one session and excludes the evaluated date.
- Entry: next common IMOEX session close after confirmation; H1–H5 measured from entry close.
- Five-session cooldown prevents overlapping H5 cohorts.
- OOS: final 30% of common sessions; primary round-trip cost 20 bps; sensitivity 10/20/30/50 bps.
- Moving-block bootstrap: 10,000 replicates, block length 5; Holm FWER 5% over 10 comparisons.
- Survival requires positive net return and lower 95% bound, plus positive excess over unconditional index holding with lower bound >0 and Holm p <= 0.05 at every horizon.

## Data sources
### panel
- path: data\processed\top50\top50_panel.parquet
- rows: 199255
- tickers: 206
- sessions: 5510
- from: 2005-01-11
- through: 2026-12-23
### index_proxy
- path: data\gm_dataset\global_macro.sqlite
- table: candles
- instrument_id: IMOEX
- timeframe: 1d
- rows: 7277
- continuity_segments: 56
- from: 1997-09-22
- through: 2026-12-22
- boundary: Raw daily IMOEX index close after approved OHLC/partial/weekend filters; not MIX futures returns.

## Breadth diagnostics
- Breadth sessions: 5510
- Valid breadth sessions: 3285
- Trigger sessions: 172

## Test results
| Horizon | Events | Gross mean | Net mean | Net L95 | Net Holm p | Unconditional mean | Excess mean | Excess L95 | Excess Holm p |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H1 | 50 | 0.000405 | -0.001595 | -0.004864 | 1.000000 | 0.000026 | -0.001622 | -0.004863 | 1.000000 |
| H2 | 50 | 0.000267 | -0.001733 | -0.007023 | 1.000000 | 0.000016 | -0.001749 | -0.007149 | 1.000000 |
| H3 | 50 | -0.000815 | -0.002815 | -0.008855 | 1.000000 | 0.000037 | -0.002852 | -0.008745 | 1.000000 |
| H4 | 50 | 0.001509 | -0.000491 | -0.006154 | 1.000000 | 0.000083 | -0.000574 | -0.006329 | 1.000000 |
| H5 | 50 | 0.001985 | -0.000015 | -0.006805 | 1.000000 | 0.000105 | -0.000119 | -0.006707 | 1.000000 |

### Net mean cost sensitivity
- H1: 10 bps=-0.000595, 20 bps=-0.001595, 30 bps=-0.002595, 50 bps=-0.004595
- H2: 10 bps=-0.000733, 20 bps=-0.001733, 30 bps=-0.002733, 50 bps=-0.004733
- H3: 10 bps=-0.001815, 20 bps=-0.002815, 30 bps=-0.003815, 50 bps=-0.005815
- H4: 10 bps=0.000509, 20 bps=-0.000491, 30 bps=-0.001491, 50 bps=-0.003491
- H5: 10 bps=0.000985, 20 bps=-0.000015, 30 bps=-0.001015, 50 bps=-0.003015

### OOS event observations

| Trigger date | Entry date | Breadth | Threshold | Valid names | H1 | H2 | H3 | H4 | H5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020-07-03 | 2020-07-06 | 0.8000 | 0.6819 | 50 | -0.003517 | -0.006825 | -0.018606 | -0.012077 | -0.024122 |
| 2020-07-21 | 2020-07-22 | 0.7143 | 0.6891 | 49 | 0.006047 | 0.010044 | 0.017720 | 0.021449 | 0.029552 |
| 2020-09-14 | 2020-09-15 | 0.7200 | 0.6967 | 50 | -0.001869 | -0.002966 | -0.009659 | -0.039224 | -0.032182 |
| 2020-11-03 | 2020-11-05 | 0.8600 | 0.7005 | 50 | 0.011963 | 0.044160 | 0.047956 | 0.053694 | 0.057469 |
| 2020-11-16 | 2020-11-17 | 0.7600 | 0.7098 | 50 | 0.009324 | -0.001877 | -0.000387 | -0.001691 | 0.014291 |
| 2020-12-23 | 2020-12-24 | 0.7143 | 0.7036 | 50 | 0.002926 | 0.006818 | 0.011675 | 0.016108 | 0.035105 |
| 2021-01-05 | 2021-01-06 | 0.8400 | 0.7143 | 50 | 0.024856 | 0.033061 | 0.029848 | 0.029436 | 0.035544 |
| 2021-02-15 | 2021-02-16 | 0.8776 | 0.7098 | 49 | -0.016726 | -0.027205 | -0.010752 | -0.014002 | -0.017547 |
| 2021-05-05 | 2021-05-06 | 0.7551 | 0.6735 | 50 | 0.006675 | 0.009980 | -0.001700 | -0.001129 | -0.005710 |
| 2021-06-01 | 2021-06-02 | 0.8400 | 0.6735 | 50 | -0.003204 | -0.002685 | 0.001187 | -0.002685 | 0.006706 |
| 2021-07-29 | 2021-07-30 | 0.7000 | 0.6415 | 50 | 0.004380 | 0.005862 | 0.010351 | 0.016484 | 0.008956 |
| 2021-08-30 | 2021-08-31 | 0.7000 | 0.6415 | 50 | 0.013284 | 0.018324 | 0.021113 | 0.027888 | 0.023271 |
| 2021-09-13 | 2021-09-14 | 0.6800 | 0.6415 | 50 | 0.002424 | -0.002614 | -0.005062 | -0.021227 | -0.021012 |
| 2021-10-08 | 2021-10-11 | 0.7143 | 0.6458 | 50 | -0.003755 | -0.008400 | -0.004846 | -0.004217 | -0.007369 |
| 2021-12-16 | 2021-12-17 | 0.8400 | 0.6387 | 50 | -0.014562 | -0.008125 | 0.006306 | -0.005014 | -0.005519 |
| 2022-01-03 | 2022-01-04 | 0.8571 | 0.6341 | 49 | -0.015087 | -0.031031 | -0.034803 | -0.022770 | -0.011241 |
| 2022-01-12 | 2022-01-13 | 0.8200 | 0.6341 | 50 | -0.021158 | -0.031126 | -0.094099 | -0.064742 | -0.043190 |
| 2022-02-09 | 2022-02-10 | 0.9200 | 0.6387 | 50 | -0.029854 | -0.047700 | -0.015173 | -0.002558 | -0.039576 |
| 2023-05-29 | 2023-05-30 | 0.7400 | 0.6939 | 50 | 0.007000 | 0.008515 | 0.007681 | -0.001708 | -0.006484 |
| 2023-07-18 | 2023-07-19 | 0.7400 | 0.7021 | 50 | -0.008816 | -0.006757 | -0.002025 | 0.010848 | 0.009170 |
| 2023-08-18 | 2023-08-21 | 0.8980 | 0.7083 | 49 | 0.007745 | 0.001997 | -0.000815 | 0.005542 | 0.018723 |
| 2023-10-13 | 2023-10-16 | 0.7755 | 0.6954 | 49 | 0.003824 | 0.004461 | 0.006300 | 0.010662 | 0.008934 |
| 2023-12-18 | 2023-12-19 | 0.9592 | 0.6819 | 49 | 0.006817 | -0.003266 | 0.002899 | 0.004988 | 0.003593 |
| 2024-02-26 | 2024-02-27 | 0.9592 | 0.6597 | 49 | 0.005628 | 0.014899 | 0.017971 | 0.027348 | 0.028638 |
| 2024-07-19 | 2024-07-22 | 0.7500 | 0.6122 | 49 | 0.001147 | 0.009000 | 0.005564 | -0.010352 | -0.038879 |
| 2024-07-31 | 2024-08-01 | 0.6667 | 0.6122 | 48 | -0.012498 | -0.036438 | -0.035746 | -0.020694 | -0.028334 |
| 2024-08-13 | 2024-08-14 | 0.8776 | 0.6134 | 49 | -0.011494 | -0.014945 | -0.033252 | -0.035767 | -0.035864 |
| 2024-09-04 | 2024-09-05 | 1.0000 | 0.6122 | 50 | 0.000668 | 0.031107 | 0.018981 | 0.017703 | -0.002525 |
| 2024-09-16 | 2024-09-17 | 0.9800 | 0.6134 | 50 | -0.008042 | -0.005454 | 0.002996 | 0.016521 | 0.035299 |
| 2024-10-15 | 2024-10-16 | 0.8000 | 0.6178 | 50 | -0.007160 | -0.011338 | -0.005658 | -0.010156 | -0.017435 |
| 2024-11-06 | 2024-11-07 | 0.9000 | 0.6232 | 50 | 0.016327 | 0.035189 | 0.024578 | 0.027265 | 0.002542 |
| 2024-12-23 | 2024-12-24 | 0.7143 | 0.6751 | 49 | 0.015560 | 0.028098 | 0.024709 | 0.035567 | 0.071380 |
| 2024-12-30 | 2025-01-03 | 0.9796 | 0.6891 | 49 | -0.004327 | 0.004345 | -0.019579 | -0.001382 | 0.013297 |
| 2025-01-15 | 2025-01-16 | 0.8542 | 0.6939 | 49 | 0.011758 | 0.006272 | 0.008045 | 0.021066 | 0.005087 |
| 2025-02-12 | 2025-02-13 | 0.9583 | 0.7143 | 49 | -0.006851 | 0.031631 | 0.016149 | 0.019854 | 0.026707 |
| 2025-03-17 | 2025-03-18 | 0.9600 | 0.7347 | 50 | -0.008503 | -0.010545 | -0.020224 | -0.024200 | -0.028510 |
| 2025-04-17 | 2025-04-18 | 0.9400 | 0.7500 | 50 | 0.017297 | 0.028446 | 0.024527 | 0.024945 | 0.046426 |
| 2025-05-12 | 2025-05-13 | 0.9592 | 0.7894 | 49 | -0.003856 | -0.032526 | -0.032427 | -0.018021 | -0.038191 |
| 2025-05-28 | 2025-05-29 | 1.0000 | 0.8031 | 50 | 0.006723 | 0.007022 | 0.008584 | 0.009502 | 0.016609 |
| 2025-08-07 | 2025-08-08 | 0.9167 | 0.8031 | 50 | 0.013513 | 0.017968 | 0.016546 | 0.018023 | 0.029905 |
| 2025-11-19 | 2025-11-20 | 0.9796 | 0.7927 | 49 | 0.021580 | 0.010094 | 0.021930 | 0.015246 | -0.002640 |
| 2025-12-16 | 2025-12-17 | 0.8750 | 0.8000 | 50 | -0.002413 | -0.006030 | -0.015853 | -0.012447 | -0.014389 |
| 2026-01-16 | 2026-01-19 | 0.7959 | 0.7927 | 50 | -0.004429 | 0.007374 | 0.006461 | 0.009832 | 0.006508 |
| 2026-05-12 | 2026-05-13 | 0.8367 | 0.7036 | 49 | -0.013315 | -0.022592 | -0.009834 | -0.011593 | -0.020188 |
| 2026-06-02 | 2026-06-03 | 0.8800 | 0.6954 | 50 | -0.008246 | -0.015496 | -0.032179 | -0.030207 | -0.030934 |
| 2026-06-29 | 2026-06-30 | 1.0000 | 0.6751 | 49 | -0.001533 | -0.039218 | -0.044848 | -0.065588 | -0.067185 |
| 2026-07-21 | 2026-07-22 | 0.8333 | 0.6735 | 49 | 0.004148 | 0.013777 | 0.037830 | 0.025781 | 0.047310 |
| 2026-08-03 | 2026-08-04 | 0.9200 | 0.6891 | 50 | 0.014287 | 0.007337 | 0.005323 | 0.010616 | 0.024057 |
| 2026-09-03 | 2026-09-04 | 1.0000 | 0.6939 | 50 | 0.005432 | 0.009173 | 0.004708 | 0.024638 | 0.012261 |
| 2026-10-19 | 2026-10-20 | 0.8776 | 0.6954 | 49 | -0.009882 | -0.016422 | -0.001173 | 0.007916 | 0.020952 |

## Current signal
- as_of_date: 2026-12-22
- breadth: 0.86
- threshold_75pct: 0.689094387755102
- valid_constituents: 50
- advancers: 43
- decliners: 7
- trigger: False
- entry_rule: If the hypothesis survives and the two-session trigger is present, proxy entry is the next common IMOEX session close.
- invalidation: No entry if breadth is at/below its trailing threshold, fewer than 30 constituents have valid consecutive-session returns, or the two-consecutive-session condition is absent; an unentered trigger expires after the next session.
- candidate_mix_contracts_from_iss: [{'SECID': 'MXH7', 'SHORTNAME': 'MIX-3.27', 'LASTTRADEDATE': '2027-03-18', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXH8', 'SHORTNAME': 'MIX-3.28', 'LASTTRADEDATE': '2028-03-16', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXM7', 'SHORTNAME': 'MIX-6.27', 'LASTTRADEDATE': '2027-06-17', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXM8', 'SHORTNAME': 'MIX-6.28', 'LASTTRADEDATE': '2028-06-15', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXU7', 'SHORTNAME': 'MIX-9.27', 'LASTTRADEDATE': '2027-09-16', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXU8', 'SHORTNAME': 'MIX-9.28', 'LASTTRADEDATE': '2028-09-21', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXZ7', 'SHORTNAME': 'MIX-12.27', 'LASTTRADEDATE': '2027-12-16', 'SETTLEDATE': None, 'STATUS': None}, {'SECID': 'MXZ8', 'SHORTNAME': 'MIX-12.28', 'LASTTRADEDATE': '2028-12-21', 'SETTLEDATE': None, 'STATUS': None}]
- iss_error: None
- research_signal_state: NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED
- execution_status: BLOCKED_PROXY_ONLY_NO_VERIFIED_FUTURES_QUOTE_MARGIN_OR_LIQUIDITY

## Interpretation boundary
- Target is the filtered raw daily IMOEX index close, not actual MIX futures returns. This is transfer research only.
- The frozen trigger does not require a prior drawdown filter; it tests persistent broad participation, not a separately conditioned post-selloff rebound.
- ISS contract identifiers do not verify current quote, spread, liquidity, margin or executable price.
- Survival cannot authorize a trade; actual MIX futures validation and Portfolio Agent review remain required.
- Killed/insufficient results cannot be rescued by post-result parameter changes.

## Reproducibility
- Inputs are existing local outputs; no manual file upload is required.
- Machine-readable JSON is local and gitignored: data/futures_psycho/hfp005_breadth_recovery_results.json
- Script: scripts/futures_psycho/experiments/04_run_hfp005_breadth_recovery.py
