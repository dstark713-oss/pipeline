# scripts/experiments/stock_picking/cli/infer_models.py
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from ..config import OUTPUT_DIR
from ..inference import render_inference_report, run_inference


def main() -> None:
    metrics_path = OUTPUT_DIR.parent / "models" / "daily_model_metrics.parquet"
    if not metrics_path.exists():
        raise FileNotFoundError(f"Missing Stage 4 daily metrics: {metrics_path}. Run Stage 4 first.")
    daily = pd.read_parquet(metrics_path)
    summary, paired, bootstrap = run_inference(daily)
    out_dir = OUTPUT_DIR.parent / "inference"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary.to_parquet(out_dir / "inference_summary.parquet", index=False, compression="zstd")
    paired.to_parquet(out_dir / "paired_date_deltas.parquet", index=False, compression="zstd")
    bootstrap.to_parquet(out_dir / "block_bootstrap_sensitivity.parquet", index=False, compression="zstd")
    metadata = {
        "stage": "level1_stage5_inference", "source": str(metrics_path),
        "source_rows": int(len(daily)), "confirmatory_folds": ["wf1", "wf2", "wf3", "wf4"],
        "excluded_fold": "final_lockbox", "primary_comparisons": 18,
        "family_ablation_comparisons": 72, "hac_lag": 299,
        "block_lengths": [120, 240, 300],
        "bootstrap_replicates_per_comparison_and_block": 1000,
        "seed": 20261204, "portfolio_test": "explicitly out of scope",
    }
    (out_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    report = render_inference_report(summary, bootstrap)
    report_path = Path("docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nInference outputs: {out_dir}")
    print(f"Report written: {report_path}")


if __name__ == "__main__":
    main()
