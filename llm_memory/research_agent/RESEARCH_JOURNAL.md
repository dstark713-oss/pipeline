# Research Agent Journal

This is the Research Agent's own chronological research log. It is separate from the user's daily_report.txt, which must remain user-owned and unmodified.

## 2026-12-01 | RC-001 Part 2 design approved and modular implementation published

### User decision
The user approved implementation of a bounded portfolio-application diagnostic. The key question is the dose-response relationship: how portfolio outcomes change as 20%, 40%, 60%, or 80% of the highest-RV securities are excluded. The user also agreed to compare two treatments of the released capital: leave it in cash or redistribute it among retained securities. Holding horizons are 5, 20, and 60 sessions.

### Frozen design
- Formation RV window: 60 sessions.
- PIT TOP50 cross-section at signal close.
- Remove the highest-RV 20/40/60/80%, using ceiling to convert fractions to security counts.
- Equal-weight unfiltered TOP50 baseline, separately for each horizon.
- Signal after close t; earn adjacent-session returns t+1 through t+H; weights remain fixed during each non-overlapping holding period.
- Recompute the cross-sectional ranks at each rebalance date.
- Cash variant: retained securities keep their proportional share of initial capital; excluded capital remains in zero-yield cash.
- Redistribution variant: retained securities are equal-weighted to 100% invested.
- Horizons/rebalance intervals: 5/20/60 sessions.
- Report CAGR, MDD, annualized volatility, Sharpe (zero risk-free rate), Calmar, average cash/invested weight, turnover and valid-day coverage.
- Gross historical diagnostic only: no cash yield, fees, or slippage; turnover is reported but not charged.
- No stop losses, ML, tuning, optimization, or live allocation rule.

### Implementation
Published modular package:
- `scripts/experiments/rc001/part2/config.py`
- `data.py`: panel loading, adjacent returns, rolling RV and PIT cross-sectional ranks.
- `portfolio.py`: fixed-weight, non-overlapping holding-period simulation and turnover.
- `metrics.py`: path metrics and completeness guard.
- `reporting.py`: predeclared experiment grid.
- `run.py`: CLI/orchestration only.
- `README.md`: run instructions and experiment contract.

Design: `docs/research/hypothesis_research/designs/RC001_PART2_DESIGN.md`.

### Methodological safeguards
- Log returns are used for realized-volatility estimation; portfolio aggregation converts them to simple returns before weighting.
- No forward fill, gap bridging, or ex-post renormalization.
- If any held security lacks a valid adjacent-session return, that portfolio day is marked invalid. Path-dependent metrics are withheld unless the full simulated path is available.
- Turnover includes the cash allocation; initial deployment is recorded as turnover.
- Cash return is zero and transaction costs are excluded, so results are gross diagnostics with an explicit opportunity-cost limitation.
- Cash and redistribution variants answer different questions and must be interpreted separately.
- The exclusion grid is a dose-response exploration, not a threshold-selection procedure.

### Execution status
Code and design are published. The agent has not executed the experiment against the user's local Parquet panel. User execution and result review are pending. No empirical Part 2 result or strategy conclusion is claimed.


## 2026-12-01 | RC-001 Part 2.1 diagnostic implementation

The Part 2 output showed incomplete return paths in every variant and fewer actual rebalances than scheduled. The user approved a bounded missingness diagnostic.

Source inspection of `scripts/dataset/05_build_top50_panel.py` found that `top50_panel.parquet` is built by joining PIT membership to daily bars. Rows for securities outside TOP50 are absent. Part 2 currently derives returns from this membership-limited panel, so a held security can disappear from the return matrix after exiting TOP50 despite continuing to trade. This is a plausible panel-boundary artifact, not yet a quantified explanation.

The new diagnostic compares missing held-security returns with the full `adjusted_daily_bars` SQLite source, using the same TQBR/EQBR filtering and adjusted-price selection priority as the panel builder. It also reconciles scheduled signal dates, panel member counts, available bars, valid RV names, and security-level causes.

- Design: `docs/research/hypothesis_research/designs/RC001_PART2_DIAGNOSTIC_DESIGN.md`
- Code: `scripts/experiments/rc001/part2/diagnostics.py`, `diagnose.py`
- User-run outputs: `data/interim/rc001_part2/diagnostics/`
- Human report: `docs/research/hypothesis_research/results/rc001/RC001_PART2_DIAGNOSTIC_REPORT.md`

The agent inspected source and implemented the diagnostic but did not run it against the user's local SQLite database. Empirical cause counts remain pending user execution.


## 2026-12-01 | RC-001 Part 2 source-contract correction

The pre-fix Part 2 used the PIT-membership-limited panel to calculate both formation RV and holding-period returns. This caused two forms of truncation: securities did not have their full pre-membership history available for the 60-session RV lookback, and held securities became unavailable after exiting TOP50 even when they continued trading.

Corrected implementation:
- `data.py` now reads PIT eligibility from `top50_panel.parquet`, but reads adjusted prices from the full `adjusted_daily_bars` SQLite table.
- Price selection mirrors the TOP50 builder: prefer a fully valid adjusted OHLC row, then TQBR, then EQBR.
- The 2004 warm-up history is used to calculate the 60-session RV before the first eligible 2005 signal.
- At each signal date, only PIT TOP50 members with a valid current price and full-history 60-session RV enter the cross-section.
- Holding-period returns use full adjusted history regardless of subsequent PIT membership.
- The portfolio simulation remains on the panel-period market calendar; no forward fill, gap bridging, or ex-post weight redistribution is introduced.
- `run.py` now requires the source SQLite database and records the source/eligibility policies in run metadata.
- `diagnose.py` is now a deprecated alias to the corrected Part 2 runner; the old Part 2.1 diagnostic report is explicitly historical/pre-fix.

The previous Part 2 portfolio metrics and missingness report are not current evidence and must not be interpreted as corrected results. The actual full-data run has not been executed in this environment because the local adjusted SQLite database is not available here. Next action is user execution of the corrected run, followed by review of pushed report, summary, daily returns, and metadata.


## 2026-12-02 | RC-001 Part 2 price marking and portfolio-path correction

The user directed that Part 2 be fixed before moving to forecast research. Source review identified that the strict missing-return rule discarded portfolio days for ordinary trading pauses. The prior simulator also treated target weights as constant every day, despite the design saying holdings were fixed inside each holding period.

Corrected implementation:
- No valid daily bar: carry the last valid adjusted close for valuation; marked return is zero.
- Resumed trading: calculate the full price change from the last observed close.
- Terminal disappearance proxy: if the final valid bar is followed by at least 60 market sessions with no later valid bar before sample end, mark the position to zero on the 60th missing session. This is not an authoritative MOEX delisting feed and can misclassify long unresolved suspensions.
- Missing rebalance signal: retain existing positions; remain in cash before the first valid signal.
- Portfolio simulation now tracks position market values/quantities. Weights drift with returns inside a holding period and reset only at scheduled rebalances.
- Turnover is calculated against actual pre-rebalance weights, including cash.
- Daily output records stale-price and inferred-delisting exposure.
- Added synthetic tests for pause/resumption, zero-recovery terminal disappearance, buy-and-hold weight drift, and missing-signal position retention.

The assistant inspected and changed repository code but did not run the experiment against the user's local SQLite/Parquet data. The user must run the updated Part 2 and push the generated report, summary, daily returns, and metadata before empirical interpretation.
