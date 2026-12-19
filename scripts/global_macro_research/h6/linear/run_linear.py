from __future__ import annotations

import argparse
from pathlib import Path

from .data import DEFAULT_DB, DEFAULT_DECISION_DB, DEFAULT_OUTPUT, DEFAULT_REPORT
from .runner import run_linear


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run H6 Phase 2 EDA-only Elastic Net linear layer."
    )
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    paths = run_linear(
        input_db=args.input_db,
        decision_panel_db=args.decision_panel_db,
        output_dir=args.output_dir,
        report_path=args.report,
    )
    print("H6 Phase 2 Elastic Net run completed.")
    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
