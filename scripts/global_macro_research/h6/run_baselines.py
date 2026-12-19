from __future__ import annotations

import argparse
from pathlib import Path

from .baselines import (
    DEFAULT_DB,
    DEFAULT_DECISION_DB,
    DEFAULT_OUTPUT,
    K_NEIGHBORS,
    MIN_TRAIN_ROWS,
    RANDOM_SEED,
    run_baselines,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run H6 Phase 1 matching and random TOP-5 baselines."
    )
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--k-neighbors", type=int, default=K_NEIGHBORS)
    parser.add_argument("--min-train-rows", type=int, default=MIN_TRAIN_ROWS)
    parser.add_argument("--random-seed", type=int, default=RANDOM_SEED)
    args = parser.parse_args()

    if args.k_neighbors < 1:
        parser.error("--k-neighbors must be positive")
    if args.min_train_rows < args.k_neighbors:
        parser.error("--min-train-rows must be >= --k-neighbors")

    paths = run_baselines(
        input_db=args.input_db,
        decision_panel_db=args.decision_panel_db,
        output_dir=args.output_dir,
        k_neighbors=args.k_neighbors,
        min_train_rows=args.min_train_rows,
        random_seed=args.random_seed,
    )
    print("H6 Phase 1 baseline run completed.")
    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
