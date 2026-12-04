# scripts/experiments/stock_picking/cli/splits.py
from __future__ import annotations
import json
from datetime import datetime,timezone
import pandas as pd
from ..config import PANEL_PATH,OUTPUT_DIR
from ..data import load_panel
from ..splits import build_temporal_splits
def main():
 p=load_panel(PANEL_PATH); cal=pd.DatetimeIndex(sorted(p.tradedate.unique())); manifest,windows=build_temporal_splits(cal)
 out=OUTPUT_DIR.parent/"splits"; out.mkdir(parents=True,exist_ok=True)
 a,b,m=out/"session_manifest.parquet",out/"fold_windows.parquet",out/"run_metadata.json"
 manifest.to_parquet(a,index=False,compression="zstd"); windows.to_parquet(b,index=False,compression="zstd")
 meta=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),source_panel=str(PANEL_PATH),sessions=len(manifest),role_counts=manifest.role.value_counts().to_dict(),folds=windows.fold_id.drop_duplicates().tolist(),horizons=[5,20,60],outputs=[str(a),str(b)])
 m.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8"); print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
