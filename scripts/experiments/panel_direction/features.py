import numpy as np
import pandas as pd
from .config import ALL_FEATURES, FEATURE_DEFINITIONS, FEATURE_MIN_COVERAGE

def _mad(x):
    a=np.asarray(x,float); a=a[np.isfinite(a)]
    return float(np.median(np.abs(a-np.median(a)))) if len(a) else np.nan

def _cohort_return(prices,names,pos,a,b):
    i0=pos-a; i1=pos-b
    if i0<0: return np.nan
    p0=prices.iloc[i0][names].astype(float); p1=prices.iloc[i1][names].astype(float)
    ok=p0.notna() & p1.notna() & p0.gt(0) & p1.gt(0)
    x=p0[ok]/p1[ok]-1
    return float(x.mean()) if len(x)>=np.ceil(len(names)*FEATURE_MIN_COVERAGE) and len(x) else np.nan

def _cohort_stat(prices,names,pos,window,fn):
    start=pos-window
    if start<0: return np.nan
    p0=prices.iloc[start][names].astype(float); p1=prices.iloc[pos][names].astype(float)
    ok=p0.notna() & p1.notna() & p0.gt(0) & p1.gt(0)
    x=p1[ok]/p0[ok]-1
    if len(x)<np.ceil(len(names)*FEATURE_MIN_COVERAGE) or not len(x): return np.nan
    return fn(x.to_numpy())

def _panel_return_series(membership,returns):
    rows=[]
    for date,cohort in membership.groupby("tradedate",sort=True):
        names=[s for s in cohort.secid.tolist() if s in returns.columns]
        x=np.expm1(returns.loc[date,names].astype(float)).replace([np.inf,-np.inf],np.nan).dropna() if names and date in returns.index else pd.Series(dtype=float)
        value=float(x.mean()) if len(x)>=np.ceil(len(names)*FEATURE_MIN_COVERAGE) and len(x) else np.nan
        rows.append((pd.Timestamp(date),value))
    return pd.Series(dict(rows),name="pit_panel_return").sort_index()

def _rho60(returns,names,pos):
    start=pos-59
    if start<0: return np.nan
    corr=returns.iloc[start:pos+1][names].corr(min_periods=45).to_numpy(float)
    upper=corr[np.triu_indices_from(corr,k=1)]
    upper=upper[np.isfinite(upper)]
    possible=len(names)*(len(names)-1)/2
    return float(upper.mean()) if possible>0 and len(upper)/possible>=.5 and len(upper) else np.nan

def build_features(membership,prices,returns):
    m=membership.copy()
    m["tradedate"]=pd.to_datetime(m["tradedate"]); m["secid"]=m["secid"].astype(str).str.upper()
    if m.duplicated(["tradedate","secid"]).any(): raise ValueError("Duplicate PIT membership date/SECID rows.")
    panel_ret=_panel_return_series(m,returns).reindex(returns.index)
    vol20=panel_ret.rolling(20,min_periods=16).std()*np.sqrt(252)
    vol60=panel_ret.rolling(60,min_periods=48).std()*np.sqrt(252)
    dates=pd.DatetimeIndex(prices.index); posmap={pd.Timestamp(d):i for i,d in enumerate(dates)}
    rows=[]
    for date,cohort in m.groupby("tradedate",sort=True):
        date=pd.Timestamp(date)
        if date not in posmap: continue
        pos=posmap[date]; names=[s for s in cohort.secid.tolist() if s in prices.columns]
        if not names: continue
        row={"date":date,"cohort_n":len(names)}
        row["r_0_5"]=_cohort_return(prices,names,pos,0,5)
        row["r_5_20"]=_cohort_return(prices,names,pos,5,20)
        row["r_20_60"]=_cohort_return(prices,names,pos,20,60)
        row["r_60_120"]=_cohort_return(prices,names,pos,60,120)
        row["dd240"]=np.nan
        # Mean constituent drawdown from each constituent's trailing 240-session high.
        start=pos-239
        if start>=0:
            hist=prices.iloc[start:pos+1][names]; high=hist.max(axis=0,skipna=True)
            cur=prices.iloc[pos][names]; ok=cur.notna() & high.notna() & cur.gt(0) & high.gt(0)
            dd=cur[ok]/high[ok]-1
            row["dd240"]=float(dd.mean()) if len(dd)>=np.ceil(len(names)*FEATURE_MIN_COVERAGE) else np.nan
        row["b20"]=_cohort_stat(prices,names,pos,20,lambda x: np.mean(x>0))
        histret=returns.iloc[max(0,pos-59):pos+1][names]
        mads=histret.apply(lambda x:_mad(x.to_numpy()) if x.notna().sum()>=np.ceil(len(names)*FEATURE_MIN_COVERAGE) else np.nan,axis=1)
        ref=float(mads.median()) if mads.notna().sum()>=48 else np.nan
        curmad=float(mads.iloc[-1]) if len(mads) else np.nan
        row["s_xs"]=float(np.log(curmad/ref)) if np.isfinite(curmad) and curmad>0 and np.isfinite(ref) and ref>0 else np.nan
        row["v60"]=float(vol60.get(date,np.nan))
        v20=float(vol20.get(date,np.nan)); v60=float(vol60.get(date,np.nan))
        row["v20_60"]=v20/v60 if np.isfinite(v20) and np.isfinite(v60) and v60>0 else np.nan
        row["down_share60"]=_cohort_stat(prices,names,pos,60,lambda x: np.square(np.minimum(x,0)).sum()/np.square(x).sum() if np.square(x).sum()>0 else np.nan)
        row["qs20"]=_cohort_stat(prices,names,pos,20,lambda x: np.quantile(x,.9)-np.quantile(x,.1))
        row["rho60"]=_rho60(returns,names,pos)
        rows.append(row)
    return pd.DataFrame(rows).sort_values("date").reset_index(drop=True)

def feature_audit(features):
    rows=[]; n=len(features)
    for name in ALL_FEATURES:
        s=pd.to_numeric(features[name],errors="coerce"); x=s[np.isfinite(s)]
        family,provenance,rationale=FEATURE_DEFINITIONS[name]
        rows.append({"feature":name,"family":family,"provenance":provenance,"rationale":rationale,
            "n_rows":n,"n_valid":len(x),"missing_share":1-len(x)/n if n else np.nan,
            "mean":x.mean() if len(x) else np.nan,"std":x.std() if len(x)>1 else np.nan,
            "min":x.min() if len(x) else np.nan,"median":x.median() if len(x) else np.nan,
            "max":x.max() if len(x) else np.nan})
    return pd.DataFrame(rows)
