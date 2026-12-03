from __future__ import annotations
import argparse, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT=Path(__file__).resolve().parents[3]
DB=ROOT/"data/processed/moex_daily_adjusted.sqlite"
MEM=ROOT/"data/processed/top50/top50_membership.parquet"
OUT=ROOT/"data/interim/rs_selector"
REPORT=ROOT/"docs/research/models/results/rs_selector"
TABLE="adjusted_daily_bars"
BOARDS=("TQBR","EQBR")
EXCLUDED=("GAZC","GAZS","GAZT")
SUSP_START=pd.Timestamp("2022-02-28")
SUSP_END=pd.Timestamp("2022-03-23")
L,H,K=240,60,10
DRAWS,SEED,BOOT=10000,20261203,2000
HAC_LAGS=(59,119,239,299)
BOOT_BLOCKS=(60,120,240,300)
PRIMARY_HAC_LAG=299
PRIMARY_BOOT_BLOCK=300
NONOVERLAP_HAC_LAG=4
PERIODS=(("2005_2012","2005-01-01","2012-12-31"),("2013_2019","2013-01-01","2019-12-31"),("2020_2026","2020-01-01","2026-12-31"))

def args():
 p=argparse.ArgumentParser(description="PIT TOP10 Relative Strength selector falsification, 240/60.")
 p.add_argument("--db",type=Path,default=DB); p.add_argument("--membership",type=Path,default=MEM)
 p.add_argument("--output-dir",type=Path,default=OUT); p.add_argument("--report-dir",type=Path,default=REPORT)
 p.add_argument("--random-draws",type=int,default=DRAWS); p.add_argument("--bootstrap-reps",type=int,default=BOOT)
 return p.parse_args()

def load_membership(path):
 if not path.exists(): raise FileNotFoundError(f"PIT membership not found: {path}")
 x=pd.read_parquet(path,columns=["tradedate","secid","value_60d"])
 x["tradedate"]=pd.to_datetime(x["tradedate"],errors="coerce")
 x["secid"]=x["secid"].astype(str).str.upper()
 x=x.dropna(subset=["tradedate","secid"]).loc[lambda z:~z.secid.isin(EXCLUDED)]
 x=x.sort_values(["tradedate","secid"]).reset_index(drop=True)
 if x.empty or x.duplicated(["tradedate","secid"]).any(): raise ValueError("Empty or duplicate PIT membership.")
 return x

def load_prices(db,tickers):
 if not db.exists(): raise FileNotFoundError(f"Adjusted database not found: {db}")
 with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as c:
  c.execute("PRAGMA query_only=ON")
  cols={r[1].lower():r[1] for r in c.execute(f'PRAGMA table_info("{TABLE}")')}
  need={"secid","tradedate","boardid","adjusted_open","adjusted_high","adjusted_low","adjusted_close"}
  if need-set(cols): raise RuntimeError(f"Missing columns: {sorted(need-set(cols))}")
  b=",".join("?" for _ in BOARDS); t=",".join("?" for _ in tickers); e=",".join("?" for _ in EXCLUDED)
  fields=["secid","tradedate","boardid","adjusted_open","adjusted_high","adjusted_low","adjusted_close"]
  sql=", ".join(f'"{cols[z]}" AS "{z}"' for z in fields)
  bars=pd.read_sql_query(f'SELECT {sql} FROM "{TABLE}" WHERE tradedate>=? AND boardid IN ({b}) AND secid IN ({t}) AND secid NOT IN ({e}) ORDER BY tradedate,secid,boardid',c,params=["2004-01-01",*BOARDS,*tickers,*EXCLUDED])
  cal=pd.read_sql_query(f'SELECT DISTINCT tradedate FROM "{TABLE}" WHERE tradedate>=? AND boardid IN ({b}) ORDER BY tradedate',c,params=["2004-01-01",*BOARDS])
 if bars.empty or cal.empty: raise RuntimeError("No adjusted bars or calendar.")
 bars["secid"]=bars.secid.astype(str).str.upper(); bars["boardid"]=bars.boardid.astype(str).str.upper()
 bars["tradedate"]=pd.to_datetime(bars.tradedate,errors="coerce")
 pf=["adjusted_open","adjusted_high","adjusted_low","adjusted_close"]
 for z in pf: bars[z]=pd.to_numeric(bars[z],errors="coerce")
 bars=bars.dropna(subset=["secid","boardid","tradedate"])
 dup=bars.duplicated(["secid","tradedate","boardid"],keep=False)
 if dup.any(): raise RuntimeError("Duplicate adjusted source rows; refusing aggregation.")
 bars=bars.loc[~bars.tradedate.between(SUSP_START,SUSP_END)].copy()
 calendar=pd.DatetimeIndex(pd.to_datetime(cal.tradedate).dropna().unique()).sort_values()
 calendar=calendar[(calendar<SUSP_START)|(calendar>SUSP_END)]
 bars["_valid"]=bars[pf].notna().all(axis=1).astype("int8")
 bars["_priority"]=bars.boardid.map({"TQBR":0,"EQBR":1}).fillna(999)
 bars=bars.sort_values(["secid","tradedate","_valid","_priority","boardid"],ascending=[True,True,False,True,True],kind="mergesort")
 chosen=bars.drop_duplicates(["secid","tradedate"],keep="first")
 close=chosen.pivot(index="tradedate",columns="secid",values="adjusted_close").reindex(index=calendar,columns=tickers).sort_index().where(lambda z:z>0)
 meta={"rows":len(bars),"tickers":close.shape[1],"sessions":len(calendar),"start":str(calendar.min().date()),"end":str(calendar.max().date()),"board_policy":"TQBR preferred, EQBR fallback; complete adjusted OHLC preferred","post_TOP50_history_loaded":True}
 return close,calendar,meta

