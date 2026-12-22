from __future__ import annotations

import argparse
from pathlib import Path

from .data import DEFAULT_DB, DEFAULT_DECISION_DB
from .m3_walk_forward import DEFAULT_OUTPUT, DEFAULT_REPORT, run_m3_from_paths


def main():
    parser = argparse.ArgumentParser(
        description="Run the registered H6 M3 continuous-factor monthly expanding walk-forward."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument(
        "--minimum-period-support",
        type=int,
        required=True,
        help="Owner-frozen minimum complete, purged training observations required in a historical period.",
    )
    parser.add_argument(
        "--minimum-factor-subspace-cosine",
        type=float,
        required=True,
        help="Owner-frozen minimum adjacent-fold PCA subspace cosine in [0, 1].",
    )
    args = parser.parse_args()
    result = run_m3_from_paths(
        args.processed_db,
        args.decision_db,
        output_dir=args.output_dir,
        report_path=args.report,
        minimum_period_support_observations=args.minimum_period_support,
        minimum_factor_subspace_cosine=args.minimum_factor_subspace_cosine,
    )
    print(f"M3 folds: {result['oos_frame'].fold_id.nunique()}")
    print(f"M3 confirmatory tests: {len(result['inference_frame'])}/20")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
