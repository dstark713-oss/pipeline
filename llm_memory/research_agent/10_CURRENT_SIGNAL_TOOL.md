# Current Signal Tool Checkpoint

Last updated: 2026-12-06

## User-approved objective

Provide one-click generation of current RS 240/60 TOP10 and Ridge Target B/H20 TOP10, plus a degradation monitor. The user explicitly wants to open scripts/tools/01_rs_ru_stocks/run.py in the IDE and click Run, without entering console commands. A fresh human-readable report must be written to docs/tools/rs_ru_stocks/latest.md.

## Implementation on main

- scripts/tools/01_rs_ru_stocks/run.py — IDE launcher; changes working directory to repository root and takes no CLI arguments.
- scripts/tools/01_rs_ru_stocks/orchestrator.py — orchestration, Markdown report, JSON package and run history.
- scripts/tools/01_rs_ru_stocks/signals.py — current RS and Ridge TOP10.
- scripts/tools/01_rs_ru_stocks/degradation.py — data/coverage/training/performance monitoring.
- scripts/tools/01_rs_ru_stocks/tests/test_core.py — pure-logic tests.
- docs/tools/rs_ru_stocks/README.md — run instructions, outputs, statuses and guardrails.

## Current signal logic

1. Read the existing PIT TOP50 panel and adjusted SQLite source read-only.
2. Require the latest panel date to equal the latest adjusted TQBR/EQBR database date. A mismatch stops the run instead of generating stale signals.
3. Rebuild the already approved ten-feature matrix with the existing Stage 2 feature builder.
4. RS 240/60 uses the frozen reference_rs_240_60_rank feature.
5. Rebuild Target B/H20 labels from the adjusted-price source.
6. Refit the exact Stage 4 Ridge estimator via the shared model factory (StandardScaler + Ridge(alpha=1000)) on complete-case rows whose forward H20 endpoint is strictly earlier than the signal date.
7. Score the latest complete-case PIT TOP50 cohort and independently select the ten highest RS and Ridge scores.

The current Ridge fit uses all matured history available as of the signal date, including periods previously used for historical evaluation. That is valid for a current deployment fit, but it is not an independent validation sample. No future labels are used.

## Degradation monitor

- Hard data freshness check: panel date must match latest adjusted DB date.
- RS and Ridge coverage warning below 80% of the current PIT cohort.
- Ridge hard minimum 100 training rows; warning below 1,000.
- Ridge prediction cross-section with effectively zero dispersion is blocked.
- Historical OOS monitor compares paired Target B/H20 Ridge combined-model and frozen RS 240/60 Top-10 lift on wf1–wf4. It reports 63/126/252-date windows.
- Ridge monitor is degraded if its mean lift is no better than RS in both 63- and 126-date windows, or the latest OOS observation is older than 365 calendar days. Missing OOS metrics also degrade monitoring availability.
- If one source is blocked, the other remains independently available. Overall BLOCKED means both sources are blocked; one blocked source makes the overall status DEGRADED.
- No automatic fallback, score blending, position sizing, portfolio construction, order execution, or data refresh.

The OOS monitor is retrospective and not a live expected-return estimate. Existing Stage 4 OOS predictions may end well before the current data date; expect a stale-monitor warning until a newer valid OOS evaluation exists. This warning does not automatically remove the Ridge TOP10 list.

## Outputs

- Human-readable: docs/tools/rs_ru_stocks/latest.md (overwritten on successful run).
- Latest machine package: data/output/rs_ru_stocks/latest.json.
- Machine history: data/output/rs_ru_stocks/history/.
- data/ is gitignored. The generated JSON/history must remain local. The Markdown report is in docs/ and can be reviewed/committed separately if desired.

## Validation status

Code is committed and inspected. The assistant has not executed local tests or a full-data run because the local Parquet/SQLite data and project runtime are not available in this session. Runtime validation remains pending user execution.

Next action: pull main, run the unit tests, then click Run on scripts/tools/01_rs_ru_stocks/run.py. Review the generated report and any exception output before treating the tool as operational.


## 2026-12-06 fix — stale OOS evidence no longer degrades current Ridge

The first user run exposed a status-coupling bug: the Stage 4 OOS artifact ended at 2024-10-10, and its 786-day age incorrectly changed the current Ridge signal status to DEGRADED despite a successful current refit and fresh matured labels through 2026-12-04.

Fixed on main in commit 38ec436f83547d3852fed666cf7173e3967becbc:
- Current Ridge health and historical OOS evidence freshness are now separate statuses.
- Historical OOS uses HEALTHY / DEGRADED / STALE / UNAVAILABLE.
- STALE (>365 calendar days) and UNAVAILABLE no longer downgrade a successfully generated current Ridge signal.
- A sufficiently recent OOS comparison that underperforms the frozen RS comparator in both trailing 63- and 126-date windows still marks Ridge DEGRADED.
- Report now prints a separate historical OOS monitor status.
- Added regression tests for stale OOS not degrading current Ridge and recent OOS underperformance still degrading it.

The user's current signal output must be regenerated by clicking run.py. Assistant has not executed the tests or the full local data run; do not claim runtime validation.