def returns_from_close(close,calendar):
 c=close.reindex(calendar); p=c.shift(1)
 valid=c.notna()&p.notna()&c.gt(0)&p.gt(0)
 v=np.log(c.to_numpy(float)/p.to_numpy(float)); v[~valid.to_numpy()]=np.nan
 return pd.DataFrame(v,index=calendar,columns=c.columns)

def future_sum(r,h):
 return r.shift(-1).iloc[::-1].rolling(h,min_periods=h).sum().iloc[::-1]

def select_top_bottom(scores,names,k=K):
 names=names.astype(str)
 top=np.lexsort((names,-scores))[:k]
 bottom=np.lexsort((names,scores))[:k]
 return top,bottom

def random_benchmark(y,draws,rng):
 n=len(y)
 if np.isfinite(y).all():
  m=float(y.mean()); v=float(y.var(ddof=0))
  se=float(np.sqrt(v*(n-K)/(K*(n-1)))) if n>1 else 0.
  return m,se,m-1.96*se,m+1.96*se,1.0,"exact_finite_population"
 means=[]; cov=[]; left=draws
 while left:
  b=min(2048,left); ix=np.argpartition(rng.random((b,n)),K-1,axis=1)[:,:K]
  sample=y[ix]; ok=np.isfinite(sample); count=ok.sum(axis=1)
  avg=np.divide(np.where(ok,sample,0.).sum(axis=1),count,out=np.full(b,np.nan),where=count>0)
  means.append(avg); cov.append(count/K); left-=b
 z=np.concatenate(means); z=z[np.isfinite(z)]; c=np.concatenate(cov)
 if not len(z): return np.nan,np.nan,np.nan,np.nan,float(c.mean()),"monte_carlo_no_valid_draw"
 return float(z.mean()),float(z.std(ddof=1)),float(np.quantile(z,.025)),float(np.quantile(z,.975)),float(c.mean()),f"monte_carlo_{draws}"

def hac(x,lag=H-1):
 x=np.asarray(x,float); ok=np.isfinite(x); n=int(ok.sum())
 if n<30: return {"n":n,"mean":float(np.nanmean(x)) if n else np.nan,"se":np.nan,"t_stat":np.nan,"p_value":np.nan}
 m=float(np.nanmean(x)); e=x-m; lr=float(np.nanmean(e[ok]**2)); q=min(lag,len(x)-1)
 for j in range(1,q+1):
  pair=np.isfinite(e[j:])&np.isfinite(e[:-j])
  if pair.any(): lr+=2*(1-j/(q+1))*float(np.sum(e[j:][pair]*e[:-j][pair])/n)
 se=float(np.sqrt(max(lr,0)/n))
 if not np.isfinite(se) or se<=0: return {"n":n,"mean":m,"se":se,"t_stat":np.nan,"p_value":np.nan}
 t=m/se
 return {"n":n,"mean":m,"se":se,"t_stat":t,"p_value":float(2*norm.sf(abs(t)))}

