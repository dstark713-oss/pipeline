# scripts/experiments/stock_picking/cli/run_level2_regime.py
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ..config import ADJUSTED_DB_PATH, OUTPUT_DIR, PANEL_PATH
from ..data import load_panel, load_price_history
from ..level2_regime import render_report, run_level2


def main() -> None:
    root = OUTPUT_DIR.parent
    metrics_path = root / "models" / "daily_model_metrics.parquet"
    if not metrics_path.exists():
        raise FileNotFoundError(
            f"Missing Stage 4 daily metrics: {metrics_path}. Stop; do not rebuild earlier stages automatically."
        )
    panel = load_panel(PANEL_PATH)
    tickers = sorted(panel.secid.astype(str).str.upper().unique())
    close, calendar = load_price_history(
        ADJUSTED_DB_PATH, tickers, panel.tradedate.min(), panel.tradedate.max()
    )
    daily_metrics = pd.read_parquet(metrics_path)
    daily, oos, model, regimes, contrasts, bootstrap = run_level2(
        panel, close, calendar, daily_metrics
    )

    out_dir = root / "regime"
    out_dir.mkdir(parents=True, exist_ok=True)
    daily.to_parquet(out_dir / "level2_regime_daily.parquet", index=False, compression="zstd")
    oos.to_parquet(out_dir / "level2_regime_oos.parquet", index=False, compression="zstd")
    regimes.to_parquet(out_dir / "level2_regime_estimates.parquet", index=False, compression="zstd")
    contrasts.to_parquet(out_dir / "level2_regime_contrasts.parquet", index=False, compression="zstd")
    bootstrap.to_parquet(out_dir / "level2_regime_bootstrap.parquet", index=False, compression="zstd")
    inference = {
        "model": model,
        "regime_estimates": regimes.to_dict(orient="records"),
        "contrasts": contrasts.to_dict(orient="records"),
        "bootstrap_rows": int(len(bootstrap)),
        "inputs": {
            "panel": str(PANEL_PATH),
            "adjusted_database": str(ADJUSTED_DB_PATH),
            "stage4_daily_metrics": str(metrics_path),
        },
        "scope": "Level 2 regime only; no sizing or portfolio test",
    }
    (out_dir / "level2_regime_inference.json").write_text(
        json.dumps(inference, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    report_path = Path("docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(model, regimes, contrasts, bootstrap), encoding="utf-8")
    print(render_report(model, regimes, contrasts, bootstrap))
    print(f"\nMachine outputs: {out_dir}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
