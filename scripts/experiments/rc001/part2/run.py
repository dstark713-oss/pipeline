"""Entry point for the RC-001 Part 2 portfolio-application experiment."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import (
    DEFAULT_OUTPUT, DEFAULT_PANEL, DEFAULT_REPORTS,
    DELISTING_GRACE_SESSIONS, EXCLUDED_TOP_FRACTIONS,
    FORMATION_WINDOW, HOLDING_HORIZONS, ROOT,
)
from .data import build_delisting_event_table, build_signal_table, load_panel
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

    returns, available, membership, past_rv, stale, delisted = load_panel(
        args.panel, args.source_db
    )
    signals = build_signal_table(returns, available, membership, past_rv)
    delisting_events = build_delisting_event_table(available, delisted)
    summary, daily = run_grid(
        returns, signals, available=available, delisted=delisted
    )

    summary.to_csv(args.output_dir / "portfolio_summary.csv", index=False)
    daily.to_csv(args.output_dir / "daily_portfolio_returns.csv", index=False)
    summary.to_csv(args.reports_dir / "portfolio_summary.csv", index=False)
    delisting_events.to_csv(args.output_dir / "delisting_events.csv", index=False)

    report = [
        "# RC-001 Part 2: Portfolio application",
        "",
        "Gross historical application diagnostic. This is not forecast validation,",
        "an optimized strategy, or a live allocation recommendation.",
        "",
        "Past-RV filter: exclude the highest 20/40/60/80% of PIT TOP50 names.",
        f"Formation RV window: {FORMATION_WINDOW} sessions.",
        f"Holding/rebalance horizons: {', '.join(map(str, HOLDING_HORIZONS))}.",
        "Signal after close t; returns accrue t+1 through t+H; position quantities stay fixed and weights drift between rebalances.",
        "PIT membership gates formation eligibility only; full adjusted history",
        "supplies RV and holding-period prices after PIT exit.",
        "",
        "Price and event assumptions:",
        "- No valid bar: mark at the last available adjusted close (daily return 0).",
        "- Resumption: capture the full move from the last observed close.",
        f"- No later valid bar for at least {DELISTING_GRACE_SESSIONS} market sessions:",
        "  infer terminal delisting and mark the position to zero on the grace boundary.",
        "- A rebalance date without a new signal retains previous holdings.",
        "- Before the first valid signal, the portfolio remains in cash.",
        "",
        "Cash yield, transaction costs and slippage are excluded.",
        f"Inferred terminal events: {len(delisting_events)}. Event rows are saved in delisting_events.csv.",
        "Stale-price and inferred-delisting exposures are reported separately. Delisting is a",
        "reproducible proxy, not an official corporate-event classification.",
        "",
        "## Results",
        "",
        summary.to_markdown(index=False),
        "",
        "## Interpretation boundary",
        "",
        "These are descriptive outcomes of a historical past-RV filter. They do",
        "not establish forecasting skill, causal risk reduction or deployable",
        "economic value. Predicted volatility is not used in this experiment.",
    ]
    report_path = args.reports_dir / "RC001_PART2_REPORT.md"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    metadata = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "panel": str(args.panel),
        "source_database": str(args.source_db),
        "formation_window": FORMATION_WINDOW,
        "holding_horizons": list(HOLDING_HORIZONS),
        "excluded_top_fractions": list(EXCLUDED_TOP_FRACTIONS),
        "capital_modes": ["cash", "redistribute"],
        "cash_daily_return": 0.0,
        "transaction_cost_bps": 0.0,
        "daily_missing_price_policy": "carry_last_valid_adjusted_close; resumed bar captures cumulative price move",
        "delisting_policy": {
            "type": "inferred_terminal_disappearance_zero_recovery",
            "grace_market_sessions": DELISTING_GRACE_SESSIONS,
            "event_timing": "grace boundary after last valid bar, if no later valid bar exists in sample",
        },
        "missing_signal_policy": "retain_previous_weights; remain_in_cash_before_first_signal",
        "inferred_delisting_event_count": int(len(delisting_events)),
        "formation_universe_policy": "PIT membership with full adjusted price history",
        "holding_return_policy": "full adjusted history regardless of subsequent PIT membership",
    }
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(f"RC-001 Part 2 finished. Report: {report_path}")


if __name__ == "__main__":
    main()
