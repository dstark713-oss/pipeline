from __future__ import annotations
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, norm

ROOT=Path(__file__).resolve().parents[3]
PANEL=ROOT/"data/processed/top50/top50_panel.parquet"
OUT=ROOT/"data/interim/rc001_part1"
DOCS=ROOT/"docs/research/hypothesis_research/results/rc001"
Ls=(20,60,120); Hs=(5,20,60); B=2000; BL=20

def bh(p):
 p=np.asarray(p,float); n=len(p); o=np.argsort(p); z=p[o]*n/np.arange(1,n+1); z=np.minimum.accumulate(z[::-1])[::-1]; q=np.empty(n); q[o]=np.clip(z,0,1); return q

def boot(x,reps=B,block=BL,seed=1337):
 # Resample calendar positions, retaining missing observations within each block.
 x=np.asarray(x,float); T=len(x); nvalid=np.isfinite(x)
 if T<block or nvalid.sum()<block:return (np.nan,np.nan)
 rng=np.random.default_rng(seed); out=np.empty(reps); nb=int(np.ceil(T/block))
 for b in range(reps):
  starts=rng.integers(0,T,nb); ix=np.concatenate([(s+np.arange(block))%T for s in starts])[:T]
  sample=x[ix]; out[b]=np.nanmean(sample) if np.isfinite(sample).any() else np.nan
 return np.nanquantile(out,[.025,.975])

def hac_mean_pvalue_calendar(x,max_lag=19):
 # Missing calendar dates contribute zero to the centered sum, not a compressed observation.
 x=np.asarray(x,float); T=len(x); valid=np.isfinite(x); nvalid=int(valid.sum())
 if nvalid<2 or T==0:return 1.
 mean=float(np.nanmean(x)); centered=np.where(valid,x-mean,0.0)
 # HAC variance of the observed-date mean: covariance sums on calendar lags
 # divided by the square of the number of observed dates.
 gamma0=float(np.dot(centered,centered)/T); var_sum=T*gamma0
 for lag in range(1,min(max_lag+1,T)):
  gamma=float(np.dot(centered[lag:],centered[:-lag])/T)
  weight=1-lag/(max_lag+1)
  var_sum+=2*T*weight*gamma
 varmean=var_sum/(nvalid**2)
 se=np.sqrt(max(varmean,0))
 return float(2*norm.sf(abs(mean/se))) if se>0 and np.isfinite(se) else 1.

