# scripts/experiments/stock_picking/cli/run_level2_regime.py
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ..config import ADJUSTED_DB_PATH, PANEL_PATH
from ..data import load_panel, load_price_history
from ..level2_regime import render_report, run_level2


def main() -> None:
    panel = load_panel(PANEL_PATH)
    tickers = sorted(panel.secid.astype(str).str.upper().unique())
    # Load enough future source-calendar history to evaluate the longest
    # 60-session forward outcome after the last PIT formation date.
    end_date = pd.Timestamp(panel.tradedate.max()) + pd.Timedelta(days=180)
    close, calendar = load_price_history(
        ADJUSTED_DB_PATH, tickers, panel.tradedate.min(), end_date
    )
    daily, forward, summary, regimes, contrasts = run_level2(panel, close, calendar)

    root = PANEL_PATH.parents[3]
    out_dir = root / "data/interim/stock_picking/regime"
    out_dir.mkdir(parents=True, exist_ok=True)
    daily.to_parquet(out_dir / "level2_regime_daily.parquet", index=False, compression="zstd")
    forward.to_parquet(out_dir / "level2_regime_forward.parquet", index=False, compression="zstd")
    regimes.to_parquet(out_dir / "level2_regime_estimates.parquet", index=False, compression="zstd")
    contrasts.to_parquet(out_dir / "level2_regime_contrasts.parquet", index=False, compression="zstd")

    inference = {
        "horizon_summary": summary.to_dict(orient="records"),
        "regime_estimates": regimes.to_dict(orient="records"),
        "pairwise_contrasts": contrasts.to_dict(orient="records"),
        "inputs": {"panel": str(PANEL_PATH), "adjusted_database": str(ADJUSTED_DB_PATH)},
        "scope": "PIT TOP50 regime significance via subsequent equal-weight cross-sectional returns; no selector comparison",
    }
    (out_dir / "level2_regime_inference.json").write_text(
        json.dumps(inference, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    report_path = Path("docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(summary, regimes, contrasts, forward), encoding="utf-8")
    print(render_report(summary, regimes, contrasts, forward))
    print(f"\nMachine outputs: {out_dir}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
