from __future__ import annotations

import argparse
from pathlib import Path

from ...linear.data import DEFAULT_DB, DEFAULT_DECISION_DB
from .common.runner import DEFAULT_OUTPUT_P3, DEFAULT_REPORT, run_nonlinear


def main():
    parser=argparse.ArgumentParser(description="Run H6 Phase 3 nonlinear challengers.")
    parser.add_argument("--input-db",type=Path,default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db",type=Path,default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT_P3)
    parser.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    args=parser.parse_args()
    outputs=run_nonlinear(args.input_db,args.decision_panel_db,args.output_dir,args.report)
    for name,path in outputs.items():
        print(f"{name}: {path}")


if __name__=="__main__":
    main()
