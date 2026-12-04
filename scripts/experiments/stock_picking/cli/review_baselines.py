# scripts/experiments/stock_picking/cli/review_baselines.py
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import OUTPUT_DIR
from ..baseline_review import build_baseline_review, render_baseline_review


def main():
    root = OUTPUT_DIR.parent
    split_dir = root / "splits"
    baseline_dir = root / "baselines"
    selector_path = baseline_dir / "selector_baselines.parquet"
    random_path = baseline_dir / "matched_random_draws.parquet"
    manifest_path = split_dir / "session_manifest.parquet"
    required = (selector_path, random_path, manifest_path)
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing Stage 3 artifacts: " + ", ".join(missing))

    selector_columns = [
        "formation_date", "horizon", "baseline", "selected_count",
        "valid_outcome_count", "mean_target_relative_return", "mean_forward_log_return",
    ]
    random_columns = [
        "formation_date", "horizon", "draw", "selected_count",
        "valid_outcome_count", "mean_target_relative_return", "mean_forward_log_return",
    ]
    selector = pd.read_parquet(selector_path, columns=selector_columns)
    random_draws = pd.read_parquet(random_path, columns=random_columns)
    manifest = pd.read_parquet(manifest_path, columns=["session_date", "block"])

    summary = build_baseline_review(selector, random_draws, manifest)
    report = render_baseline_review(summary)
    report_path = Path("docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nReport written: {report_path}")


if __name__ == "__main__":
    main()
