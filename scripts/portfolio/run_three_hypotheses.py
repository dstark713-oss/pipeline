from __future__ import annotations
import json, math, sqlite3, sys
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scripts.experiments.stock_picking.config import ADJUSTED_DB_PATH, PANEL_PATH
from scripts.experiments.stock_picking.data import load_panel, load_price_history
from scripts.experiments.stock_picking.targets import build_targets
PRED=ROOT/"data/interim/stock_picking/models/combined_model_predictions.parquet"
MACRO=ROOT/"data/gm_dataset/global_macro_decision_panel.sqlite"
REPORT=ROOT/"docs/portfolio/three_hypotheses_2026-12-09.md"
JSON_OUT=ROOT/"data/portfolio_research/three_hypotheses_2026-12-09.json"
REPS=2000; BLOCK=20; SEED=20261209
UNIVERSE=("SP500_INDEX","NASDAQ100_INDEX","BTCUSDT_SPOT","ETHUSDT_SPOT","IMOEX","RGBI","CNYRUB_TOM")
HORIZONS=(1,5,20)

def nw(x,lags=20):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; n=len(x)
    if n<3: return {"n":n,"mean":float(x.mean()) if n else np.nan,"se":np.nan,"p":np.nan,"lower":np.nan,"upper":np.nan}
    z=x-x.mean(); v=float(z@z/n)
    for k in range(1,min(lags,n-1)+1): v+=2*(1-k/(min(lags,n-1)+1))*float(z[k:]@z[:-k]/n)
    se=math.sqrt(max(v,0)/n); t=x.mean()/se if se>0 else np.nan
    return {"n":n,"mean":float(x.mean()),"se":se,"p":math.erfc(abs(t)/math.sqrt(2)) if np.isfinite(t) else np.nan,
            "lower":float(x.mean()-1.96*se),"upper":float(x.mean()+1.96*se)}

def boot(x,seed):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; n=len(x)
    if n<5:return {"lower":np.nan,"upper":np.nan,"positive_share":np.nan}
    rng=np.random.default_rng(seed); b=min(BLOCK,n); k=math.ceil(n/b)
    ix=(rng.integers(0,n,(REPS,k))[:,:,None]+np.arange(b)[None,None,:])%n
    m=x[ix.reshape(REPS,-1)[:,:n]].mean(axis=1); lo,hi=np.quantile(m,[.025,.975])
    return {"lower":float(lo),"upper":float(hi),"positive_share":float((m>0).mean())}

def boot_contrast(values, state, seed):
    y=np.asarray(values,float); a=np.asarray(state,bool); n=len(y)
    if n<20:return {"lower":np.nan,"upper":np.nan,"positive_share":np.nan}
    rng=np.random.default_rng(seed); b=min(BLOCK,n); k=math.ceil(n/b)
    starts=rng.integers(0,n,(REPS,k))
    ix=(starts[:,:,None]+np.arange(b)[None,None,:])%n
    ix=ix.reshape(REPS,-1)[:,:n]
    yy=y[ix]; aa=a[ix]
    na=aa.sum(axis=1); nb=n-na
    ma=np.divide((yy*aa).sum(axis=1),na,out=np.full(REPS,np.nan),where=na>0)
    mb=np.divide((yy*(~aa)).sum(axis=1),nb,out=np.full(REPS,np.nan),where=nb>0)
    d=(ma-mb); d=d[np.isfinite(d)]
    if len(d)<REPS*.95:return {"lower":np.nan,"upper":np.nan,"positive_share":np.nan}
    lo,hi=np.quantile(d,[.025,.975])
    return {"lower":float(lo),"upper":float(hi),"positive_share":float((d>0).mean())}