def bootstrap_ci(x,reps,seed,block=PRIMARY_BOOT_BLOCK):
 x=np.asarray(x,float); n=len(x); valid=np.isfinite(x).sum()
 if reps<=0 or n<100 or valid<100: return np.nan,np.nan
 block=min(block,n); nb=int(np.ceil(n/block)); offsets=np.arange(block); rng=np.random.default_rng(seed)
 out=np.empty(reps); batch=128
 for start in range(0,reps,batch):
  b=min(batch,reps-start); starts=rng.integers(0,n,size=(b,nb))
  ix=((starts[:,:,None]+offsets[None,None,:])%n).reshape(b,-1)[:,:n]
  sample=x[ix]; mask=np.isfinite(sample); counts=mask.sum(axis=1)
  out[start:start+b]=np.divide(np.where(mask,sample,0).sum(axis=1),counts,out=np.full(b,np.nan),where=counts>0)
 out=out[np.isfinite(out)]
 return (float(np.quantile(out,.025)),float(np.quantile(out,.975))) if len(out)>=max(50,reps//2) else (np.nan,np.nan)

def run(membership,returns,calendar,draws):
 names_all=list(returns.columns); col={s:i for i,s in enumerate(names_all)}
 cohorts={d:(g.secid.to_numpy(str),np.fromiter((col[s] for s in g.secid),np.int32,len(g))) for d,g in membership.groupby("tradedate",sort=False)}
 past=returns.rolling(L,min_periods=L).sum().to_numpy(float)
 future=future_sum(returns,H).to_numpy(float)
 rng=np.random.default_rng(SEED); rows=[]; contributions={}
 for pos in np.flatnonzero(calendar>=membership.tradedate.min()):
  d=calendar[pos]
  row={"tradedate":d,"n_signal":0,"n_selected_matched":0,"selected_coverage":np.nan,"random_expected_coverage":np.nan,"rs_mean_relative_return":np.nan,"random_mean_relative_return":np.nan,"rs_advantage":np.nan,"bottom10_advantage":np.nan,"random_se":np.nan,"random_ci95_low":np.nan,"random_ci95_high":np.nan,"random_method":"not_evaluated"}
  cohort=cohorts.get(d)
  if cohort is None: rows.append(row); continue
  ids,ix=cohort; score0=past[pos,ix]; valid=np.isfinite(score0); ids=ids[valid]; ix=ix[valid]; scores=score0[valid]
  n=len(scores); row["n_signal"]=n
  if n<K: rows.append(row); continue
  top,bottom=select_top_bottom(scores,ids); y=future[pos,ix]; obs=np.isfinite(y)
  if not obs.any(): rows.append(row); continue
  rel=y-float(np.median(y[obs]))
  chosen=rel[top]; chosen=chosen[np.isfinite(chosen)]
  rs=float(chosen.mean()) if len(chosen) else np.nan
  low=rel[bottom]; low=low[np.isfinite(low)]
  bmean=float(low.mean()) if len(low) else np.nan
  rm,rse,rlo,rhi,rcov,method=random_benchmark(rel,draws,rng)
  adv=rs-rm if np.isfinite(rs) and np.isfinite(rm) else np.nan
  row.update({"n_selected_matched":len(chosen),"selected_coverage":len(chosen)/K,"random_expected_coverage":rcov,"rs_mean_relative_return":rs,"random_mean_relative_return":rm,"rs_advantage":adv,"bottom10_advantage":bmean-rm if np.isfinite(bmean) and np.isfinite(rm) else np.nan,"random_se":rse,"random_ci95_low":rlo,"random_ci95_high":rhi,"random_method":method})
  if np.isfinite(adv) and len(chosen):
   valid_positions=np.flatnonzero(np.isfinite(rel[top]))
   for j,name in enumerate(ids[top][valid_positions]):
    z=contributions.setdefault(name,{"selection_days":0,"contribution_sum":0.,"loo_advantage_sum":0.,"loo_dates":0})
    z["selection_days"]+=1
    z["contribution_sum"]+=float((chosen[j]-rm)/len(chosen))
    if len(chosen)>1:
     loo=(float(chosen.sum())-float(chosen[j]))/(len(chosen)-1)-rm
     z["loo_advantage_sum"]+=loo; z["loo_dates"]+=1
  rows.append(row)
 daily=pd.DataFrame(rows).sort_values("tradedate").reset_index(drop=True)
 attr=pd.DataFrame([{"secid":s,**v} for s,v in contributions.items()])
 return daily,attr

def summarize(daily,attr,reps):
 x=daily.sort_values("tradedate")["rs_advantage"].to_numpy(float)
 primary_hac=hac(x,PRIMARY_HAC_LAG)
 primary_ci=bootstrap_ci(x,reps,SEED,PRIMARY_BOOT_BLOCK)
 primary={"metric":"rs_advantage","hac_lag":PRIMARY_HAC_LAG,"bootstrap_block_length":PRIMARY_BOOT_BLOCK,**primary_hac,"bootstrap_ci95_low":primary_ci[0],"bootstrap_ci95_high":primary_ci[1],"median":float(np.nanmedian(x)) if np.isfinite(x).any() else np.nan,"positive_share":float(np.mean(x[np.isfinite(x)]>0)) if np.isfinite(x).any() else np.nan}
 infer=[]
 for lag in HAC_LAGS:
  z=hac(x,lag)
  infer.append({"series":"full_daily","hac_lag":lag,**z})
 for block in BOOT_BLOCKS:
  lo,hi=bootstrap_ci(x,reps,SEED,block)
  infer.append({"series":"full_daily_bootstrap","block_length":block,"n":int(np.isfinite(x).sum()),"mean":float(np.nanmean(x)),"ci95_low":lo,"ci95_high":hi})
 sub=daily.iloc[::H]; xn=sub.rs_advantage.to_numpy(float)
 nonoverlap={"metric":"rs_advantage_nonoverlap","fixed_calendar_offset":0,"hac_lag":NONOVERLAP_HAC_LAG,**hac(xn,NONOVERLAP_HAC_LAG)}
 periods=[]
 for label,start,end in PERIODS:
  z=daily.loc[daily.tradedate.between(pd.Timestamp(start),pd.Timestamp(end)),"rs_advantage"].to_numpy(float)
  row={"period":label}
  for lag in HAC_LAGS:
   stats=hac(z,lag)
   row.update({str(k)+"_lag"+str(lag):v for k,v in stats.items()})
  periods.append(row)
 cov={"calendar_dates":len(daily),"valid_dates":int(daily.rs_advantage.notna().sum()),"mean_signal_cohort":float(daily.n_signal.mean()),"mean_selected_coverage":float(daily.selected_coverage.mean()),"mean_random_coverage":float(daily.random_expected_coverage.mean()),"mean_coverage_gap":float((daily.selected_coverage-daily.random_expected_coverage).mean())}
 if not attr.empty:
  attr=attr.sort_values("contribution_sum",ascending=False)
  total=attr.contribution_sum.sum(); attr["share_net_contribution"]=attr.contribution_sum/total if total else np.nan
  attr["leave_one_out_mean_advantage"]=attr["loo_advantage_sum"]/attr["loo_dates"].replace(0,np.nan)
 return pd.DataFrame([primary]),pd.DataFrame([nonoverlap]),pd.DataFrame(periods),cov,attr,pd.DataFrame(infer)

def markdown_table(frame):
 cols=list(frame.columns)
 lines=["| "+" | ".join(cols)+" |","| "+" | ".join(["---"]*len(cols))+" |"]
 for row in frame.itertuples(index=False,name=None):
  cells=[str(v) if not isinstance(v,(float,np.floating)) or not np.isnan(v) else "NA" for v in row]
  lines.append("| "+" | ".join(cells)+" |")
 return "\n".join(lines)

def main():
 a=args()
 if a.random_draws<100 or a.bootstrap_reps<0: raise ValueError("random-draws must be >=100; bootstrap-reps >=0.")
 a.output_dir.mkdir(parents=True,exist_ok=True); a.report_dir.mkdir(parents=True,exist_ok=True)
 mem=load_membership(a.membership); tickers=sorted(mem.secid.unique())
 close,calendar,source=load_prices(a.db,tickers)
 missing=pd.DatetimeIndex(mem.tradedate.unique()).difference(calendar)
 if len(missing): raise RuntimeError("PIT membership dates missing from source calendar.")
 ret=returns_from_close(close,calendar); daily,attr=run(mem,ret,calendar,a.random_draws)
 primary,nonoverlap,periods,cov,attr,inference=summarize(daily,attr,a.bootstrap_reps)
 daily.to_csv(a.output_dir/"daily_rs_selector.csv",index=False)
 (a.output_dir/"run_metadata.json").write_text(json.dumps({"created_at_utc":datetime.now(timezone.utc).isoformat(),"experiment":"RS_SELECTOR_FALSIFICATION_01","formation_sessions":L,"future_sessions":H,"top_n":K,"random_draws_for_incomplete_dates":a.random_draws,"random_seed":SEED,"bootstrap_reps":a.bootstrap_reps,"primary_hac_lag":PRIMARY_HAC_LAG,"hac_lags_sensitivity":HAC_LAGS,"primary_bootstrap_block":PRIMARY_BOOT_BLOCK,"nonoverlap_hac_lag":NONOVERLAP_HAC_LAG,"bootstrap_blocks_sensitivity":BOOT_BLOCKS,"source":source,"coverage":cov,"return_definition":"Adjacent source-calendar-session log adjusted-close returns; both endpoints valid; no fill or gap bridging.","adjustment_scope":"Dataset builder applies specified corporate-action price-scale adjustments; no cash-dividend reinvestment.","missing_outcomes":"Remain missing; no zero imputation.","pit":"Formation-date PIT TOP50 only; post-exit price history retained.","random_benchmark":"Exact finite-population expectation when all outcomes observed; vectorized Monte Carlo only when outcomes are missing."},ensure_ascii=False,indent=2,default=str),encoding="utf-8")
 primary.to_csv(a.report_dir/"rs_selector_summary.csv",index=False); nonoverlap.to_csv(a.report_dir/"non_overlapping_summary.csv",index=False); periods.to_csv(a.report_dir/"period_summary.csv",index=False); attr.to_csv(a.report_dir/"name_contribution.csv",index=False); inference.to_csv(a.report_dir/"inference_sensitivity.csv",index=False)
 r=primary.iloc[0]; lo,hi=r.bootstrap_ci95_low,r.bootstrap_ci95_high
 if np.isfinite(r["mean"]) and r["mean"]>0 and np.isfinite(lo) and lo>0 and np.isfinite(r["p_value"]) and r["p_value"]<0.05: verdict="Positive historical evidence for a modest selector advantage over random."
 elif np.isfinite(r["mean"]) and r["mean"]>0: verdict="Positive point estimate, but uncertainty does not establish a positive advantage."
 else: verdict="No positive RS advantage established."
 lines=["# RS selector 240/60 — falsification report","","## Primary result",f"- Mean RS advantage: {r['mean']:.6f} log-return units ({r['mean']*10000:.2f} bp per 60-session outcome).",f"- HAC/Newey–West: n={r['n']}, lag={PRIMARY_HAC_LAG}, SE={r['se']:.6f}, p={r['p_value']:.6g}.",f"- Circular block-bootstrap 95% CI (block=300): [{lo:.6f}, {hi:.6f}].",f"- Median date advantage: {r['median']:.6f}; positive-date share: {r['positive_share']:.3f}.",f"- Verdict: {verdict}","","## Non-overlapping diagnostic",markdown_table(nonoverlap),"- The 60-session sampled origins still share the 240-session formation history; HAC lag 4 is used for this diagnostic.","","## Dependence sensitivity",markdown_table(inference),"","## Chronological periods",markdown_table(periods),"","## Coverage",*[f"- {k}: {v}" for k,v in cov.items()],"","## Method","- PIT TOP50 membership at formation date only; select ten highest 240-session cumulative log-return scores relative to the same-date PIT cohort median; SECID ascending breaks ties.","- Target: cumulative log adjusted-close return over the next 60 source-calendar sessions, minus the median available outcome from the same formation-date cohort.","- Random TOP10 is uniform without replacement from the signal-valid cohort. With complete outcomes, its expected mean equals the cohort mean exactly; finite-population standard error is exact. Vectorized Monte Carlo is used only when future outcomes are missing.","- HAC retains missing calendar dates; primary lag is 299 sessions, matching the 240-session formation plus 60-session outcome information span; sensitivity lags are 59/119/239/299. primary circular moving-block bootstrap uses 300-session blocks; sensitivity blocks are 60/120/240/300. The non-overlap diagnostic uses every 60th calendar date, fixed offset zero.","- Bottom-10 is a direction placebo. Name contribution and leave-one-selected-name-out estimates are concentration diagnostics. A shuffled-score TOP10 has the same distribution as uniform random TOP10 and is covered by the matched-random benchmark.","","## Limits","- 240/60 was chosen after prior DM-001 inspection; this is historical walk-forward evidence, not untouched confirmation.","- Universe inference is limited to liquidity-selected PIT TOP50.","- Adjusted prices apply specified corporate-action scale adjustments, not cash-dividend reinvestment; returns are not total returns.","- Terminal disappearances and other missing outcomes remain missing, never zero-imputed; coverage asymmetry is shown.","- No costs, slippage, capacity, optimization, or live execution.","- A positive result is selector evidence, not standalone alpha or a ready-to-trade strategy.",""]
 (a.report_dir/"RS_SELECTOR_FALSIFICATION_REPORT.md").write_text("\n".join(lines),encoding="utf-8")
 print("RS selector falsification completed."); print(f"Calendar dates: {len(daily):,}; valid dates: {daily.rs_advantage.notna().sum():,}"); print(f"Mean advantage: {r['mean']*10000:.2f} bp"); print(f"Outputs: {a.output_dir} and {a.report_dir}")

if __name__=="__main__": main()
