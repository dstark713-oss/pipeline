"""Entry point for the DM-002 Part 1 statistical experiment."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DEFAULT_DB, DEFAULT_MEMBERSHIP, DEFAULT_OUTPUT, DEFAULT_REPORTS, FUTURE_HORIZONS
from .data import build_future_returns, build_log_returns, load_membership, load_source_matrices
from .features import build_formation_features
from .reporting import build_summaries, write_report
from .statistics import daily_cross_section


def parse_args():
    parser = argparse.ArgumentParser(description="DM-002 Part 1: daily VALUE surprise and future relative returns.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--membership", type=Path, default=DEFAULT_MEMBERSHIP)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--reports-dir", type=Path, default=DEFAULT_REPORTS)
    return parser.parse_args()


def main():
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.reports_dir.mkdir(parents=True, exist_ok=True)
    membership = load_membership(args.membership)
    close, value, calendar, source_metadata = load_source_matrices(args.db, membership)
    returns = build_log_returns(close)
    features = build_formation_features(returns, value)
    membership_by_date = {date: group["secid"].tolist() for date, group in membership.groupby("tradedate", sort=True)}

    daily_frames, regression_frames = [], []
    for horizon in FUTURE_HORIZONS:
        future = build_future_returns(returns, horizon)
        daily_rows, regression_rows = [], []
        for date in calendar:
            if date not in membership_by_date:
                daily_rows.append({
                    "tradedate": date, "future_horizon": horizon,
                    "n_signal": 0, "n_future": 0, "coverage": np.nan,
                    "rank_ic": np.nan, "q5_q1": np.nan,
                })
                regression_rows.append({
                    "tradedate": date, "future_horizon": horizon,
                    "n_regression": 0, "regression_valid": False,
                    "regression_reason": "no_pit_membership",
                })
                continue
            metrics, regression = daily_cross_section(date, membership_by_date[date], features, future)
            metrics["future_horizon"] = horizon
            regression["future_horizon"] = horizon
            daily_rows.append(metrics)
            regression_rows.append(regression)
        daily_frames.append(pd.DataFrame(daily_rows))
        regression_frames.append(pd.DataFrame(regression_rows))

    daily = pd.concat(daily_frames, ignore_index=True)
    regressions = pd.concat(regression_frames, ignore_index=True)
    summary, period_summary = build_summaries(daily, regressions)
    daily.to_csv(args.output_dir / "daily_statistics.csv", index=False)
    regressions.to_csv(args.output_dir / "controlled_regressions.csv", index=False)
    summary.to_csv(args.reports_dir / "summary.csv", index=False)
    period_summary.to_csv(args.reports_dir / "period_summary.csv", index=False)

    metadata = {
        **source_metadata,
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "membership_path": str(args.membership),
        "future_horizons": list(FUTURE_HORIZONS),
        "activity_window": 60,
        "activity_min_valid_history": 40,
        "activity_transform": "log(VALUE)",
        "activity_scale": "1.4826 * rolling MAD of prior 60 sessions; current date excluded",
        "zero_mad_policy": "signal unavailable; no fallback",
        "future_return_policy": "sum adjacent log returns t+1 through t+H; full horizon required",
        "future_relative_return": "instrument forward log return minus matched PIT signal-cohort median",
        "controls": ["past relative returns 20/60/120/240", "RV60", "log mean VALUE60 prior to t"],
        "regression": "daily cross-sectional OLS; predictors standardized within date; intercept included",
        "hac_lags": {str(h): h - 1 for h in FUTURE_HORIZONS},
        "hac_min_valid_dates": 30,
        "multiple_testing": "BH separately across three horizons for each metric family",
        "no_model_or_portfolio": True,
    }
    (args.output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    report_path = args.reports_dir / "DM002_PART1_REPORT.md"
    write_report(report_path, summary, period_summary, metadata)
    print(f"DM-002 Part 1 finished. Report: {report_path}")


if __name__ == "__main__":
    main()
