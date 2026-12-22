from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS
from .eda_states_profiles import PERIOD_ORDER, ESS_MINIMUM, MIN_SUPPORTED_PERIODS, MIN_SAME_DIRECTION_PERIODS, MAX_POSITIVE_CONTRIBUTION_SHARE, MAX_2024_RELATIVE_MSE_DEGRADATION
from .hmm_inference import HORIZONS, STATE_COUNTS


def kish_ess(weights):
    w=np.asarray(weights,dtype=float)
    w=w[np.isfinite(w)&(w>0)]
    return float(w.sum()**2/np.dot(w,w)) if len(w) and np.dot(w,w)>0 else 0.0


def build_hmm_stability(oos_frame: pd.DataFrame, train_models: dict, branch: str):
    source_rows=[]; cell_rows=[]
    for k in STATE_COUNTS:
        frame=oos_frame[(oos_frame.hmm_branch==branch)&(oos_frame.k==k)]
        for iid in TARGET_IDS:
            for horizon in HORIZONS:
                target=f"{iid}__H{horizon}"
                target_valid=pd.to_numeric(frame[target],errors="coerce").notna()
                all_diagnostics=[]
                for state in range(k):
                    wkey=f"hmm__posterior_state_{state}"
                    for period in PERIOD_ORDER:
                        part=frame[(frame.period==period)&target_valid]
                        weights=pd.to_numeric(part[wkey],errors="coerce").to_numpy(dtype=float)
                        values=pd.to_numeric(part[target],errors="coerce").to_numpy(dtype=float)
                        valid=np.isfinite(weights)&np.isfinite(values)&(weights>0)
                        weights,values=weights[valid],values[valid]
                        ess=kish_ess(weights)
                        baseline_values=[]
                        for fold_id in part.loc[valid,"fold_id"].astype(str):
                            fit=train_models.get((branch,fold_id,k,iid,horizon),{})
                            baseline_values.append(fit.get("baseline",np.nan))
                        baselines=np.asarray(baseline_values,dtype=float)
                        delta=(float(np.dot(weights,values-baselines)/weights.sum())
                               if len(weights) and np.isfinite(baselines).all() else np.nan)
                        record={"branch":branch,"k":k,"target_instrument_id":iid,"target_horizon":horizon,
                                "state":state,"period":period,"kish_ess":ess,
                                "conditional_excess_mean":delta,"period_support_pass":bool(ess>=ESS_MINIMUM)}
                        source_rows.append(record); all_diagnostics.append(record)
                diag=pd.DataFrame(all_diagnostics)
                support_by_state=diag.groupby("state").period_support_pass.sum()
                support_pass=bool(len(support_by_state)==k and (support_by_state>=MIN_SUPPORTED_PERIODS).all())
                supported=diag[diag.period_support_pass & diag.conditional_excess_mean.notna()]
                effects=supported.groupby("period").conditional_excess_mean.mean()
                pos=int((effects>0).sum()); neg=int((effects<0).sum())
                direction=max(pos,neg)>=MIN_SAME_DIRECTION_PERIODS
                contributions=(supported.assign(contribution=supported.kish_ess*
                                supported.conditional_excess_mean.clip(lower=0))
                               .groupby("period").contribution.sum())
                total=float(contributions.sum())
                max_share=float(contributions.max()/total) if total>0 else 0.0
                concentration=max_share<=MAX_POSITIVE_CONTRIBUTION_SHARE
                model_sq=[]; baseline_sq=[]
                for fold_id,part in frame[(frame.period=="2024_onward")&target_valid].groupby("fold_id"):
                    fit=train_models.get((branch,str(fold_id),k,iid,horizon),{})
                    if fit.get("status")!="FITTED" or fit.get("beta") is None: continue
                    names=fit["feature_names"]
                    x=part[names].to_numpy(dtype=float)
                    y=pd.to_numeric(part[target],errors="coerce").to_numpy(dtype=float)
                    valid=np.isfinite(x).all(axis=1)&np.isfinite(y)
                    if not valid.any(): continue
                    pred=fit["beta"][0]+x[valid]@fit["beta"][1:]
                    model_sq.extend((y[valid]-pred)**2)
                    baseline_sq.extend((y[valid]-float(fit["baseline"]))**2)
                model_mse=float(np.mean(model_sq)) if model_sq else np.nan
                baseline_mse=float(np.mean(baseline_sq)) if baseline_sq else np.nan
                degradation=model_mse/baseline_mse-1 if np.isfinite(model_mse) and np.isfinite(baseline_mse) and baseline_mse>0 else np.nan
                mse_pass=bool(np.isfinite(degradation) and degradation<=MAX_2024_RELATIVE_MSE_DEGRADATION)
                cell_rows.append({"branch":branch,"k":k,"target_instrument_id":iid,"target_horizon":horizon,
                                  "state_support_pass":support_pass,"supported_states":int((support_by_state>=MIN_SUPPORTED_PERIODS).sum()),
                                  "state_count":k,"positive_direction_periods":pos,"negative_direction_periods":neg,
                                  "direction_consistency_pass":direction,"max_positive_contribution_share":max_share,
                                  "positive_contribution_concentration_pass":concentration,
                                  "2024_model_mse":model_mse,"2024_baseline_mse":baseline_mse,
                                  "2024_relative_mse_degradation":degradation,"2024_degradation_pass":mse_pass,
                                  "target_cell_stability_pass":bool(support_pass and direction and concentration and mse_pass)})
    return pd.DataFrame(source_rows),pd.DataFrame(cell_rows)
