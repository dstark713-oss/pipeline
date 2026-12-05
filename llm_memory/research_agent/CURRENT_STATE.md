# Current Research State

**As of:** 2026-12-06

## Active operational object

One-click RS 240/60 + Ridge Target B/H20 signal generator:

- Launcher: `scripts/tools/01_rs_ru_stocks/run.py`
- Orchestrator: `scripts/tools/01_rs_ru_stocks/orchestrator.py`
- Signal construction: `scripts/tools/01_rs_ru_stocks/signals.py`
- Health monitor: `scripts/tools/01_rs_ru_stocks/degradation.py`
- Tests: `scripts/tools/01_rs_ru_stocks/tests/test_core.py`
- Human report: `docs/tools/rs_ru_stocks/latest.md`
- Tool documentation: `docs/tools/rs_ru_stocks/README.md`

The tool reads the current PIT panel and adjusted SQLite database, verifies date alignment, rebuilds the approved features and Target B/H20 labels, fits StandardScaler + Ridge(alpha=1000) using only labels matured before the signal date, and emits separate RS and Ridge TOP10 lists.

## Health-monitor correction

Commit `38ec436f83547d3852fed666cf7173e3967becbc` separated historical OOS evidence freshness from current signal health:
- OOS evidence older than 365 days is `STALE`, not a current-model failure.
- Stale or unavailable historical evidence does not by itself degrade a freshly refitted Ridge signal.
- Recent paired OOS underperformance in both 63- and 126-date windows can still degrade Ridge.
- Current-data, coverage, training-size and score-dispersion checks remain active.

Memory update commit before consolidation: `16fb994f1d5c5954844cb0577d3d56f6f90652dc`. Current branch head at consolidation start: `3e3be167effaa6c6b2c53681854909460a8f0f21`.

## Last published signal report

The latest committed report is for signal date **2026-12-05**:
- Overall status: HEALTHY.
- RS 240/60: HEALTHY.
- Ridge Target B/H20: HEALTHY.
- Historical OOS monitor: STALE (last OOS observation 2024-10-10, 786 calendar days old).
- Ridge training rows: 150,121; latest matured label: 2026-12-04.
- Current Ridge version: `ridge-b-h20-6519ecc426bd`.

The committed report shows the expected separation of current-signal health and stale historical OOS evidence. After the latest monitor correction, rerun the tool from the latest main to confirm the current local result. The Research Agent has inspected the report and committed code but has not independently run the local tests or full data pipeline.

## Frozen research status

- Supported selector candidate: Target B + Ridge H20 versus frozen RS 240/60.
- Direct Ridge portfolio test: user-run report reviewed; not a live strategy.
- Closed: DM-002, RV60 sizing as capital-efficiency improvement, Level 2 Breadth × Dispersion, panel-direction ML, Trend × Volatility Gate.
- No new research hypothesis has been approved after the Ridge portfolio test.
- Do not reopen closed branches through parameter tuning or proxy substitution.

## Approved next research program

On 2026-12-06 the user approved the following sequential priority:

1. **First:** quantitative macroeconomic model and multi-asset ensemble of trading opportunities. The objective is a framework that can assess several markets/instruments, not an IMOEX-only forecast. Intermarket dependencies are one possible mechanism among several, alongside trend, carry, volatility premia, structural dislocations, event response, seasonality and other economically motivated model families. The operational goal is a generated report of opportunities across instruments; do not prematurely freeze it as a binary signal format.
2. **Second:** a dedicated study of dynamic speculative constructions, only after the first program, not in parallel. Some speculative mechanisms may be tested as candidate hypotheses within the first program if they fit its common evaluation framework.
3. **Third / last:** broad global quantitative universe expansion. The first program may select a limited viable instrument set as research input, but broad universe construction remains deferred.

This is a priority decision, not an approved detailed design, dataset specification, instrument list or implementation task. The next design must define the minimum viable cross-market scope without turning it into a full-universe expansion. Do not start parallel programs.

## Next action

The user should pull the latest `main` and run `scripts/tools/01_rs_ru_stocks/run.py` in the IDE. Inspect `docs/tools/rs_ru_stocks/latest.md`. Expected statuses, assuming all other checks pass: RS HEALTHY, Ridge HEALTHY, historical OOS STALE, overall HEALTHY.

After runtime confirmation, discuss the next economically meaningful research question. Do not build additional workflow infrastructure merely to create process artifacts.
