from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS
from .eda_states_design import build_incremental_hmm_design
from .eda_states_inference import newey_west_joint_test

HORIZONS = (5, 20)
STATE_COUNTS = (2, 3)


def build_hmm_confirmatory_tests(oos_frame: pd.DataFrame, train_baselines: dict,
                                 branch: str) -> pd.DataFrame:
    if branch not in {"HMM-A", "HMM-B"}:
        raise ValueError("Unknown HMM branch")
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target_key = f"{iid}__H{horizon}"
            for k in STATE_COUNTS:
                features = [f"src__{source}__K{k}__w_{state}"
                            for source in TARGET_IDS
                            for state in (("high",) if k == 2 else ("mid", "high"))]
                hmm_features = [f"hmm__posterior_state_{state}" for state in range(k-1)]
                y_parts, x_parts, pos_parts = [], [], []
                for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                    baseline = train_baselines.get((fold_id, k, iid, horizon), np.nan)
                    if not np.isfinite(baseline) or target_key not in group:
                        continue
                    selected = group.copy()
                    selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
                    selected = selected[selected[target_key].notna()].dropna(subset=features+hmm_features)
                    if selected.empty:
                        continue
                    design = selected[features+hmm_features].to_numpy(dtype=float)
                    y_parts.append(selected[target_key].to_numpy(dtype=float)-float(baseline))
                    x_parts.append(design)
                    pos_parts.append(selected["decision_index"].to_numpy(dtype=int))
                if y_parts:
                    y, x, positions = np.concatenate(y_parts), np.concatenate(x_parts), np.concatenate(pos_parts)
                    order = np.argsort(positions, kind="mergesort")
                    if len(np.unique(positions)) != len(positions):
                        raise ValueError("Duplicate OOS canonical positions")
                    result = newey_west_joint_test(y[order], x[order], positions[order], lag=horizon-1)
                    if result.get("status") == "TESTED":
                        result["tested_coordinates"] = hmm_features
                        result["control_coordinates"] = features
                        result["degrees_of_freedom"] = k-1
                        # HAC routine tests every supplied column; recompute restriction on HMM terms only.
                        result = _joint_hmm_only(y[order], x[order], positions[order], len(features), horizon-1,
                                                 features, hmm_features)
                else:
                    result = {"status":"NO_OOS_OBSERVATIONS","p_value":1.0,"n_observations":0,
                              "hac_lag":horizon-1,"degrees_of_freedom":k-1}
                rows.append({"test_id":f"{branch}|{iid}|H{horizon}|K{k}","model":branch,
                             "instrument_id":iid,"horizon":horizon,"k":k,
                             "hypothesis_type":"INCREMENTAL_HMM_POSTERIOR",**result})
    out=pd.DataFrame(rows)
    if len(out)!=40 or out.test_id.duplicated().any():
        raise RuntimeError("Each HMM branch must emit exactly 40 unique hypotheses")
    return out


def _joint_hmm_only(y, design, positions, control_count, lag, controls, tested):
    from .eda_states_inference import newey_west_joint_test
    # Fit full OLS, then calculate HAC covariance and Wald restriction for the final K-1 coefficients.
    x = np.column_stack([np.ones(len(y)), design])
    n,p=x.shape
    if n<=p or np.linalg.matrix_rank(x)<p:
        return {"status":"RANK_DEFICIENT_DESIGN","p_value":1.0,"n_observations":int(n),
                "hac_lag":int(lag),"degrees_of_freedom":len(tested)}
    inv=np.linalg.inv(x.T@x); beta=inv@(x.T@y)
    scores=x*(y-x@beta)[:,None]; meat=scores.T@scores
    for d in range(1,lag+1):
        right=np.searchsorted(positions,positions+d)
        valid=right<len(positions)
        left=np.flatnonzero(valid); right=right[valid]
        exact=positions[right]==positions[left]+d
        left,right=left[exact],right[exact]
        if len(left):
            cross=scores[left].T@scores[right]
            meat+=(1-d/(lag+1.0))*(cross+cross.T)
    cov=inv@meat@inv
    idx=np.arange(p-len(tested),p)
    sub=cov[np.ix_(idx,idx)]
    if not np.isfinite(sub).all() or np.linalg.matrix_rank(sub)<len(idx):
        return {"status":"SINGULAR_HAC_COVARIANCE","p_value":1.0,"n_observations":int(n),
                "hac_lag":int(lag),"degrees_of_freedom":len(idx)}
    stat=max(float(beta[idx]@np.linalg.solve(sub,beta[idx])),0.0)
    from scipy.stats import chi2
    return {"status":"TESTED","test_statistic":stat,"degrees_of_freedom":len(idx),
            "p_value":float(chi2.sf(stat,len(idx))),"n_observations":int(n),
            "n_parameters":int(p),"hac_lag":int(lag),
            "coefficients":beta[1:].tolist(),"tested_coefficients":beta[idx].tolist(),
            "control_coordinates":controls,"tested_coordinates":tested}
