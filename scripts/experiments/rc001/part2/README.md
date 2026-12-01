# RC-001 Part 2

Portfolio-application diagnostic for the historical-volatility ranking regularity found in Part 1.

Run from repository root:

    python -m scripts.experiments.rc001.part2.run

Run synthetic regression tests:

    python -m unittest discover -s scripts/experiments/rc001/part2/tests -v

## Experiment grid

- Formation RV: 60 adjacent-observation log-return sessions ending at signal close, calculated from full adjusted history including 2004 warm-up.
- Universe: PIT TOP50 members at signal date with a valid current adjusted close and valid 60-session RV.
- Exclude the highest-RV 20%, 40%, 60%, or 80% of the cross-section.
- Holding/rebalance horizons: 5, 20, and 60 sessions.
- Baseline: equal-weight PIT TOP50 without filtering.
- Cash variant: retained securities keep their proportional share of initial capital; excluded capital stays in zero-yield cash.
- Redistribution variant: retained securities are equal-weighted to 100% invested.
- Signal after close t; returns from t+1 through t+H.
- Holdings are quantities, not constant daily weights. Market values and portfolio weights drift with returns; target weights reset only at scheduled rebalances.
- If no valid signal exists on a scheduled rebalance date, previous holdings remain. Before the first signal, capital stays in cash.
- Full adjusted history supplies holding returns after PIT exit.

## Price marking and terminal events

- On a market session with no valid security bar, mark at the last valid adjusted close; daily marked return is zero.
- When trading resumes, capture the full price move from the last observed close.
- If the final valid bar is followed by at least 60 market sessions with no later valid bar before sample end, infer a terminal disappearance and mark the position to zero on the 60th missing session.
- A later resumed bar means the earlier gap was a trading pause, not a delisting.
- The 60-session disappearance rule is an explicit proxy because the adjusted price table does not provide an authoritative delisting-event feed. It can misclassify long unresolved suspensions and must be reviewed as a limitation.
- Stale-price exposure and inferred-delisting exposure are reported separately.

## Outputs

- data/interim/rc001_part2/portfolio_summary.csv
- data/interim/rc001_part2/daily_portfolio_returns.csv
- data/interim/rc001_part2/run_metadata.json
- data/interim/rc001_part2/delisting_events.csv
- docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md

Cash yield, costs and slippage remain excluded; turnover is diagnostic only. This experiment uses past realized volatility, not a predicted-volatility feature. It does not validate forecast skill or produce a live allocation rule.

## Historical Part 2.1 diagnostic (pre-fix)

The earlier Part 2.1 diagnostic and its CSVs describe the membership-limited implementation. They are retained for audit history only. Their coverage and missingness counts are not current evidence.
