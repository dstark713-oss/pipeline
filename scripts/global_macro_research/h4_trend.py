from __future__ import annotations

import argparse
from pathlib import Path

from .h4_common import (
    BOOTSTRAP_REPETITIONS,
    MIN_TRAIN_ROWS,
    ROOT,
    run_h4_a,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="H4-A: separate CNY/RUB momentum and linear-regression-slope OOS tests"
    )
    parser.add_argument("--input-db", type=Path, default=None)
    parser.add_argument("--decision-panel-db", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "gm_dataset" / "h4_a")
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h4_a_trend_report.md",
    )
    parser.add_argument("--min-train-rows", type=int, default=MIN_TRAIN_ROWS)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    kwargs = {}
    if args.input_db is not None:
        kwargs["input_db"] = args.input_db
    if args.decision_panel_db is not None:
        kwargs["decision_panel_db"] = args.decision_panel_db
    result = run_h4_a(
        output_dir=args.output_dir,
        report_path=args.report,
        min_train_rows=args.min_train_rows,
        bootstrap_repetitions=args.bootstrap_repetitions,
        **kwargs,
    )
    print(f"[H4-A] Complete: {result['oos_prediction_rows']:,} OOS rows")
    print(f"[H4-A] Machine-readable outputs: {args.output_dir}")
    print(f"[H4-A] Review report: {args.report}")


if __name__ == "__main__":
    main()
