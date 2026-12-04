from __future__ import annotations

import numpy as np
import pandas as pd
from .config import DOWN_THRESHOLD, UP_THRESHOLD, WEIGHTS


def quintile_weights(signal: pd.DataFrame, forecasts: pd.DataFrame | None, model: str="logistic",
                     randomize: bool=False, rng: np.random.Generator | None=None, model: str="logistic") -> pd.Series:
    s=signal.sort_values("rs_rank").copy()
    if len(s)!=10 or s.secid.nunique()!=10: raise ValueError("Expected ten unique RS TOP10 names.")
    q=pd.to_numeric(s.rv_quintile,errors="coerce").fillna(1).astype(int).clip(1,5).to_numpy()
    p=np.full(10,np.nan)
    if forecasts is not None and not forecasts.empty:
        f=forecasts.loc[forecasts.model.eq(model)].set_index("secid")
        p=np.array([f.p_up.get(t,np.nan) for t in s.secid.astype(str)])
    decisions=np.zeros(10,dtype=int)
    decisions[p>=UP_THRESHOLD]=1
    decisions[p<=DOWN_THRESHOLD]=-1
    if randomize:
        if rng is None: raise ValueError("RNG required for matched random control")
        decisions=rng.permutation(decisions)
    q_adj=np.where(decisions==1,np.minimum(5,q+1),np.where(decisions==-1,np.maximum(1,q-1),q))
    w=np.array([WEIGHTS[int(x)] for x in q_adj],dtype=float)
    return pd.Series(w,index=s.secid.astype(str).tolist())


def equal_rs_weights(signal: pd.DataFrame) -> pd.Series:
    return pd.Series(.1,index=signal.sort_values("rs_rank").secid.astype(str).tolist(),dtype=float)
