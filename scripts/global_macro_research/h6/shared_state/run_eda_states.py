from __future__ import annotations

import argparse
from pathlib import Path

from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT
from .eda_states_walk_forward import DEFAULT_OUTPUT, DEFAULT_REPORT, run_eda_states_walk_forward


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the registered H6 EDA-States monthly expanding walk-forward."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    from .data import load_inputs
    inputs = load_inputs(args.processed_db, args.decision_db)
    result = run_eda_states_walk_forward(
        inputs, output_dir=args.output_dir, report_path=args.report
    )
    print(f"Folds: {result['oos_frame']['fold_id'].nunique()}")
    print(f"EDA tests: {len(result['inference_frame'])}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
