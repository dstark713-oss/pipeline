from __future__ import annotations

import argparse
from pathlib import Path

from .data import DEFAULT_DB, DEFAULT_DECISION_DB
from .hmm_walk_forward import DEFAULT_OUTPUT, DEFAULT_REPORT, run_hmm_from_paths


def main():
    parser=argparse.ArgumentParser(description="Run matched H6 HMM-A/HMM-B monthly expanding walk-forward.")
    parser.add_argument("--processed-db",type=Path,default=DEFAULT_DB)
    parser.add_argument("--decision-db",type=Path,default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    args=parser.parse_args()
    result=run_hmm_from_paths(args.processed_db,args.decision_db,
                              output_dir=args.output_dir,report_path=args.report)
    print(f"HMM tests: {len(result['inference_frame'])}/80")
    print(f"Report: {result['report']}")


if __name__=="__main__":
    main()
