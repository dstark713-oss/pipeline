from __future__ import annotations

import pandas as pd


def evaluate_gates(metrics: pd.DataFrame, inference: pd.DataFrame, robustness: pd.DataFrame):
    local=[]
    for _,m in metrics.iterrows():
        key=(inference.model==m.model)&(inference.instrument_id==m.instrument_id)&(inference.horizon==m.horizon)&(inference.target_type==m.target_type)
        climate=inference.loc[key & inference.family.eq("model_vs_climatology")]
        match=inference.loc[key & inference.family.eq("model_vs_matching")]
        r=robustness.loc[(robustness.model==m.model)&(robustness.instrument_id==m.instrument_id)
                         &(robustness.horizon==m.horizon)&(robustness.target_type==m.target_type)]
        climate_ok=(not climate.empty and climate.iloc[0].mean_effect>0 and climate.iloc[0].p_holm<0.05)
        matching_required=m.target_type=="binary"
        matching_ok=(not matching_required or (not match.empty and match.iloc[0].mean_effect>0 and match.iloc[0].p_holm<0.05))
        robust_ok=not r.empty and bool(r.iloc[0].robustness_pass)
        local.append({**m.to_dict(),"climatology_gate":climate_ok,"matching_gate":matching_ok,
                      "robustness_gate":robust_ok,"local_pass":bool(climate_ok and matching_ok and robust_ok)})
    local_df=pd.DataFrame(local)
    summaries=[]
    for model,g in local_df.groupby("model",sort=True):
        passed=g.loc[g.local_pass]
        pairs=passed[["instrument_id","horizon"]].drop_duplicates()
        random=inference.loc[(inference.model==model)&inference.family.eq("model_vs_random_top5")].sort_values("horizon")
        positive=bool((random.mean_effect.gt(0)&random.p_holm.lt(0.05)).any()) if not random.empty else False
        negative_sig=bool((random.mean_effect.lt(0)&random.p_holm.lt(0.05)).any()) if not random.empty else False
        random_gate=positive and not negative_sig
        tickers=pairs.instrument_id.nunique()
        horizons=set(pairs.horizon.astype(int).tolist())
        survived=(len(pairs)>=6 and tickers>=3 and horizons=={5,20} and random_gate)
        summaries.append({"model":model,"local_passing_instrument_horizon_pairs":len(pairs),
                          "distinct_instruments":tickers,"passing_horizons":",".join(map(str,sorted(horizons))),
                          "random_top5_gate":random_gate,"family_verdict":"SURVIVED" if survived else "KILLED"})
    present={row["model"] for row in summaries}
    for model in ("decision_tree","hist_gradient_boosting"):
        if model not in present:
            summaries.append({"model":model,"local_passing_instrument_horizon_pairs":0,
                              "distinct_instruments":0,"passing_horizons":"",
                              "random_top5_gate":False,"family_verdict":"KILLED"})
    return local_df,pd.DataFrame(summaries).sort_values("model").reset_index(drop=True)
