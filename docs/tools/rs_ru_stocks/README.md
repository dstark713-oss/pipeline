# RS 240/60 + Ridge H20: current signal tool

## Purpose

Generate the latest point-in-time RS 240/60 TOP10 and Ridge Target B / H20 TOP10, run source-specific degradation checks, and write a human-readable report.

This is a research signal generator. It does not create portfolio weights, submit orders, or decide position sizing.

## One-click launch

Open this file in the IDE and click **Run**:

    scripts/tools/01_rs_ru_stocks/run.py

No command-line arguments are required. The launcher changes the working directory to the repository root, so it can be started from the IDE regardless of the IDE's current working directory.

The selected Python interpreter must have the project's dependencies installed.

## What happens

1. Read the existing PIT TOP50 panel and adjusted SQLite database in read-only mode.
2. Require the latest PIT panel date to match the latest TQBR/EQBR adjusted database date. If the panel is stale, stop instead of publishing a signal on an outdated universe.
3. Rebuild the approved ten-feature matrix from the current adjusted-price history.
4. Calculate RS 240/60 using the frozen feature definition already used by Stage 4.
5. Rebuild Target B / H20 labels from the current adjusted data.
6. Refit the approved StandardScaler + Ridge(alpha=1000) model on all complete-case labels whose H20 endpoint is strictly before the current signal date.
7. Score the latest formation-date PIT TOP50 cohort and select the ten highest predictions.
8. Run source-specific checks and the historical OOS degradation monitor.
9. Write the report and machine-readable output.

## Outputs

- Human-readable report: docs/tools/rs_ru_stocks/latest.md (overwritten on each successful run).
- Latest machine-readable package: data/output/rs_ru_stocks/latest.json.
- Run history: data/output/rs_ru_stocks/history/.

Generated JSON and history remain local and must not be committed. The Markdown report is deliberately written under docs/tools/rs_ru_stocks/ so it can be inspected and committed when desired.

## Degradation statuses

- HEALTHY: required data and signal checks passed.
- DEGRADED: signal is available but a warning threshold or historical OOS check is not healthy.
- BLOCKED: the source cannot provide a valid current signal.
- UNAVAILABLE: a monitoring input is absent or insufficient to evaluate.

RS and Ridge statuses are independent. A Ridge failure does not disable a healthy RS signal. If only one source is blocked, the overall tool status is DEGRADED; overall BLOCKED means both sources are blocked. There is no automatic fallback, score blending, or position sizing.

Current warning guardrails:
- Feature-complete coverage below 80% of the current PIT cohort.
- Ridge training sample below 1,000 rows (hard minimum for fitting remains 100 rows).
- Ridge prediction cross-section with effectively zero dispersion is BLOCKED.
- Historical OOS monitor is DEGRADED when Ridge's mean lift is no better than RS in both trailing 63- and 126-date windows, or when the latest OOS observation is more than 365 calendar days old.
- Missing historical OOS metrics do not suppress a generated Ridge list, but they mark its monitoring status DEGRADED.

The historical performance monitor compares Ridge and frozen RS Top-10 lift over the PIT cohort on paired Stage 4 OOS dates (wf1–wf4), for trailing 63/126/252-date windows. This is a historical warning, not a live expected-return estimate and not an automatic trade veto.

## Important limits

- Ridge is refit on each run. Its model version fingerprints the actual training feature/label values, signal date, and frozen model configuration; no binary artifact is persisted.
- Labels are rebuilt from adjusted prices. A training row is eligible only when its forward H20 endpoint is strictly earlier than the signal date.
- RS and Ridge use the same complete-case candidate cohort so the lists are directly comparable.
- Adjusted prices do not include reinvested cash dividends.
- A successful run confirms data and signal construction, not profitability or suitability for a live portfolio.
- This tool does not refresh source data. Run the existing dataset refresh process first when the latest session is absent from the panel/database.
