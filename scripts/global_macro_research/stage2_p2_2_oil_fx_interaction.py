from __future__ import annotations
import argparse
from pathlib import Path
from scripts.global_macro_research.stage2_batch2_common import ROOT, run_experiment, BOOTSTRAP_REPS

def main():
    p=argparse.ArgumentParser(description="Stage 2 P2.2 Brent x CNY/RUB interaction OOS test")
    p.add_argument("--bootstrap-repetitions",type=int,default=BOOTSTRAP_REPS)
    p.add_argument("--min-train",type=int,default=756)
    p.add_argument("--processed-db",type=Path,default=ROOT/"data/gm_dataset/global_macro_processed.sqlite")
    p.add_argument("--decision-panel-db",type=Path,default=ROOT/"data/gm_dataset/global_macro_decision_panel.sqlite")
    p.add_argument("--output-dir",type=Path,default=ROOT/"data/gm_dataset/stage2_p2_2")
    p.add_argument("--report",type=Path,default=ROOT/"docs/research/global_macro_trading/reports/stage2_p2_2_results.md")
    a=p.parse_args()
    import scripts.global_macro_research.stage2_batch2_common as c
    c.PROCESSED=a.processed_db; c.PANEL=a.decision_panel_db
    run_experiment("p22","IMOEX",a.output_dir,a.report,a.bootstrap_repetitions,a.min_train)
if __name__=="__main__": main()
