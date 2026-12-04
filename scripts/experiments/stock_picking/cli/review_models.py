# scripts/experiments/stock_picking/cli/review_models.py
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import OUTPUT_DIR
from ..model_review import (
    build_incremental_comparisons, build_model_review, render_model_review,
)


def main() -> None:
    model_dir = OUTPUT_DIR.parent / "models"
    metrics_path = model_dir / "daily_model_metrics.parquet"
    if not metrics_path.exists():
        raise FileNotFoundError(f"Missing model metrics: {metrics_path}")
    daily = pd.read_parquet(metrics_path)
    summary = build_model_review(daily)
    comparisons = build_incremental_comparisons(daily)
    comparisons_path = model_dir / "incremental_comparisons.parquet"
    comparisons.to_parquet(comparisons_path, index=False, compression="zstd")
    report = render_model_review(summary, comparisons)
    report_path = Path("docs/research/models/results/stock_picking/LEVEL1_STAGE4_MODEL_REVIEW.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nIncremental comparisons: {comparisons_path}")
    print(f"Report written: {report_path}")


if __name__ == "__main__":
    main()
