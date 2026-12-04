from __future__ import annotations

import numpy as np
import pandas as pd


def simulate(prices_returns: pd.DataFrame, signals: pd.DataFrame, schedule: list[pd.Timestamp],
             forecasts: pd.DataFrame | None, mode: str, seed: int=20261204, model: str="logistic") -> pd.DataFrame:
    """Fixed quantities/cash between rebalance closes; benchmark and dynamic share same calendar."""
    from .actions import equal_rs_weights, quintile_weights
    rng=np.random.default_rng(seed)
    sig={pd.Timestamp(d):g.sort_values("rs_rank") for d,g in signals.groupby("date")}
    fcast={} if forecasts is None else {pd.Timestamp(d):g for d,g in forecasts.groupby("date")}
    dates=prices_returns.index
    if not schedule: return pd.DataFrame()
    start=dates.get_loc(pd.Timestamp(schedule[0]))
    names=prices_returns.columns.astype(str).tolist()
    qty=np.zeros(len(names)); cash=1.0; nav=1.0
    out=[]
    first=sig[pd.Timestamp(schedule[0])]
    w=equal_rs_weights(first) if mode=="rs" else quintile_weights(first,fcast.get(pd.Timestamp(schedule[0])),randomize=(mode=="random"),rng=rng,model=model)
    for t,v in w.items(): qty[names.index(t)]=v
    cash=1-float(w.sum())
    reb=set(pd.Timestamp(x) for x in schedule)
    for i in range(start+1,len(dates)):
        d=dates[i]; prev=nav
        held=np.flatnonzero(qty>0); r=prices_returns.iloc[i,held].to_numpy(float)
        valid=bool(np.isfinite(r).all())
        if valid:
            qty[held]*=(1+r); nav=float(qty.sum()+cash)
            daily=nav/prev-1 if prev else np.nan
        else: daily=np.nan
        out.append({"date":d,"return":daily,"valid":valid,"invested":float(qty.sum()/nav) if nav else 0,
                    "cash":float(cash/nav) if nav else 0,"nav":nav})
        if d in reb and d in sig:
            g=sig[d]
            w=equal_rs_weights(g) if mode=="rs" else quintile_weights(g,fcast.get(d),randomize=(mode=="random"),rng=rng,model=model)
            qty[:]=0
            for t,v in w.items(): qty[names.index(t)]=float(v)*nav
            cash=(1-float(w.sum()))*nav
    return pd.DataFrame(out)


def metrics(path: pd.DataFrame) -> dict:
    if path.empty or not path.valid.all(): return {"valid":False,"n":int(len(path))}
    r=path["return"].astype(float); wealth=(1+r).cumprod(); years=len(r)/252
    std=r.std(ddof=1); cagr=wealth.iloc[-1]**(1/years)-1 if years>0 and wealth.iloc[-1]>0 else np.nan
    dd=wealth/wealth.cummax()-1
    return {"valid":True,"n":len(r),"ending_wealth":float(wealth.iloc[-1]),"cagr":float(cagr),
      "annualized_vol":float(std*np.sqrt(252)),"max_drawdown":float(dd.min()),
      "sharpe":float(r.mean()/std*np.sqrt(252)) if std>0 else np.nan,
      "calmar":float(cagr/abs(dd.min())) if dd.min()<0 else np.nan,
      "mean_invested":float(path.invested.mean()),"mean_cash":float(path.cash.mean())}
