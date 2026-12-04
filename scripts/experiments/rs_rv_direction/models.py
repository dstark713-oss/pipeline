from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .config import MIN_TRAIN_SESSIONS, PURGE_SESSIONS


def walk_forward_predictions(panel: pd.DataFrame, targets: pd.DataFrame, calendar: pd.DatetimeIndex,
                            rebalance_dates: list[pd.Timestamp], selected: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    feature_cols = [c for c in panel.columns if c not in {"date","secid"}]
    dataset = panel.merge(targets, on=["date","secid"], how="inner", validate="one_to_one")
    dataset = dataset.replace([np.inf,-np.inf],np.nan)
    positions = {pd.Timestamp(d):i for i,d in enumerate(calendar)}
    rows=[]; score_rows=[]
    for date in rebalance_dates:
        date=pd.Timestamp(date)
        if date not in positions: continue
        pos=positions[date]
        cutoff_pos=pos-PURGE_SESSIONS
        if cutoff_pos<=0: continue
        cutoff=calendar[cutoff_pos]
        train=dataset.loc[dataset.date < cutoff].copy()
        test=panel.loc[panel.date.eq(date)].copy()
        if len(train)<1000 or train.date.nunique()<MIN_TRAIN_SESSIONS or test.empty: continue
        # Drop columns entirely missing in the training fold; no test-driven feature selection.
        usable=[c for c in feature_cols if train[c].notna().any()]
        train=train.dropna(subset=["label_up","target_log_rv_ratio"])
        if train["label_up"].nunique()<2 or not usable: continue
        Xtr=train[usable]; ytr=train.label_up.astype(int)
        Xte=test[usable]
        prevalence=float(ytr.mean())
        logit=make_pipeline(SimpleImputer(strategy="median",add_indicator=True),StandardScaler(),LogisticRegression(C=.1,max_iter=500,class_weight=None))
        gb=make_pipeline(SimpleImputer(strategy="median",add_indicator=True),HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=7,l2_regularization=2.0,learning_rate=.05,random_state=20261204))
        logit.fit(Xtr,ytr); gb.fit(Xtr,ytr)
        for model_name,model in (("logistic",logit),("gb",gb)):
            p=model.predict_proba(Xte)[:,1]
            for secid,prob in zip(test.secid.astype(str),p):
                rows.append({"date":date,"secid":secid,"model":model_name,"p_up":float(prob),"prevalence_p":prevalence})
        # score on all current eligible TOP50 rows, not just selected RS constituents
        ytest=targets.loc[targets.date.eq(date)].set_index("secid")
        for model_name,model in (("logistic",logit),("gb",gb)):
            pred=model.predict_proba(Xte)[:,1]
            aligned=test[["secid"]].copy(); aligned["p"]=pred
            aligned=aligned.merge(ytest[["label_up"]],left_on="secid",right_index=True,how="inner")
            if not aligned.empty:
                score_rows.append({"date":date,"model":model_name,"n":len(aligned),
                    "brier":float(np.mean((aligned.p-aligned.label_up)**2)),
                    "baseline_brier":float(np.mean((prevalence-aligned.label_up)**2)),
                    "prevalence":prevalence})
    return pd.DataFrame(rows),pd.DataFrame(score_rows)
