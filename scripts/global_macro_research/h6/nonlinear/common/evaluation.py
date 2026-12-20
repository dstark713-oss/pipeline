from __future__ import annotations

import numpy as np
import pandas as pd


def _metrics(y, p):
    p = np.clip(np.asarray(p, float), 1e-12, 1.0)
    p /= p.sum(axis=1, keepdims=True)
    y = np.asarray(y, int)
    onehot = np.eye(p.shape[1])[y]
    brier = np.mean((p[:, 1] - (y == 1)) ** 2) if p.shape[1] == 2 else np.mean(np.sum((p-onehot)**2, axis=1))
    return {"n": len(y), "log_loss": float(-np.mean(np.log(p[np.arange(len(y)), y]))),
            "brier": float(brier), "accuracy": float(np.mean(np.argmax(p, axis=1) == y))}


def evaluate_predictions(pred: pd.DataFrame):
    rows = []
    if pred.empty:
        return pd.DataFrame()
    for keys, g in pred.groupby(["model", "instrument_id", "horizon", "target_type"], sort=True):
        model = _metrics(g.actual_class, g[[f"p_model_{i}" for i in range(2 if keys[3]=="binary" else 5)]].to_numpy())
        base = _metrics(g.actual_class, g[[f"p_climatology_{i}" for i in range(2 if keys[3]=="binary" else 5)]].to_numpy())
        rows.append({"model":keys[0],"instrument_id":keys[1],"horizon":keys[2],"target_type":keys[3],
                     "n_oos":model["n"],"model_log_loss":model["log_loss"],
                     "climatology_log_loss":base["log_loss"],
                     "log_loss_improvement":base["log_loss"]-model["log_loss"],
                     "model_brier":model["brier"],"climatology_brier":base["brier"],
                     "model_accuracy":model["accuracy"],"climatology_accuracy":base["accuracy"]})
    return pd.DataFrame(rows)


def period_robustness(pred: pd.DataFrame):
    rows=[]
    if pred.empty: return pd.DataFrame()
    dates=pd.to_datetime(pred.decision_date)
    labels=np.select([dates < "2020-01-01", dates < "2022-01-01", dates < "2024-01-01"],
                     ["pre_2020","2020_2021","2022_2023"], default="2024_plus")
    work=pred.copy(); work["period"]=labels
    for keys,g in work.groupby(["model","instrument_id","horizon","target_type","period"],sort=True):
        nclass=2 if keys[3]=="binary" else 5
        y=g.actual_class.to_numpy(int)
        mp=g[[f"p_model_{i}" for i in range(nclass)]].to_numpy(float)
        cp=g[[f"p_climatology_{i}" for i in range(nclass)]].to_numpy(float)
        ml=_metrics(y,mp)["log_loss"]; cl=_metrics(y,cp)["log_loss"]
        rows.append({"model":keys[0],"instrument_id":keys[1],"horizon":keys[2],
                     "target_type":keys[3],"period":keys[4],"n":len(g),
                     "model_log_loss":ml,"climatology_log_loss":cl,
                     "improvement":cl-ml,"relative_degradation":(ml/cl-1.0) if cl>0 else np.nan})
    return pd.DataFrame(rows)


def robustness_gates(periods: pd.DataFrame):
    rows=[]
    if periods.empty: return pd.DataFrame()
    keys=["model","instrument_id","horizon","target_type"]
    for key,g0 in periods.groupby(keys,sort=True):
        g=g0.loc[g0.n.ge(40)]
        positive_rows=g.loc[g.improvement.gt(0)].copy()
        positive=float((positive_rows.improvement*positive_rows.n).sum())
        largest=float((positive_rows.improvement*positive_rows.n).max()) if not positive_rows.empty else 0.0
        share=largest/positive if positive>0 else 1.0
        post=g0.loc[g0.period.eq("2024_plus")]
        post_ok=not post.empty and int(post.iloc[0].n)>=60 and float(post.iloc[0].relative_degradation)<=0.05
        material_bad=int(g.relative_degradation.gt(0.05).sum())
        passed=(len(g)>=3 and int(g.improvement.gt(0).sum())>=2 and material_bad<=1
                and share<=0.60 and post_ok)
        rows.append({"model":key[0],"instrument_id":key[1],"horizon":key[2],"target_type":key[3],
                     "evaluable_periods":len(g),"positive_periods":int(g.improvement.gt(0).sum()),
                     "materially_bad_periods":material_bad,"max_positive_period_share":share,
                     "post_2024_n":int(post.iloc[0].n) if not post.empty else 0,
                     "post_2024_relative_degradation":float(post.iloc[0].relative_degradation) if not post.empty else np.nan,
                     "post_2024_pass":post_ok,"robustness_pass":passed})
    return pd.DataFrame(rows)
