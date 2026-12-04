from __future__ import annotations
import numpy as np
import pandas as pd


def block_bootstrap_mean(x, block, reps=1000, seed=20261204):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if not len(x): return {"mean":np.nan,"ci_low":np.nan,"ci_high":np.nan,"p_one_sided":np.nan}
    rng=np.random.default_rng(seed); n=len(x); k=int(np.ceil(n/block)); vals=[]
    for _ in range(reps):
        starts=rng.integers(0,n,size=k)
        sample=np.concatenate([x[(s+np.arange(block))%n] for s in starts])[:n]
        vals.append(sample.mean())
    vals=np.asarray(vals); observed=x.mean()
    return {"mean":float(observed),"ci_low":float(np.quantile(vals,.025)),"ci_high":float(np.quantile(vals,.975)),
            "p_one_sided":float((1+(vals<=0).sum())/(reps+1))}


def holm_adjust(pvalues):
    p=np.asarray(pvalues,float); n=len(p); order=np.argsort(p); adj=np.empty(n); running=0
    for rank,idx in enumerate(order):
        running=max(running,(n-rank)*p[idx]); adj[idx]=min(1,running)
    return adj


def paired_daily_bootstrap(a,b,block,reps=1000,seed=20261204):
    x=np.asarray(a,float)-np.asarray(b,float); x=x[np.isfinite(x)]
    rng=np.random.default_rng(seed); n=len(x); k=int(np.ceil(n/block)); vals=[]
    for _ in range(reps):
        starts=rng.integers(0,n,size=k)
        sample=np.concatenate([x[(s+np.arange(block))%n] for s in starts])[:n]
        vals.append(sample.mean()*252)
    return {"annualized_mean_difference":float(x.mean()*252),
            "ci_low":float(np.quantile(vals,.025)),"ci_high":float(np.quantile(vals,.975))}
