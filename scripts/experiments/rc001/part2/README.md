# RC-001 Part 2

Portfolio-application diagnostic for the volatility-ranking regularity found in Part 1.

Run from repository root:

```bash
python -m scripts.experiments.rc001.part2.run
```

Optional paths:

```bash
python -m scripts.experiments.rc001.part2.run --panel data/processed/top50/top50_panel.parquet
```

## Experiment grid

- Past realized volatility: 60 adjacent market sessions ending at signal close, calculated from full adjusted history including 2004 warm-up.
- Universe: PIT TOP50 members at the signal date with a valid current adjusted close and valid 60-session RV from full adjusted history.
- Exclude the highest-RV 20%, 40%, 60%, or 80% of the cross-section.
- Holding/rebalance horizons: 5, 20, and 60 sessions.
- Baseline: equal-weight PIT TOP50 without filtering.
- Capital modes:
  - `cash`: retained securities keep their proportional share of original capital; excluded capital stays in zero-yield cash.
  - `redistribute`: retained securities are equal-weighted to 100% invested.
- Signal after close t; returns from t+1 through t+H are read from full adjusted history even if a holding exits TOP50; weights fixed within each holding period.
- Non-overlapping holding periods; signal and rank recomputed at each rebalance.
- Gross returns only: no commissions, slippage, or cash yield.

## Missingness and outputs

PIT membership is used only to define the formation-date cross-section. Full adjusted daily history supplies both the formation RV lookback and all holding-period returns, including dates after a security exits TOP50. No forward fill or gap bridging. If any held security lacks an adjacent-session return in the full source on a portfolio day, that day's portfolio return is invalid. Path metrics are reported only when the full simulated daily path is available; coverage remains visible otherwise.

Outputs:
- `data/interim/rc001_part2/portfolio_summary.csv`
- `data/interim/rc001_part2/daily_portfolio_returns.csv`
- `data/interim/rc001_part2/run_metadata.json`
- `docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md`

This experiment does not validate forecast skill, optimize a strategy, establish causal risk reduction, or produce a trading/allocation rule.


## Historical Part 2.1 diagnostic (pre-fix)

The earlier diagnostic compared the membership-limited panel with the full source and identified PIT-boundary missingness. Its report describes the old return-construction implementation; do not treat its incomplete-path metrics as current Part 2 results.

## Corrected run

Run from repository root:

```bash
python -m scripts.experiments.rc001.part2.run
```

The legacy `diagnose` command is retained only as a deprecated alias to this corrected runner.

Optional paths:

```bash
python -m scripts.experiments.rc001.part2.diagnose --panel data/processed/top50/top50_panel.parquet --source-db data/processed/moex_daily_adjusted.sqlite
```

The diagnostic reconciles scheduled signal dates, reports PIT panel members/available bars/valid RV names, and compares each missing held-security return with the full `adjusted_daily_bars` SQLite source. It separates valid source returns hidden by PIT membership boundaries from missing current/previous source bars, invalid prices, and panel/source inconsistencies.

Outputs:
- `data/interim/rc001_part2/diagnostics/signal_date_diagnostics.csv`
- `data/interim/rc001_part2/diagnostics/scheduled_rebalance_diagnostics.csv`
- `data/interim/rc001_part2/diagnostics/missing_held_security_returns.csv`
- `data/interim/rc001_part2/diagnostics/missingness_reason_summary.csv`
- `data/interim/rc001_part2/diagnostics/missingness_by_security.csv`
- `docs/research/hypothesis_research/results/rc001/RC001_PART2_DIAGNOSTIC_REPORT.md`

The full source database is required. The historical diagnostic CSVs/report describe the pre-fix implementation only; rerun Part 2 for current coverage and performance results.
