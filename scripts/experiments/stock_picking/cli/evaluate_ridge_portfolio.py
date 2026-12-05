from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from ..config import ADJUSTED_DB_PATH, FEATURE_OUTPUT_DIR, PANEL_PATH, OUTPUT_DIR
from ..portfolio_test import (
    COST_BPS,
    load_execution_open_prices,
    render_portfolio_report,
    run_portfolio_test,
)


def parse_args():
    root = OUTPUT_DIR.parent
    parser = argparse.ArgumentParser(
        description="Direct OOS portfolio risk test for Target B + Ridge H20."
    )
    parser.add_argument(
        "--predictions",
        type=Path,
        default=root / "models" / "combined_model_predictions.parquet",
    )
    parser.add_argument(
        "--features",
        type=Path,
        default=FEATURE_OUTPUT_DIR / "level1_features.parquet",
    )
    parser.add_argument("--panel", type=Path, default=PANEL_PATH)
    parser.add_argument("--database", type=Path, default=ADJUSTED_DB_PATH)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=root / "portfolio_test",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path(__file__).resolve().parents[4]
        / "docs" / "research" / "models" / "results" / "stock_picking"
        / "RIDGE_H20_PORTFOLIO_TEST_REPORT.md",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    required = (args.predictions, args.features, args.panel, args.database)
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing existing Stage 1-4/source artifacts; no rebuild is performed: "
            + ", ".join(missing)
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)

    print("[1/4] Reading existing OOS predictions, features and PIT panel", flush=True)
    predictions = pd.read_parquet(args.predictions)
    features = pd.read_parquet(args.features)
    panel = pd.read_parquet(args.panel, columns=["tradedate", "secid"])
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()

    tickers = sorted(panel["secid"].dropna().unique().tolist())
    print(f"Prediction rows={len(predictions):,}; PIT securities={len(tickers):,}", flush=True)

    print("[2/4] Loading adjusted-open execution prices read-only", flush=True)
    open_prices, calendar = load_execution_open_prices(args.database, tickers)
    print(
        f"Source calendar={len(calendar):,}; price matrix={open_prices.shape[0]:,} x "
        f"{open_prices.shape[1]:,}",
        flush=True,
    )

    print("[3/4] Simulating frozen 20-session overlapping vintages", flush=True)
    metrics, daily_paths, metadata = run_portfolio_test(
        predictions, features, panel, open_prices, calendar, cost_bps=COST_BPS
    )
    report = render_portfolio_report(metrics, metadata, cost_bps=COST_BPS)

    metrics_path = args.output_dir / "portfolio_metrics.csv"
    paths_path = args.output_dir / "daily_portfolio_paths.parquet"
    metadata_path = args.output_dir / "run_metadata.json"
    metrics.to_csv(metrics_path, index=False)
    daily_paths.to_parquet(paths_path, index=False, compression="zstd")
    metadata.update({
        "predictions_path": str(args.predictions),
        "features_path": str(args.features),
        "panel_path": str(args.panel),
        "database_path": str(args.database),
        "output_paths": [str(metrics_path), str(paths_path), str(metadata_path)],
    })
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    args.report.write_text(report, encoding="utf-8")

    print("[4/4] Portfolio risk test completed", flush=True)
    print(metrics.loc[
        metrics["strategy"].eq("ridge_top10"),
        ["cost_bps_per_side", "total_return", "cagr", "max_drawdown",
         "worst_20_session_return", "worst_60_session_return", "annualized_turnover"],
    ].to_string(index=False), flush=True)
    print(f"Report: {args.report}", flush=True)
    print(f"Machine outputs: {args.output_dir}", flush=True)


if __name__ == "__main__":
    main()
