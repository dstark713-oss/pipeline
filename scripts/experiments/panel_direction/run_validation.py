"""Build the frozen walk-forward plan and OOS baseline predictions; no model fitting."""
import argparse
from pathlib import Path
import pandas as pd

from .config import (
    DEFAULT_INITIAL_TRAIN_FRACTION,
    DEFAULT_OUTPUT,
    DEFAULT_REPORT,
    DEFAULT_TEST_FRACTION,
)
from .validation import build_validation_plan, build_baseline_oos_predictions, build_fold_assignments


def parse_args():
    parser = argparse.ArgumentParser(
        description="Build panel-direction walk-forward folds and baseline OOS predictions."
    )
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT / "validation")
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--initial-train-fraction", type=float, default=DEFAULT_INITIAL_TRAIN_FRACTION)
    parser.add_argument("--test-fraction", type=float, default=DEFAULT_TEST_FRACTION)
    return parser.parse_args()


def main():
    args = parse_args()
    target_path = args.input_dir / "target_dataset.parquet"
    feature_path = args.input_dir / "feature_matrix.parquet"
    if not target_path.exists() or not feature_path.exists():
        raise FileNotFoundError(
            "Stage 1/2 outputs are required: target_dataset.parquet and feature_matrix.parquet."
        )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.report_dir.mkdir(parents=True, exist_ok=True)

    targets = pd.read_parquet(target_path)
    features = pd.read_parquet(feature_path)
    folds_by_horizon, manifest = build_validation_plan(
        targets,
        initial_train_fraction=args.initial_train_fraction,
        test_fraction=args.test_fraction,
    )
    baselines = build_baseline_oos_predictions(targets, features, folds_by_horizon)
    assignments = build_fold_assignments(targets, folds_by_horizon)

    manifest_path = args.output_dir / "walk_forward_folds.csv"
    assignments_path = args.output_dir / "fold_assignments.csv"
    baseline_path = args.output_dir / "baseline_oos_predictions.parquet"
    manifest.to_csv(manifest_path, index=False)
    assignments.to_csv(assignments_path, index=False)
    baselines.to_parquet(baseline_path, index=False)

    summary = (
        baselines.groupby(["horizon", "fold"])
        .agg(
            n_oos=("label_up", "size"),
            positive_share=("label_up", "mean"),
            prevalence_probability=("p_up_prevalence", "first"),
            sign_baseline_coverage=("sign_baseline_available", "mean"),
        )
        .reset_index()
    )
    report = [
        "# Panel Direction — Stage 3 Validation Infrastructure",
        "",
        "## Scope",
        "Chronological expanding walk-forward folds and OOS baseline predictions only.",
        "No predictive model is trained. No statistical-skill gate or economic evaluation is performed.",
        "",
        "## Frozen split rules",
        f"- Initial history fraction: {args.initial_train_fraction:.1%}",
        f"- Sequential OOS block fraction: {args.test_fraction:.1%} of formation dates",
        "- Expanding training window; contiguous, non-overlapping OOS blocks; no shuffling.",
        "- Separate fold construction for H=5, H=20 and H=60.",
        "- A training label is eligible only when its target_date is strictly earlier than the first OOS formation date.",
        "- This maturity rule purges at least H formation sessions immediately before each OOS block.",
        "- Invalid target labels are excluded from both training and OOS scoring.",
        "- The same OOS observations are used for both baseline predictions.",
        "",
        "## Frozen model comparison family",
        "Both Logistic Regression and Gradient Boosting are pre-specified for each feature specification:",
        "- Core",
        "- Core + DD240",
        "- Core + B20",
        "- Core + DownShare60",
        "- Core + QS20",
        "- Core + rho60",
        "",
        "The model comparison family is fixed at 2 algorithms × 6 feature specifications × 3 horizons.",
        "No feature/model search or tuning is performed in Stage 3.",
        "",
        "## Baselines",
        "- Prevalence: constant probability equal to the matured training-fold positive-label share.",
        "- Sign-last-block: predict positive when R(0,5) > 0, otherwise non-positive; if R(0,5) is missing, fall back to training prevalence.",
        "",
        "## Fold manifest",
        manifest.to_string(index=False),
        "",
        "## OOS baseline summary",
        summary.to_string(index=False),
        "",
        "## Outputs",
        f"- Local fold manifest: {manifest_path}",
        f"- Exact train/purge/OOS row assignments: {assignments_path}",
        f"- Local OOS baseline predictions: {baseline_path}",
        "- Machine outputs remain local and should not be committed.",
        "",
        "## Research-wide multiplicity note",
        "Stage 3 freezes the comparison family and split schedule. Stage 4/5 inference must correct across the complete pre-specified model/feature/horizon comparison family and separately account for already viewed EDA2 and Level 2 evidence in the research-wide interpretation. The latter must not be silently treated as fresh independent discovery.",
    ]
    report_path = args.report_dir / "PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md"
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Validation plan complete. Push report for review: {report_path}", flush=True)


if __name__ == "__main__":
    main()
