# scripts/experiments/stock_picking/cli/baselines.py
from __future__ import annotations
import json
from datetime import datetime,timezone
import pandas as pd
from ..config import PANEL_PATH,OUTPUT_DIR,FEATURE_OUTPUT_DIR
from ..data import load_panel
from ..baselines import build_baselines
def main():
 p=load_panel(PANEL_PATH); tp=OUTPUT_DIR/"level1_targets.parquet"; fp=FEATURE_OUTPUT_DIR/"level1_features.parquet"
 for path in (tp,fp):
  if not path.exists(): raise FileNotFoundError(f"Required Stage1/2 artifact missing: {path}. Run target/features build first.")
 selectors,randoms=build_baselines(p,pd.read_parquet(fp),pd.read_parquet(tp),draws=250,seed=20261204)
 out=OUTPUT_DIR.parent/"baselines"; out.mkdir(parents=True,exist_ok=True)
 a,b,m=out/"selector_baselines.parquet",out/"matched_random_draws.parquet",out/"run_metadata.json"
 selectors.to_parquet(a,index=False,compression="zstd"); randoms.to_parquet(b,index=False,compression="zstd")
 meta=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),seed=20261204,random_draws_per_date=250,selector_rows=len(selectors),random_draw_rows=len(randoms),notes=["Random draws matched to exact signal-valid PIT candidate cohort.","Draws are conditional controls, not independent market histories.","No portfolio path metrics or overlapping-return inference."],outputs=[str(a),str(b)])
 m.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8"); print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
