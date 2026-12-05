"""CLI runner for frozen Stage 5 panel-direction statistical inference."""
import argparse
from pathlib import Path
import pandas as pd
from .config import DEFAULT_OUTPUT, DEFAULT_REPORT
from .inference import run_stage5, write_stage5_report

def parse_args():
    parser=argparse.ArgumentParser(description="Run dependence-aware inference on frozen Stage 4 OOS probabilities.")
    parser.add_argument("--input",type=Path,default=DEFAULT_OUTPUT/"model_predictions.parquet")
    parser.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT/"inference")
    parser.add_argument("--report-dir",type=Path,default=DEFAULT_REPORT)
    return parser.parse_args()

def main():
    args=parse_args()
    if not args.input.exists():
        raise FileNotFoundError(f"Stage 4 prediction artifact required; not found: {args.input}")
    print("[1/3] Reading frozen Stage 4 OOS predictions.",flush=True)
    predictions=pd.read_parquet(args.input)
    print("[2/3] Running 36 paired comparisons, HAC inference, Holm correction and block bootstrap.",flush=True)
    result=run_stage5(predictions,args.output_dir,input_path=args.input)
    report=write_stage5_report(result,args.report_dir/"PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md")
    print(f"[3/3] Complete. Candidates clearing gate: {result['metadata']['statistical_gate_pass_count']}.",flush=True)
    print(f"Push human-readable report: {report}",flush=True)

if __name__=="__main__":
    main()
