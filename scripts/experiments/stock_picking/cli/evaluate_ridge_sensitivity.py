from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ..config import ADJUSTED_DB_PATH, FEATURE_OUTPUT_DIR, PANEL_PATH, OUTPUT_DIR
from ..portfolio_test import load_execution_open_prices
from ..ridge_sensitivity import (
    REFERENCE_COST_BPS_PER_SIDE,
    run_ridge_sensitivity,
)


def _markdown_table(frame: pd.DataFrame, columns: list[str]) -> str:
    view = frame[columns].copy()
    headers = list(view.columns)
    rows = []
    for values in view.itertuples(index=False, name=None):
        rows.append([
            "" if pd.isna(value)
            else f"{value:.4f}" if isinstance(value, (float,)) else str(value)
            for value in values
        ])
    widths = [
        max(len(str(headers[i])), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]
    head = "| " + " | ".join(str(value).ljust(widths[i]) for i, value in enumerate(headers)) + " |"
    rule = "| " + " | ".join("-" * width for width in widths) + " |"
    body = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |"
        for row in rows
    ]
    return "\n".join([head, rule, *body])


def render_report(metrics: pd.DataFrame, metadata: dict) -> str:
    columns = [
        "top_n", "exposure_fraction", "is_baseline", "cagr",
        "annualized_volatility", "sharpe_rf0", "max_drawdown",
        "daily_cvar_95", "daily_cvar_99", "mean_gross_exposure",
        "mean_cash_weight", "annualized_turnover",
    ]
    baseline = metrics.loc[metrics["is_baseline"]].iloc[0]
    lines = [
        "# Ridge H20 — TOP-N and Exposure Sensitivity",
        "",
        "## Frozen experiment",
        f"- OOS signal dates: {metadata['signal_dates_used']:,}.",
        f"- Signal window: {metadata['prediction_date_start']} to {metadata['prediction_date_end']}.",
        f"- Folds: {', '.join(metadata['fold_ids'])}; final_lockbox excluded.",
        f"- Variants: {metadata['variant_count']} (TOP5/TOP10 x 0.25/0.50/0.75/1.00).",
        f"- Reference transaction cost: {metadata['cost_bps_per_side']:.1f} bps per side.",
        f"- Holding: {metadata['holding_sessions']} source sessions; close signal, next-session adjusted-open execution.",
        "- Same OOS dates, price source, holding mechanics and cost assumption across all variants.",
        "- TOP-N selects by Ridge prediction only; future target values are never used for selection.",
        "- Exposure fraction scales each daily vintage's normal 1/20 NAV allocation. Residual capital remains cash.",
        "- Baseline: Ridge TOP10 x 1.00 (current configuration).",
        "",
        "## Eight variants",
        _markdown_table(metrics, columns),
        "",
        "## Baseline-relative differences",
        "Differences below are variant minus the current TOP10 x 1.00 baseline.",
        _markdown_table(
            metrics.assign(
                cagr_delta=metrics["cagr"] - baseline["cagr"],
                mdd_delta=metrics["max_drawdown"] - baseline["max_drawdown"],
                cvar95_delta=metrics["daily_cvar_95"] - baseline["daily_cvar_95"],
            ),
            ["top_n", "exposure_fraction", "is_baseline", "cagr_delta", "mdd_delta", "cvar95_delta"],
        ),
        "",
        "## Interpretation limits",
        "- This is a fixed sensitivity comparison, not a search for a winning parameter combination.",
        "- Lower exposure mechanically reduces market exposure and may reduce drawdown; it does not demonstrate improved selector quality.",
        "- TOP5 is more concentrated than TOP10. Compare return and risk jointly, including CVaR and concentration diagnostics.",
        "- Adjusted prices do not reinvest cash dividends. Market impact, taxes, capacity and actual cash yield are not modeled.",
        "- The historical OOS folds were previously inspected; this is not untouched independent confirmation or a live-trading recommendation.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    root = OUTPUT_DIR.parent
    predictions_path = root / "models" / "combined_model_predictions.parquet"
    features_path = FEATURE_OUTPUT_DIR / "level1_features.parquet"
    output_dir = root / "ridge_sensitivity"
    report_path = (
        Path(__file__).resolve().parents[4]
        / "docs" / "research" / "models" / "results" / "stock_picking"
        / "RIDGE_TOPN_EXPOSURE_SENSITIVITY_REPORT.md"
    )
    required = (predictions_path, features_path, PANEL_PATH, ADJUSTED_DB_PATH)
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing existing Stage 1-4/source artifacts; no rebuild is performed: "
            + ", ".join(missing)
        )

    print("[1/4] Reading existing OOS predictions, features and PIT panel", flush=True)
    predictions = pd.read_parquet(predictions_path)
    features = pd.read_parquet(features_path)
    panel = pd.read_parquet(PANEL_PATH, columns=["tradedate", "secid"])
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()

    tickers = sorted(panel["secid"].dropna().unique().tolist())
    print(f"Prediction rows={len(predictions):,}; PIT securities={len(tickers):,}", flush=True)
    print("[2/4] Loading adjusted-open prices read-only", flush=True)
    open_prices, calendar = load_execution_open_prices(ADJUSTED_DB_PATH, tickers)
    print(f"Source calendar={len(calendar):,}; price matrix={open_prices.shape}", flush=True)

    print("[3/4] Running eight frozen Ridge variants", flush=True)
    metrics, daily_paths, metadata = run_ridge_sensitivity(
        predictions,
        features,
        panel,
        open_prices,
        calendar,
        cost_bps_per_side=REFERENCE_COST_BPS_PER_SIDE,
    )
    report = render_report(metrics, metadata)

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path = output_dir / "ridge_sensitivity_metrics.csv"
    paths_path = output_dir / "ridge_sensitivity_daily_paths.parquet"
    metadata_path = output_dir / "run_metadata.json"
    metrics.to_csv(metrics_path, index=False)
    daily_paths.to_parquet(paths_path, index=False, compression="zstd")
    metadata.update({
        "predictions_path": str(predictions_path),
        "features_path": str(features_path),
        "panel_path": str(PANEL_PATH),
        "database_path": str(ADJUSTED_DB_PATH),
        "output_paths": [str(metrics_path), str(paths_path), str(metadata_path)],
    })
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    report_path.write_text(report, encoding="utf-8")

    print("[4/4] Sensitivity test completed", flush=True)
    print(metrics[[
        "top_n", "exposure_fraction", "is_baseline", "cagr",
        "max_drawdown", "daily_cvar_95", "mean_gross_exposure",
    ]].to_string(index=False), flush=True)
    print(f"Report: {report_path}", flush=True)
    print(f"Machine outputs: {output_dir}", flush=True)


if __name__ == "__main__":
    main()
