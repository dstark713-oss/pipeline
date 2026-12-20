from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from .inference_core import hac_mean_test, apply_fixed_holm
from ...linear.data import TARGET_IDS, HORIZONS


def build_inference(pred: pd.DataFrame, matching_path: Path):
    rows=[]
    models=("decision_tree","hist_gradient_boosting")
    targets=("binary","quintile")
    for model in models:
        for ticker in TARGET_IDS:
            for h in HORIZONS:
                for target_type in targets:
                    g=pred.loc[(pred.model==model)&(pred.instrument_id==ticker)&(pred.horizon==h)&(pred.target_type==target_type)]
                    nclass=2 if target_type=="binary" else 5
                    key=f"{model}|{ticker}|H{h}|{target_type}|climatology"
                    if g.empty:
                        test={"n":0,"mean_effect":np.nan,"hac_se":np.nan,"t_stat":np.nan,"p_value":1.0,"status":"UNAVAILABLE"}
                    else:
                        y=g.actual_class.to_numpy(int)
                        pm=g[[f"p_model_{i}" for i in range(nclass)]].to_numpy(float)
                        pc=g[[f"p_climatology_{i}" for i in range(nclass)]].to_numpy(float)
                        lm=-np.log(np.clip(pm[np.arange(len(y)),y],1e-12,1))
                        lc=-np.log(np.clip(pc[np.arange(len(y)),y],1e-12,1))
                        test=hac_mean_test(lc-lm,h-1)
                    rows.append({"hypothesis_id":key,"family":"model_vs_climatology","model":model,
                                 "instrument_id":ticker,"horizon":h,"target_type":target_type,**test})

    matching=pd.read_csv(matching_path,parse_dates=["decision_date"]) if matching_path.exists() else pd.DataFrame()
    for model in models:
        for ticker in TARGET_IDS:
            for h in HORIZONS:
                g=pred.loc[(pred.model==model)&(pred.instrument_id==ticker)&(pred.horizon==h)&(pred.target_type=="binary")]
                if not g.empty and not matching.empty:
                    m=matching.loc[(matching.instrument_id==ticker)&(matching.horizon==h),
                                   ["instrument_id","horizon","decision_date","actual_direction","predicted_p_up"]]
                    j=g.merge(m,on=["instrument_id","horizon","decision_date"],how="inner")
                else:
                    j=pd.DataFrame()
                if len(j):
                    y=j.actual_class.to_numpy(int)
                    if not np.array_equal(y,j.actual_direction.to_numpy(int)):
                        raise AssertionError("Matching labels differ on common dates")
                    p=j.p_model_1.to_numpy(float); q=j.predicted_p_up.to_numpy(float)
                    lm=-(y*np.log(np.clip(p,1e-12,1))+(1-y)*np.log(np.clip(1-p,1e-12,1)))
                    lq=-(y*np.log(np.clip(q,1e-12,1))+(1-y)*np.log(np.clip(1-q,1e-12,1)))
                    test=hac_mean_test(lq-lm,h-1)
                else:
                    test={"n":0,"mean_effect":np.nan,"hac_se":np.nan,"t_stat":np.nan,"p_value":1.0,"status":"UNAVAILABLE"}
                rows.append({"hypothesis_id":f"{model}|{ticker}|H{h}|binary|matching",
                             "family":"model_vs_matching","model":model,"instrument_id":ticker,
                             "horizon":h,"target_type":"binary",**test})

    for model in models:
        for h in HORIZONS:
            g=pred.loc[(pred.model==model)&(pred.horizon==h)&(pred.target_type=="quintile")]
            wide=[]
            for ticker in TARGET_IDS:
                x=g.loc[g.instrument_id==ticker,["decision_date","actual_return"]+[f"p_model_{i}" for i in range(5)]].copy()
                if x.empty:
                    continue
                x["score"]=sum(k*x[f"p_model_{k}"] for k in range(5))
                x=x.rename(columns={"actual_return":f"ret_{ticker}","score":f"score_{ticker}"})
                wide.append(x.set_index("decision_date"))
            if len(wide)==len(TARGET_IDS):
                joined=pd.concat(wide,axis=1,join="inner").dropna()
                if len(joined):
                    scores=joined[[f"score_{t}" for t in TARGET_IDS]].to_numpy(float)
                    returns=joined[[f"ret_{t}" for t in TARGET_IDS]].to_numpy(float)
                    top=np.argsort(scores,axis=1)[:,-5:]
                    selected=np.take_along_axis(returns,top,axis=1).mean(axis=1)
                    random_expectation=returns.mean(axis=1)
                    test=hac_mean_test(selected-random_expectation,h-1)
                else:
                    test={"n":0,"mean_effect":np.nan,"hac_se":np.nan,"t_stat":np.nan,"p_value":1.0,"status":"UNAVAILABLE"}
            else:
                test={"n":0,"mean_effect":np.nan,"hac_se":np.nan,"t_stat":np.nan,"p_value":1.0,"status":"UNAVAILABLE"}
            rows.append({"hypothesis_id":f"{model}|H{h}|random_top5","family":"model_vs_random_top5",
                         "model":model,"instrument_id":"CROSS_SECTION","horizon":h,
                         "target_type":"quintile",**test})
    frame=pd.DataFrame(rows)
    if len(frame)!=124:
        raise AssertionError(f"Expected 124 hypotheses, got {len(frame)}")
    return apply_fixed_holm(frame)
