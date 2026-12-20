from __future__ import annotations

import numpy as np
from scipy.stats import t as student_t


def hac_mean_test(values, max_lag: int):
    x=np.asarray(values,dtype=float); x=x[np.isfinite(x)]; n=len(x)
    if n<max(30,max_lag+5):
        return {"n":n,"mean_effect":float(np.mean(x)) if n else np.nan,
                "hac_se":np.nan,"t_stat":np.nan,"p_value":1.0,"status":"INSUFFICIENT_SUPPORT"}
    mean=float(np.mean(x)); z=x-mean
    gamma0=float(np.dot(z,z)/n); lrv=gamma0
    L=min(max_lag,n-1)
    for lag in range(1,L+1):
        gamma=float(np.dot(z[lag:],z[:-lag])/n)
        lrv += 2.0*(1.0-lag/(L+1.0))*gamma
    se=float(np.sqrt(max(lrv,0.0)/n))
    if not np.isfinite(se) or se<=0:
        stat=float("inf") if mean>0 else 0.0
        p=0.0 if mean>0 else 1.0
    else:
        stat=mean/se; p=float(student_t.sf(stat,df=n-1))
    return {"n":n,"mean_effect":mean,"hac_se":se,"t_stat":float(stat),
            "p_value":p,"status":"OK"}


def apply_fixed_holm(frame):
    out=frame.copy(); p=np.clip(np.nan_to_num(out.p_value.to_numpy(float),nan=1.0),0,1)
    order=np.argsort(p); adjusted=np.ones(len(p)); running=0.0
    for rank,idx in enumerate(order):
        running=max(running,min(1.0,(len(p)-rank)*p[idx])); adjusted[idx]=running
    out["p_holm"]=adjusted; out["significant_holm_05"]=out.p_holm<0.05
    return out
