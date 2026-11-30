"""Entry point for the RC-001 Part 2 portfolio-application experiment."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import (
    DEFAULT_OUTPUT,
    DEFAULT_PANEL,
    DEFAULT_REPORTS,
    FORMATION_WINDOW,
    ROOT,
)
from .data import build_signal_table, load_panel
from .reporting import run_grid


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run RC-001 Part 2: volatility-filter application test."
    )
    parser.add_argument("--panel", default=DEFAULT_PANEL, type=Path)
    parser.add_argument(
        "--source-db",
        default=ROOT / "data/processed/moex_daily_adjusted.sqlite",
        type=Path,
    )
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT, type=Path)
    parser.add_argument("--reports-dir", default=DEFAULT_REPORTS, type=Path)
    return parser.parse_args()


def main():
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.reports_dir.mkdir(parents=True, exist_ok=True)

    returns, available, membership, past_rv = load_panel(
        args.panel, args.source_db
    )
    signals = build_signal_table(
        returns,
        available,
        membership,
        past_rv,
    )
    summary, daily = run_grid(returns, signals)

    summary.to_csv(args.output_dir / "portfolio_summary.csv", index=False)
    daily.to_csv(args.output_dir / "daily_portfolio_returns.csv", index=False)
    summary.to_csv(args.reports_dir / "portfolio_summary.csv", index=False)

    report = [
        "# RC-001 Part 2: Portfolio application",
        "",
        "Gross historical application diagnostic. This is not a forecast",
        "validation, optimized strategy, or live allocation recommendation.",
        "",
        "The experiment compares exclusion of the highest-RV 20/40/60/80%",
        "of the PIT TOP50 cross-section. Excluded capital is either left in",
        "zero-yield cash or redistributed equally among retained securities.",
        "Formation RV window: 60 sessions from full adjusted history, including warm-up. ",
        "Holding/rebalance horizons: 5/20/60.",
        "PIT membership gates formation eligibility only; full adjusted history ",
        "supplies RV and holding-period returns after PIT exit.",
        "Signal is formed after close t; holdings earn returns from t+1 to t+H.",
        "Weights remain fixed within each holding period.",
        "",
        "Cash yield, transaction costs, and slippage are excluded.",
        "Turnover is reported but not charged. A missing return for any held",
        "security invalidates that portfolio day; no filling or ex-post",
        "redistribution is performed. Path metrics are withheld if coverage",
        "is incomplete.",
        "",
        "## Results",
        "",
        summary.to_markdown(index=False),
        "",
        "## Interpretation boundary",
        "",
        "Historical CAGR, Sharpe, and drawdown are descriptive application",
        "outcomes. They do not establish forecasting skill, causal risk",
        "reduction, or deployable economic value. Compare cash and redistribution",
        "variants separately: they answer different questions about exposure",
        "reduction versus cross-sectional composition.",
    ]
    report_path = args.reports_dir / "RC001_PART2_REPORT.md"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    metadata = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "panel": str(args.panel),
        "source_database": str(args.source_db),
        "price_history_policy": "full_adjusted_daily_bars; PIT membership gates formation cross-section only",
        "formation_window": FORMATION_WINDOW,
        "holding_horizons": [5, 20, 60],
        "excluded_top_fractions": [0.2, 0.4, 0.6, 0.8],
        "capital_modes": ["cash", "redistribute"],
        "cash_daily_return": 0.0,
        "transaction_cost_bps": 0.0,
        "daily_missing_return_policy": "invalidate_portfolio_day",
        "formation_universe_policy": "PIT panel membership with full adjusted price history for RV",
        "holding_return_policy": "full adjusted price history regardless of subsequent PIT membership",
    }
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    print(f"RC-001 Part 2 finished. Report: {report_path}")


if __name__ == "__main__":
    main()
