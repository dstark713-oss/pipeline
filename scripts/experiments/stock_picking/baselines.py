# scripts/experiments/stock_picking/baselines.py
from __future__ import annotations
import hashlib,json
import numpy as np
import pandas as pd
def _rng(seed,date,draw):
    token=f"{seed}|{pd.Timestamp(date).strftime('%Y-%m-%d')}|{draw}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(token).digest()[:8],"big"))
def build_baselines(panel,features,targets,draws=250,seed=20261204,top_n=10):
    if draws<1 or top_n<1: raise ValueError("draws/top_n must be positive")
    p=panel.copy(); p["tradedate"]=pd.to_datetime(p.tradedate); p.secid=p.secid.astype(str).str.upper()
    f=features.copy(); f["formation_date"]=pd.to_datetime(f.formation_date); f.secid=f.secid.astype(str).str.upper()
    t=targets.copy(); t["formation_date"]=pd.to_datetime(t.formation_date); t.secid=t.secid.astype(str).str.upper()
    col="reference_rs_240_60_rank"
    if col not in f: raise ValueError(f"Missing {col}")
    tg={(d,int(h)):g.set_index("secid") for (d,h),g in t.groupby(["formation_date","horizon"])}
    fg={d:g.set_index("secid") for d,g in f.groupby("formation_date")}
    selectors=[]; randoms=[]
    for date,cframe in p.groupby("tradedate"):
        cohort=sorted(set(cframe.secid)); ff=fg.get(date)
        if ff is None: continue
        eligible=sorted(s for s in cohort if s in ff.index and pd.notna(ff.at[s,col]))
        ranked=sorted(eligible,key=lambda s:(-float(ff.at[s,col]),s)); rs=ranked[:top_n]
        if len(eligible)<top_n: rs=ranked
        for h in (5,20,60):
            target=tg.get((date,h))
            if target is None: continue
            def summary(names):
                valid=[s for s in names if s in target.index and pd.notna(target.at[s,"target_relative_return"])]
                raw=[float(target.at[s,"forward_log_return"]) for s in valid if pd.notna(target.at[s,"forward_log_return"])]
                rel=[float(target.at[s,"target_relative_return"]) for s in valid]
                return len(valid),float(np.mean(rel)) if rel else np.nan,float(np.mean(raw)) if raw else np.nan
            for name,names in (("frozen_rs_240_60_top10",rs),("equal_weight_pit_top50",cohort)):
                nv,mr,mraw=summary(names); selectors.append(dict(formation_date=date,horizon=h,baseline=name,candidate_count=(len(eligible) if name=="frozen_rs_240_60_top10" else len(cohort)),selected_count=len(names),selected_secids=json.dumps(names,separators=(",",":")),valid_outcome_count=nv,mean_target_relative_return=mr,mean_forward_log_return=mraw))
            k=min(top_n,len(eligible))
            for draw in range(draws):
                chosen=sorted(_rng(seed,date,draw).choice(eligible,size=k,replace=False).tolist()) if k else []
                nv,mr,mraw=summary(chosen)
                randoms.append(dict(formation_date=date,horizon=h,draw=draw,seed=seed,baseline="matched_random_top10",candidate_count=len(eligible),selected_count=len(chosen),selected_secids=json.dumps(chosen,separators=(",",":")),valid_outcome_count=nv,mean_target_relative_return=mr,mean_forward_log_return=mraw))
    return pd.DataFrame(selectors),pd.DataFrame(randoms)