def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--panel",type=Path,default=PANEL); ap.add_argument("--output-dir",type=Path,default=OUT); ap.add_argument("--docs-dir",type=Path,default=DOCS); a=ap.parse_args()
 a.output_dir.mkdir(parents=True,exist_ok=True); a.docs_dir.mkdir(parents=True,exist_ok=True)
 d=pd.read_parquet(a.panel,columns=["tradedate","secid","adjusted_close","bar_available"])
 d["tradedate"]=pd.to_datetime(d.tradedate,errors="coerce"); d["secid"]=d.secid.astype(str).str.upper(); d["adjusted_close"]=pd.to_numeric(d.adjusted_close,errors="coerce"); d["bar_available"]=pd.to_numeric(d.bar_available,errors="coerce")
 d=d.dropna(subset=["tradedate","secid"]).sort_values(["tradedate","secid"])
 if d.duplicated(["tradedate","secid"]).any(): raise ValueError("Duplicate security/date rows")
 dates=pd.DatetimeIndex(sorted(d.tradedate.unique())); px=d.pivot(index="tradedate",columns="secid",values="adjusted_close").reindex(dates); av=d.pivot(index="tradedate",columns="secid",values="bar_available").reindex(dates).fillna(0).eq(1)
 ret=np.log(px/px.shift(1)); valid=av & av.shift(1,fill_value=False) & px.gt(0) & px.shift(1).gt(0); ret=ret.where(valid).iloc[1:]; dates=ret.index; R=ret.to_numpy(float); cols=ret.columns
 # Membership mask follows panel presence with available bars at formation date.
 member=av.reindex(dates).to_numpy(bool); sq=R**2; n=len(R); rows=[]; dailyframes=[]; qframes=[]
 for L in Ls:
  past=np.sqrt(pd.DataFrame(sq,index=dates,columns=cols).rolling(L).sum().to_numpy())
  for H in Hs:
   fut=np.full_like(sq,np.nan); mlen=n-H
   if mlen>0:
    accum=np.zeros((mlen,sq.shape[1]))
    for k in range(1,H+1): accum+=sq[k:k+mlen]
    fut[:mlen]=accum
   fRV=np.sqrt(fut); rec=[]; qrec=[]
   for ti,date in enumerate(dates):
    mask=member[ti]&np.isfinite(past[ti])&(past[ti]>0)&np.isfinite(fRV[ti])&(fRV[ti]>0)
    if mask.sum()<10: rec.append({"date":date,"ic":np.nan,"n":int(mask.sum())}); continue
    x=np.log(past[ti,mask]); y=np.log(fRV[ti,mask]); ic=float(spearmanr(x,y).statistic); rec.append({"date":date,"ic":ic,"n":int(mask.sum())})
    rank=pd.Series(x).rank(method="first"); quint=pd.qcut(rank,5,labels=False)
    for qi in range(5):
     sel=np.asarray(quint==qi)
     if sel.any(): qrec.append({"date":date,"formation":L,"horizon":H,"quintile":qi+1,"future_rv_median":float(np.median(y[sel])),"future_rv_mean":float(np.mean(y[sel])),"top_future_q_frequency":float(np.mean(y[sel]>=np.quantile(y,.8)))})
   df=pd.DataFrame(rec); df["date"]=pd.to_datetime(df.date); df["formation"]=L; df["horizon"]=H; dailyframes.append(df)
   if qrec:qframes.append(pd.DataFrame(qrec))
   # Keep the full calendar series (NaNs included) for both inference procedures.
   x=df.ic.to_numpy(float); lo,hi=boot(x,seed=1337+L*10+H); nobs=int(np.isfinite(x).sum()); mean=float(np.nanmean(x)) if nobs else np.nan
   pval=hac_mean_pvalue_calendar(x,max_lag=19)
   rows.append({"formation":L,"horizon":H,"mean_ic":mean,"median_ic":float(np.nanmedian(x)) if nobs else np.nan,"valid_dates":nobs,"mean_cross_section_n":float(df.n.mean()),"bootstrap_ci_low":lo,"bootstrap_ci_high":hi,"p_approx":pval})
 summary=pd.DataFrame(rows); summary["bh_q"]=bh(summary.p_approx); allIC=pd.concat(dailyframes,ignore_index=True); periods=[]
 for _,z in summary.iterrows():
  sub=allIC[(allIC.formation==z.formation)&(allIC.horizon==z.horizon)]
  for label,start,end in [("2005_2012","2005-01-01","2012-12-31"),("2013_2019","2013-01-01","2019-12-31"),("2020_2026","2020-01-01","2026-12-31")]:
   s=sub.loc[(sub.date>=start)&(sub.date<=end),"ic"].dropna(); periods.append({"formation":z.formation,"horizon":z.horizon,"period":label,"mean_ic":s.mean(),"dates":len(s)})
 qdf=pd.concat(qframes,ignore_index=True) if qframes else pd.DataFrame()
 qagg=qdf.groupby(["formation","horizon","quintile"],as_index=False).agg(future_rv_median=("future_rv_median","median"),future_rv_mean=("future_rv_mean","mean"),top_future_q_frequency=("top_future_q_frequency","mean")) if not qdf.empty else qdf
 for name,dfout in [("primary_summary.csv",summary),("daily_ic.csv",allIC),("period_summary.csv",pd.DataFrame(periods)),("quintile_summary_by_date.csv",qdf)]:dfout.to_csv(a.output_dir/name,index=False)
 summary.to_csv(a.docs_dir/"primary_summary.csv",index=False); pd.DataFrame(periods).to_csv(a.docs_dir/"period_summary.csv",index=False); qagg.to_csv(a.docs_dir/"quintile_summary.csv",index=False)
 report="# RC-001 Part 1\n\nStatistical association test only. Newey-West/HAC date-series p-values (calendar-preserving lag 19; BH family of nine); circular calendar-block bootstrap 95% intervals (2,000 replicates, block 20 calendar sessions). Missing IC dates are retained in the inference series and resampling blocks.\n\n"+summary.to_string(index=False)+"\n"
 (a.docs_dir/"RC001_PART1_REPORT.md").write_text(report,encoding="utf-8")
 meta={"run_utc":datetime.now(timezone.utc).isoformat(),"panel":str(a.panel),"formation_windows":Ls,"horizons":Hs,"bootstrap_reps":B,"block_sessions":BL,"panel_rows":len(d),"calendar_dates":len(dates),"ticker_count":d.secid.nunique(),"return_definition":"adjacent panel-session log returns; no filling or gap bridging","inference_calendar_missingness":"calendar dates retained; HAC and bootstrap operate on uncompressed IC date series"}
 (a.output_dir/"run_metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
 print("RC-001 Part 1 finished:",a.docs_dir)
if __name__=="__main__":main()
