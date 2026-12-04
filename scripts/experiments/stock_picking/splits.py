# scripts/experiments/stock_picking/splits.py
from __future__ import annotations
import pandas as pd
def build_temporal_splits(calendar, horizons=(5,20,60)):
    dates=pd.DatetimeIndex(pd.to_datetime(calendar)).sort_values().unique(); n=len(dates)
    if n<20: raise ValueError("At least 20 sessions required")
    b=[int(n*p) for p in (.5,.6,.7,.8,.9,1.)]
    if any(b[i]>=b[i+1] for i in range(5)): raise ValueError("Calendar too short")
    rows=[]
    for i,d in enumerate(dates):
        if i<b[0]: role,block="initial_history","history_0_50"
        elif i<b[1]: role,block="oos","oos_50_60"
        elif i<b[2]: role,block="oos","oos_60_70"
        elif i<b[3]: role,block="oos","oos_70_80"
        elif i<b[4]: role,block="oos","oos_80_90"
        else: role,block="locked_holdout","lockbox_90_100"
        rows.append(dict(session_index=i,session_date=d,role=role,block=block))
    manifest=pd.DataFrame(rows); specs=[("wf1",b[0],b[1]),("wf2",b[1],b[2]),("wf3",b[2],b[3]),("wf4",b[3],b[4]),("final_lockbox",b[4],b[5])]
    windows=[]
    for fold,s,e in specs:
        for h in horizons:
            eligible=max(0,s-int(h))
            windows.append(dict(fold_id=fold,fold_type="locked_final" if fold=="final_lockbox" else "walk_forward",horizon=int(h),train_start_index=0,train_end_index_exclusive=eligible,train_label_end_strictly_before_test=True,test_start_index=s,test_end_index_exclusive=e,test_start_date=dates[s],test_end_date_exclusive=dates[e] if e<n else pd.NaT,test_last_date=dates[e-1],purge_sessions=int(h),train_eligible_dates=eligible,test_dates=e-s,lockbox_no_tuning=fold=="final_lockbox"))
    return manifest,pd.DataFrame(windows)