def json_safe(x):
    if isinstance(x,dict): return {str(k):json_safe(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [json_safe(v) for v in x]
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(np.floating,float)):
        return float(x) if np.isfinite(x) else None
    if isinstance(x,(np.bool_,)): return bool(x)
    return x

def holm(items):
    valid=sorted([(i,float(x["p"])) for i,x in enumerate(items) if np.isfinite(x.get("p",np.nan))],key=lambda z:z[1])
    out=[np.nan]*len(items); running=0.; m=len(valid)
    for rank,(i,p) in enumerate(valid):
        running=max(running,min(1.,(m-rank)*p)); out[i]=running
    for i,x in enumerate(items): x["holm_p"]=float(out[i]) if np.isfinite(out[i]) else np.nan

def portfolio_exposure(n_kept, slots=10):
    """Fraction of the original equal-weight TOP10 allocation still invested in equities."""
    return np.asarray(n_kept,dtype=float)/float(slots)

def mdd(r):
    r=np.asarray(r,float); r=r[np.isfinite(r)]
    if not len(r):return np.nan
    nav=np.cumprod(1+r); peak=np.maximum.accumulate(np.r_[1.,nav])[1:]
    return float(np.min(nav/peak-1))

def load_sbmm_close(calendar):
    """Read SBMM directly across MOEX boards; the equity loader intentionally limits itself to TQBR/EQBR."""
    conn=sqlite3.connect(ADJUSTED_DB_PATH.resolve().as_uri()+"?mode=ro",uri=True)
    try:
        conn.execute("PRAGMA query_only=ON")
        bars=pd.read_sql_query(
            """SELECT tradedate,boardid,adjusted_close FROM adjusted_daily_bars
               WHERE secid='SBMM' ORDER BY tradedate,boardid""",conn)
    finally:
        conn.close()
    if bars.empty:return pd.Series(np.nan,index=calendar,dtype=float)
    bars["tradedate"]=pd.to_datetime(bars.tradedate,errors="coerce")
    bars["adjusted_close"]=pd.to_numeric(bars.adjusted_close,errors="coerce")
    priority={"TQTF":0,"TQBR":1,"EQBR":2}
    bars["_priority"]=bars.boardid.astype(str).str.upper().map(priority).fillna(999)
    bars=bars.dropna(subset=["tradedate","adjusted_close"]).loc[lambda x:x.adjusted_close.gt(0)]
    bars=bars.sort_values(["tradedate","_priority","boardid"],kind="mergesort").drop_duplicates("tradedate")
    series=bars.set_index("tradedate")["adjusted_close"].astype(float)
    return series.reindex(calendar)

def h4(panel,close,calendar,sbmm_close):
    if not PRED.exists():return {"status":"BLOCKED","reason":"Ridge predictions Parquet missing"}
    p=pd.read_parquet(PRED)
    req={"formation_date","secid","horizon","target","fold_id","algorithm","prediction"}
    if req-set(p):return {"status":"BLOCKED","reason":f"Prediction columns missing: {sorted(req-set(p))}"}
    p["formation_date"]=pd.to_datetime(p.formation_date); p["secid"]=p.secid.astype(str).str.upper(); p["fold_id"]=p.fold_id.astype(str)
    p["prediction"]=pd.to_numeric(p.prediction,errors="coerce")
    p["horizon"]=pd.to_numeric(p.horizon,errors="coerce")
    p=p.loc[p.horizon.eq(20)&p.target.astype(str).str.upper().eq("B")&
            p.algorithm.astype(str).str.lower().eq("ridge")&p.prediction.notna()].copy()
    if p.empty:return {"status":"BLOCKED","reason":"No Ridge Target B H20 predictions"}
    expected={"wf1","wf2","wf3","wf4","final_lockbox"}
    missing_folds=expected-set(p["fold_id"].unique())
    if missing_folds:return {"status":"BLOCKED","reason":f"Ridge artifact missing required folds: {sorted(missing_folds)}"}
    t=build_targets(panel,close,calendar,horizons=(20,))[["formation_date","secid","forward_log_return"]]
    rv=close.pct_change(fill_method=None).rolling(60,min_periods=60).std()*np.sqrt(252)
    members=panel[["tradedate","secid"]].drop_duplicates().rename(columns={"tradedate":"formation_date"})
    rvlong=rv.rename_axis(index="formation_date",columns="secid").stack().rename("rv60").reset_index()
    vol=members.merge(rvlong,on=["formation_date","secid"],how="inner",validate="one_to_one")
    vol["vol_pct"]=vol.groupby("formation_date")["rv60"].rank(pct=True)
    counts=vol.groupby("formation_date")["secid"].transform("count")
    vol=vol.loc[counts.ge(20),["formation_date","secid","vol_pct"]]
    p=p.sort_values(["fold_id","formation_date","prediction","secid"],
                    ascending=[True,True,False,True],kind="mergesort")
    p=p.drop_duplicates(["fold_id","formation_date","secid"])
    p["_rank"]=p.groupby(["fold_id","formation_date"]).cumcount()
    p=p.loc[p["_rank"].lt(10)].drop(columns="_rank")
    g=p.merge(t,on=["formation_date","secid"],how="left",validate="one_to_one")
    g=g.merge(vol,on=["formation_date","secid"],how="left",validate="one_to_one")
    g=g.dropna(subset=["forward_log_return","vol_pct"])
    g["simple_return"]=np.expm1(g["forward_log_return"].astype(float))
    sbmm_available=sbmm_close.notna().sum()>100
    if sbmm_available:
        sbmm_h20=sbmm_close.shift(-20)/sbmm_close-1.0
        g["sbmm_h20"]=g["formation_date"].map(sbmm_h20)
        sbmm_coverage=float(g["sbmm_h20"].notna().mean())
        g["sbmm_h20"]=g["sbmm_h20"].fillna(0.0)
    else:
        sbmm_coverage=0.0
        g["sbmm_h20"]=0.0
    g["kept"]=g["vol_pct"].le(.80)
    g["cash_piece"]=g["simple_return"].where(g["kept"],0.0)
    g["full_piece"]=g["simple_return"].where(g["kept"])
    daily=g.groupby(["fold_id","formation_date"],sort=True).agg(
        n_top10=("simple_return","count"),n_kept=("full_piece","count"),
        base=("simple_return","mean"),cash=("cash_piece",lambda x:x.sum()/10.0),
        full=("full_piece","mean"),sbmm_h20=("sbmm_h20","first")).reset_index()
    daily["exposure"]=portfolio_exposure(daily["n_kept"],10)
    daily["cash"]=daily["cash"]+(1.0-daily["exposure"])*daily["sbmm_h20"]
    daily=daily.loc[daily["n_top10"].ge(8)].copy()
    fold_results=[]
    for fold,z in daily.groupby("fold_id",sort=True):
        z=z.rename(columns={"formation_date":"date"}).copy()
        dif=z.cash-z.base; stat=nw(dif); bs=boot(dif,SEED+len(fold_results))
        pos=pd.Series(np.arange(len(calendar)),index=calendar); z["pos"]=z.date.map(pos)
        z=z.dropna(subset=["pos"]).sort_values("pos"); keep=[]; last=-10**9
        for ix,r in z.iterrows():
            if int(r.pos)-last>=20:keep.append(ix);last=int(r.pos)
        path=z.loc[keep]
        base_vol=float(path.base.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 else np.nan
        cash_vol=float(path.cash.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 else np.nan
        full_vol=float(path.full.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 else np.nan
        base_sharpe=float(path.base.mean()/path.base.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 and path.base.std(ddof=1)>0 else np.nan
        cash_sharpe=float(path.cash.mean()/path.cash.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 and path.cash.std(ddof=1)>0 else np.nan
        full_sharpe=float(path.full.mean()/path.full.std(ddof=1)*np.sqrt(252/20)) if len(path)>1 and path.full.std(ddof=1)>0 else np.nan
        base_dd=mdd(path.base); cash_dd=mdd(path.cash); full_dd=mdd(path.full)
        risk_reduction=np.isfinite(cash_vol) and np.isfinite(base_vol) and cash_vol<base_vol and cash_dd>base_dd
        exposure_control=np.isfinite(full_sharpe) and np.isfinite(base_sharpe) and full_sharpe>base_sharpe
        verdict="PASS" if risk_reduction and exposure_control else ("REJECT" if not risk_reduction else "INCONCLUSIVE")
        fold_results.append({"fold":str(fold),"n_dates":len(z),"nonoverlap_periods":len(path),
            "baseline_mean_h20":float(z.base.mean()),"filtered_cash_mean_h20":float(z.cash.mean()),
            "filtered_full_mean_h20":float(z.full.mean()),"mean_exposure":float(z.exposure.mean()),
            "cash_minus_baseline":stat,"bootstrap":bs,"mdd_baseline":base_dd,
            "mdd_filtered_cash":cash_dd,"mdd_filtered_full":full_dd,
            "baseline_ann_vol":base_vol,"cash_ann_vol":cash_vol,"full_ann_vol":full_vol,
            "baseline_sharpe":base_sharpe,"cash_sharpe":cash_sharpe,"full_sharpe":full_sharpe,
            "verdict":verdict,"lockbox_consumed":str(fold).lower()=="final_lockbox"})
    if not fold_results:return {"status":"BLOCKED","reason":"No complete Ridge TOP10 / volatility matched dates"}
    wf=[x for x in fold_results if x["fold"].lower().startswith("wf")]
    passed=sum(x["verdict"]=="PASS" for x in wf)
    lock=[x for x in fold_results if x["lockbox_consumed"]]
    overall="PASS" if len(wf)>=3 and passed>=math.ceil(.75*len(wf)) and (not lock or lock[0]["verdict"]!="REJECT") else ("REJECT" if len(wf)>=3 and all(x["verdict"]=="REJECT" for x in wf) else "INCONCLUSIVE")
    return {"status":"OK","verdict":overall,"sbmm_carry_used":bool(sbmm_available),"sbmm_h20_coverage":sbmm_coverage,
            "folds_included":[x["fold"] for x in fold_results],
            "lockbox_policy":"final_lockbox explicitly included and consumed; it is no longer an untouched holdout",
            "results":fold_results}

def obs_lags(conn,dates,instrument,field,maxlag=5):
    """Build strictly-prior lags from the decision panel's PIT feature table.

    The decision panel intentionally does not copy the processed database's
    observations table. Continuity is reconstructed from each feature's exact
    change-start date: a change must start at the immediately prior observed
    close, otherwise a new segment begins.
    """
    q="""SELECT DISTINCT source_observation_date AS observation_date,
       feature_change_start_date,
       feature_return,
       feature_yield_change_bps
       FROM features
       WHERE instrument_id=? AND source_observation_date IS NOT NULL
       ORDER BY source_observation_date"""
    o=pd.read_sql_query(q,conn,params=(instrument,))
    col="feature_return" if field=="return" else "feature_yield_change_bps"
    out=pd.DataFrame({"decision_date":pd.DatetimeIndex(dates)})
    if o.empty:
        for k in range(1,maxlag+1):
            out[f"{instrument}_L{k}"]=np.nan
            out[f"{instrument}_DATE_L{k}"]=pd.NaT
        out[f"{instrument}_AGE"]=np.nan;out[f"{instrument}_OBS_DATE"]=pd.NaT
        return out
    o["observation_date"]=pd.to_datetime(o.observation_date)
    o["feature_change_start_date"]=pd.to_datetime(o.feature_change_start_date,errors="coerce")
    o[col]=pd.to_numeric(o[col],errors="coerce")
    # A valid one-step change must begin at the immediately preceding observed close.
    previous=o.observation_date.shift(1)
    broken=o.feature_change_start_date.ne(previous)
    if len(broken): broken.iloc[0]=False
    o["continuity_segment"]=broken.cumsum().to_numpy()
    od=o.observation_date.to_numpy(dtype="datetime64[ns]")
    dd=out.decision_date.to_numpy(dtype="datetime64[ns]")
    ix=np.searchsorted(od,dd,side="left")-1; safe=np.maximum(ix,0)
    age=(dd-od[safe]).astype("timedelta64[D]").astype(float); valid=(ix>=0)&(age<=4)
    seg=o.continuity_segment.to_numpy(); vals=o[col].to_numpy(float)
    for k in range(1,maxlag+1):
        si=ix-(k-1); ok=valid&(si>=0); ss=np.maximum(si,0); ok &= seg[ss]==seg[safe]
        out[f"{instrument}_L{k}"]=np.where(ok,vals[ss],np.nan)
        out[f"{instrument}_DATE_L{k}"]=pd.to_datetime(np.where(ok,od[ss],np.datetime64("NaT")))
    out[f"{instrument}_AGE"]=np.where(valid,age,np.nan)
    out[f"{instrument}_OBS_DATE"]=pd.to_datetime(np.where(valid,od[safe],np.datetime64("NaT")))
    return out

def macro_features(conn):
    dates=pd.read_sql_query("SELECT decision_date FROM decision_points ORDER BY decision_date",conn)
    dd=pd.DatetimeIndex(pd.to_datetime(dates.decision_date))
    parts=[obs_lags(conn,dd,"BTCUSDT_SPOT","return",3),obs_lags(conn,dd,"ETHUSDT_SPOT","return",3),
           obs_lags(conn,dd,"VIX","return",5),obs_lags(conn,dd,"US10Y","yield",5)]
    f=parts[0]
    for x in parts[1:]:f=f.merge(x,on="decision_date",validate="one_to_one")
    f["vix_5obs"]=np.expm1(np.log1p(f[[f"VIX_L{i}" for i in range(1,6)]].clip(lower=-.999999)).sum(axis=1))
    f["us10y_5obs_bps"]=f[[f"US10Y_L{i}" for i in range(1,6)]].sum(axis=1,min_count=5)
    vh=f[["VIX_OBS_DATE","vix_5obs"]].dropna().drop_duplicates("VIX_OBS_DATE").sort_values("VIX_OBS_DATE")
    yh=f[["US10Y_OBS_DATE","us10y_5obs_bps"]].dropna().drop_duplicates("US10Y_OBS_DATE").sort_values("US10Y_OBS_DATE")
    vh["cut"]=vh.vix_5obs.expanding(min_periods=252).quantile(.8).shift(1)
    yh["cut"]=yh.us10y_5obs_bps.expanding(min_periods=252).quantile(.8).shift(1)
    vmap=vh.set_index("VIX_OBS_DATE")["cut"]; ymap=yh.set_index("US10Y_OBS_DATE")["cut"]
    vcut=f["VIX_OBS_DATE"].map(vmap); ycut=f["US10Y_OBS_DATE"].map(ymap)
    matched_intervals=np.logical_and.reduce([f[f"VIX_DATE_L{k}"].eq(f[f"US10Y_DATE_L{k}"]) for k in range(1,6)])
    valid=f.vix_5obs.notna()&f.us10y_5obs_bps.notna()&vcut.notna()&ycut.notna()&f.VIX_AGE.le(4)&f.US10Y_AGE.le(4)&matched_intervals
    f["stress_state"]=np.nan
    f.loc[valid,"stress_state"]=(f.loc[valid,"vix_5obs"].gt(vcut[valid])&f.loc[valid,"us10y_5obs_bps"].gt(ycut[valid])).astype(float)
    return f

def h5(targets,macro):
    states=macro[["decision_date","stress_state"]]; results=[]; infer=[]
    for inst in UNIVERSE:
      for h in HORIZONS:
        y=targets.loc[targets.instrument_id.eq(inst)&targets.horizon_observations.eq(h)&targets.target_status.eq("OK"),
                      ["decision_date","target_return","target_end_close_date"]].copy()
        y["target_return"]=pd.to_numeric(y.target_return,errors="coerce")
        z=y.merge(states,on="decision_date").dropna(subset=["target_return","stress_state"]).sort_values("decision_date")
        st=z.stress_state.astype(bool).to_numpy(); val=z.target_return.to_numpy(float)
        a=val[st];b=val[~st]
        if len(a)<20 or len(b)<100:
            results.append({"instrument":inst,"horizon":h,"status":"BLOCKED","n_state":len(a),"n_control":len(b)});continue
        pa=st.mean(); inf=np.where(st,(val-a.mean())/pa,-(val-b.mean())/(1-pa))
        s=nw(inf); difference=float(a.mean()-b.mean())
        s.update({"mean":difference,"lower":difference-1.96*s["se"],"upper":difference+1.96*s["se"],
            "p":math.erfc(abs(difference/s["se"])/math.sqrt(2)) if s["se"]>0 else np.nan,
            "mean_state":float(a.mean()),"mean_control":float(b.mean()),
            "difference":difference,"n_state":len(a),"n_control":len(b)})
        bs=boot_contrast(val,st,SEED+len(results))
        item={"instrument":inst,"horizon":h,"status":"OK",**s,"bootstrap":bs}
        results.append(item);infer.append(item)
    holm(infer)
    for x in infer:
        x["verdict"]="PASS" if x["difference"]>0 and x["lower"]>0 and x["bootstrap"]["lower"]>0 and x["holm_p"]<.05 else ("REJECT" if x["difference"]<=0 or x["upper"]<0 else "INCONCLUSIVE")
    return {"status":"OK" if infer else "BLOCKED",
      "state_definition":"VIX 5-observation return AND US10Y 5-observation yield change above their expanding prior-only 80th percentiles; 252-observation warm-up; continuity-safe lags; <=4-day feature age.",
      "results":results}

def fit_ols(tx,ty,vx):
    mu=tx.mean(axis=0); sd=tx.std(axis=0); sd[sd<1e-12]=1
    a=np.column_stack([np.ones(len(tx)),(tx-mu)/sd]); b=np.column_stack([np.ones(len(vx)),(vx-mu)/sd])
    beta,*_=np.linalg.lstsq(a,ty,rcond=None);return b@beta

def h6(targets,macro):
    own={x:f"{x}_L1" for x in UNIVERSE}
    crypto=[f"{x}_L{k}" for x in ("BTCUSDT_SPOT","ETHUSDT_SPOT") for k in range(1,4)]
    results=[];infer=[]
    for inst in UNIVERSE:
      for h in (1,5):
        y=targets.loc[targets.instrument_id.eq(inst)&targets.horizon_observations.eq(h)&targets.target_status.eq("OK"),
                      ["decision_date","target_return","target_end_close_date"]].copy()
        y["target_return"]=pd.to_numeric(y.target_return,errors="coerce")
        y["target_end_close_date"]=pd.to_datetime(y["target_end_close_date"],errors="coerce")
        z=y.merge(macro,on="decision_date",validate="one_to_one")
        base=[own[inst],"VIX_L1","US10Y_L1"]; ext=base+[c for c in crypto if c not in base]
        if any(c not in z for c in ext):
            results.append({"instrument":inst,"horizon":h,"status":"BLOCKED","reason":"lag features absent"});continue
        z=z.dropna(subset=["target_return"]+ext).sort_values("decision_date")
        ds=pd.DatetimeIndex(z.decision_date.unique())
        if len(ds)<500:
            results.append({"instrument":inst,"horizon":h,"status":"BLOCKED","n":len(z),"reason":"<500 complete rows"});continue
        testdates=ds[int(.5*len(ds)):]; chunks=[a for a in np.array_split(testdates,4) if len(a)]; preds=[]
        for fold,chunk in enumerate(chunks,1):
            start=chunk[0]
            # Purge any training label whose actual forward endpoint reaches the test block.
            tr=z.loc[z.target_end_close_date<start]; te=z.loc[z.decision_date.isin(chunk)]
            if len(tr)<200 or te.empty:continue
            pb=fit_ols(tr[base].to_numpy(float),tr.target_return.to_numpy(float),te[base].to_numpy(float))
            pe=fit_ols(tr[ext].to_numpy(float),tr.target_return.to_numpy(float),te[ext].to_numpy(float))
            preds.append(pd.DataFrame({"date":te.decision_date,"actual":te.target_return,"pb":pb,"pe":pe,"fold":fold}))
        if not preds:
            results.append({"instrument":inst,"horizon":h,"status":"BLOCKED","reason":"no valid walk-forward folds"});continue
        o=pd.concat(preds).sort_values("date"); lb=(o.actual-o.pb)**2;le=(o.actual-o.pe)**2;imp=(lb-le).to_numpy(float)
        s=nw(imp); b=boot(imp,SEED+len(results)); den=float(((o.actual-o.actual.mean())**2).sum())
        item={"instrument":inst,"horizon":h,"status":"OK","n_oos":len(o),"folds":int(o.fold.nunique()),
          "rmse_base":float(np.sqrt(lb.mean())),"rmse_extended":float(np.sqrt(le.mean())),
          "oos_r2_base":1-float(lb.sum())/den if den else np.nan,
          "oos_r2_extended":1-float(le.sum())/den if den else np.nan,
          "delta_oos_r2":float((le.sum()-lb.sum())/-den) if den else np.nan,
          "mse_improvement":s,"bootstrap":b}
        results.append(item);infer.append({**s,"p":s["p"]})
        # keep inference object attached to the result for Holm correction
        item["_infer"]=infer[-1]
    holm(infer)
    for x in results:
        if x.get("status")=="OK":
            x["holm_p"]=x.pop("_infer")["holm_p"]
            x["verdict"]="PASS" if x["mse_improvement"]["mean"]>0 and x["mse_improvement"]["lower"]>0 and x["bootstrap"]["lower"]>0 and x["holm_p"]<.05 else ("REJECT" if x["mse_improvement"]["mean"]<=0 or x["delta_oos_r2"]<=0 else "INCONCLUSIVE")
    return {"status":"OK" if infer else "BLOCKED",
      "model":"Expanding OLS: baseline own-market lag1 + VIX lag1 + US10Y lag1; extended adds BTC/ETH lags 1-3. Train-only standardization; first 50% initial history, then four chronological test blocks; purge training labels by their actual target-end close date before each test block.",
      "results":results}

def run():
    required=[PANEL_PATH,ADJUSTED_DB_PATH,PRED,MACRO]; missing=[str(x.relative_to(ROOT)) for x in required if not x.exists()]
    if missing:raise FileNotFoundError("Required local inputs missing: "+", ".join(missing))
    panel=load_panel(PANEL_PATH); names=sorted(panel.secid.astype(str).str.upper().unique())
    close,calendar=load_price_history(ADJUSTED_DB_PATH,names,pd.Timestamp(panel.tradedate.min())-pd.Timedelta(days=400),pd.Timestamp(panel.tradedate.max()))
    sbmm_close=load_sbmm_close(calendar)
    r4=h4(panel,close,calendar,sbmm_close)
    conn=sqlite3.connect(MACRO.resolve().as_uri()+"?mode=ro",uri=True);conn.execute("PRAGMA query_only=ON")
    try:
        targets=pd.read_sql_query("SELECT decision_date,instrument_id,horizon_observations,target_status,target_return,target_end_close_date FROM forward_targets",conn)
        targets["decision_date"]=pd.to_datetime(targets.decision_date)
        targets["target_end_close_date"]=pd.to_datetime(targets.target_end_close_date,errors="coerce")
        macro=macro_features(conn)
        for inst in UNIVERSE:
            if inst not in ("BTCUSDT_SPOT","ETHUSDT_SPOT"):
                macro=macro.merge(obs_lags(conn,pd.DatetimeIndex(macro.decision_date),inst,"return",1),on="decision_date",validate="one_to_one")
        r5=h5(targets,macro);r6=h6(targets,macro)
    finally:conn.close()
    return {"generated_utc":datetime.now(timezone.utc).isoformat(),"h4_volatility_overlay":r4,"h5_macro_state":r5,"h6_crypto_lead_lag":r6,
      "limitations":["final_lockbox included by explicit user instruction and consumed; no longer an untouched holdout.",
      "Macro decision timing is date-based at 00:05 UTC, not verified intraday publication-time certification.",
      "Forward horizons count usable observations, not certified exchange sessions.",
      "No transaction costs, slippage, market impact or executable futures roll model.",
      "H4 residual cash uses the SBMM adjusted-close H20 return when available; if SBMM history is absent, residual cash is marked at zero and the report flags the lower-bound approximation.",
      "No allocation or trade is generated."]}

def render(r):
    L=["# Three-hypothesis research pass — 2026-12-09","",f"- Generated UTC: {r['generated_utc']}",
       "- One invocation. Read-only Parquet/SQLite inputs. NumPy vectorization and matrix least-squares; no compiled loop justified.",
       "","## H4 — Ridge H20 volatility overlay",""]
    a=r["h4_volatility_overlay"]
    if a["status"]!="OK":L += [f"**BLOCKED:** {a['reason']}"]
    else:
        L += [f"- Folds: {', '.join(a['folds_included'])}.",f"- Lockbox: {a['lockbox_policy']}",
          f"- SBMM residual-cash carry available: {a['sbmm_carry_used']}; valid H20 coverage: {a['sbmm_h20_coverage']:.1%}.",
          "- Remove Ridge TOP10 names in the highest 20% realized-volatility rank of the date's PIT TOP50. Cash filter retains original 10% weights; full filter renormalizes survivors.",
          "","| Fold | Dates | Non-overlap H20 | Baseline mean | Cash-filter mean | Full-filter mean | Exposure | Base Sharpe | Cash Sharpe | Full Sharpe | Baseline MDD | Cash MDD | Full MDD | Verdict |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        L.append(f"- H4 overall gate: **{a['verdict']}**.")
        for x in a["results"]:
            L.append(f"| {x['fold']} | {x['n_dates']} | {x['nonoverlap_periods']} | {x['baseline_mean_h20']:.3%} | {x['filtered_cash_mean_h20']:.3%} | {x['filtered_full_mean_h20']:.3%} | {x['mean_exposure']:.1%} | {x['baseline_sharpe']:.3f} | {x['cash_sharpe']:.3f} | {x['full_sharpe']:.3f} | {x['mdd_baseline']:.1%} | {x['mdd_filtered_cash']:.1%} | {x['mdd_filtered_full']:.1%} | {x['verdict']} |")
        for x in a["results"]:
            s=x["cash_minus_baseline"];b=x["bootstrap"]
            L.append(f"- {x['fold']} cash-minus-baseline: {s['mean']:.3%}; HAC CI [{s['lower']:.3%}, {s['upper']:.3%}], block bootstrap [{b['lower']:.3%}, {b['upper']:.3%}].")
    L += ["","## H5 — Global macro stress state","",r["h5_macro_state"].get("state_definition",""),
      "","| Market | H | N stress | N control | Mean stress | Mean control | Difference | HAC CI | Bootstrap CI | Holm p | Verdict |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for x in r["h5_macro_state"].get("results",[]):
        if x["status"]!="OK":L.append(f"| {x['instrument']} | {x['horizon']} | {x['n_state']} | {x['n_control']} | — | — | — | — | — | — | — |")
        else:L.append(f"| {x['instrument']} | {x['horizon']} | {x['n_state']} | {x['n_control']} | {x['mean_state']:.3%} | {x['mean_control']:.3%} | {x['difference']:.3%} | [{x['lower']:.3%}, {x['upper']:.3%}] | [{x['bootstrap']['lower']:.3%}, {x['bootstrap']['upper']:.3%}] | {x['holm_p']:.4f} | {x['verdict']} |")
    L += ["","## H6 — BTC/ETH lead-lag","",r["h6_crypto_lead_lag"].get("model",""),
      "","| Target | H | OOS N | Folds | RMSE base | RMSE extended | Δ OOS R² | MSE improvement | HAC CI | Bootstrap CI | Holm p | Verdict |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for x in r["h6_crypto_lead_lag"].get("results",[]):
        if x["status"]!="OK":L.append(f"| {x['instrument']} | {x['horizon']} | {x.get('n',0)} | 0 | — | — | — | — | — | — | — | — |")
        else:
            s=x["mse_improvement"];L.append(f"| {x['instrument']} | {x['horizon']} | {x['n_oos']} | {x['folds']} | {x['rmse_base']:.5f} | {x['rmse_extended']:.5f} | {x['delta_oos_r2']:.5f} | {s['mean']:.8f} | [{s['lower']:.8f}, {s['upper']:.8f}] | [{x['bootstrap']['lower']:.8f}, {x['bootstrap']['upper']:.8f}] | {x['holm_p']:.4f} | {x['verdict']} |")
    L += ["","## Limitations",""]+["- "+x for x in r["limitations"]]+["",
      "## Reproduction","","    python -m unittest scripts.portfolio.test_three_hypotheses -v",
      "    python scripts/portfolio/run_three_hypotheses.py","",
      "Machine-readable output: data/portfolio_research/three_hypotheses_2026-12-09.json (Git-ignored).",""]
    return "\n".join(L)

def main():
    try:r=run()
    except Exception as e:
        REPORT.parent.mkdir(parents=True,exist_ok=True)
        REPORT.write_text("# Three-hypothesis research pass — 2026-12-09\n\n**BLOCKED / INVALID RUN**\n\n- "+type(e).__name__+": "+str(e)+"\n",encoding="utf-8")
        print(f"BLOCKED: {type(e).__name__}: {e}");return 2
    JSON_OUT.parent.mkdir(parents=True,exist_ok=True);REPORT.parent.mkdir(parents=True,exist_ok=True)
    JSON_OUT.write_text(json.dumps(json_safe(r),indent=2,allow_nan=False),encoding="utf-8")
    REPORT.write_text(render(r),encoding="utf-8")
    for k in ("h4_volatility_overlay","h5_macro_state","h6_crypto_lead_lag"):print(k+": "+r[k]["status"])
    print("Report:",REPORT.relative_to(ROOT));print("JSON:",JSON_OUT.relative_to(ROOT));return 0
if __name__=="__main__":raise SystemExit(main())
