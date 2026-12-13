from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parents[2]
DEFAULT_PANEL=ROOT/"data"/"gm_dataset"/"c1_association"/"c1_panel.csv"
DEFAULT_OUT=ROOT/"data"/"gm_dataset"/"c1_stage_b"
DEFAULT_REPORT=ROOT/"docs"/"research"/"global_macro_trading"/"reports"/"stage1_c1_stage_b_ridge_report.md"
OWN=["own_return_1","own_return_5","own_return_20"]
EXTERNAL={"IMOEX":{"SP500_INDEX":"external_sp500","VIX":"external_vix"},
          "RGBI":{"CNYRUB_TOM":"external_cnyrub"}}
HORIZONS=(1,5,20); PRIMARY=(1,5); MIN_TRAIN=756; ALPHA=1.0; BLOCK=40; REPS=9999; SEED=29

def prepare_panel(src):
    required={"decision_date","target_instrument","predictor_instrument","predictor_return",
              "target_source_close_date",*OWN}
    missing=required-set(src.columns)
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    rows=[]
    for target,mapping in EXTERNAL.items():
        s=src[src.target_instrument.eq(target)].copy()
        anchor=next(iter(mapping))
        base=s[s.predictor_instrument.eq(anchor)].copy()
        if base.empty: raise ValueError(f"Missing anchor {anchor} for {target}")
        keep=["decision_date","target_instrument","target_source_close_date",*OWN]
        for h in HORIZONS: keep += [f"future_return_h{h}",f"target_end_close_date_h{h}",f"target_status_h{h}"]
        base=base[keep].drop_duplicates(["target_instrument","decision_date"])
        base["decision_date"]=pd.to_datetime(base.decision_date)
        for predictor,name in mapping.items():
            ext=s[s.predictor_instrument.eq(predictor)][["decision_date","predictor_return"]].copy()
            ext["decision_date"]=pd.to_datetime(ext.decision_date)
            ext=ext.drop_duplicates("decision_date").rename(columns={"predictor_return":name})
            base=base.merge(ext,on="decision_date",how="left",validate="one_to_one")
        rows.append(base)
    out=pd.concat(rows,ignore_index=True).sort_values(["target_instrument","decision_date"]).reset_index(drop=True)
    if out.duplicated(["target_instrument","decision_date"]).any(): raise AssertionError("duplicate target/date")
    return out

def metrics(y,p):
    y=np.asarray(y,float); p=np.asarray(p,float); ok=np.isfinite(y)&np.isfinite(p); y,p=y[ok],p[ok]
    if not len(y): return {"n":0,"rmse":np.nan,"mae":np.nan,"mse":np.nan,"pearson_ic":np.nan}
    ic=float(np.corrcoef(y,p)[0,1]) if len(y)>2 and np.std(y)>0 and np.std(p)>0 else np.nan
    mse=float(np.mean((y-p)**2))
    return {"n":int(len(y)),"rmse":float(np.sqrt(mse)),"mae":float(np.mean(np.abs(y-p))),"mse":mse,"pearson_ic":ic}

def holm(pvals, family_size=None):
    p=np.asarray(pvals,float); out=np.full(len(p),np.nan); ids=np.flatnonzero(np.isfinite(p))
    order=ids[np.argsort(p[ids])]; running=0.
    m=int(family_size) if family_size is not None else len(order)
    for rank,i in enumerate(order): running=max(running,(m-rank)*p[i]); out[i]=min(1.,running)
    return out.tolist()

def paired_block_ci(values,reps=REPS,block=BLOCK,seed=SEED):
    x=np.asarray(values,float); x=x[np.isfinite(x)]; n=len(x); obs=float(x.mean()) if n else np.nan
    if n<2*block: return {"delta_mse":obs,"ci_low":np.nan,"ci_high":np.nan,"p":np.nan,"n":n,"valid_reps":0}
    rng=np.random.default_rng(seed); nb=int(np.ceil(n/block)); offsets=np.arange(block); boot=np.empty(reps)
    for start in range(0,reps,256):
        count=min(256,reps-start); starts=rng.integers(0,n,(count,nb))
        ix=((starts[:,:,None]+offsets[None,None,:])%n).reshape(count,-1)[:,:n]
        boot[start:start+count]=x[ix].mean(axis=1)
    centered=boot-obs; p=(np.count_nonzero(np.abs(centered)>=abs(obs))+1)/(reps+1)
    lo,hi=np.quantile(boot,[.025,.975])
    return {"delta_mse":obs,"ci_low":float(lo),"ci_high":float(hi),"p":float(p),"n":n,"valid_reps":int(np.isfinite(boot).sum())}

def fit_predict(x,y,xt):
    sx=StandardScaler(); x=sx.fit_transform(x); xt=sx.transform(xt)
    ym=float(np.mean(y)); ys=float(np.std(y))
    if not np.isfinite(ys) or ys<1e-12: return np.full(len(xt),ym)
    model=Ridge(alpha=ALPHA,fit_intercept=True).fit(x,(y-ym)/ys)
    return model.predict(xt)*ys+ym

def walk_forward(panel,min_train=MIN_TRAIN):
    out=[]
    for target,mapping in EXTERNAL.items():
        s=panel[panel.target_instrument.eq(target)].copy()
        ext=list(mapping.values()); xown=OWN; xext=OWN+ext
        for h in HORIZONS:
            ycol=f"future_return_h{h}"; endcol=f"target_end_close_date_h{h}"
            s[endcol]=pd.to_datetime(s[endcol],errors="coerce")
            z=s.dropna(subset=[ycol,endcol]).copy()
            z=z[np.isfinite(z[xext].to_numpy(float)).all(axis=1)&np.isfinite(z[ycol].to_numpy(float))]
            z=z.sort_values("decision_date"); z["month"]=z.decision_date.dt.to_period("M")
            for month in sorted(z.month.unique()):
                test=z[z.month.eq(month)]; cutoff=test.decision_date.min()
                train=z[z.decision_date.lt(cutoff)&z[endcol].lt(cutoff)]
                if len(train)<min_train: continue
                ytr=train[ycol].to_numpy(float); yte=test[ycol].to_numpy(float)
                po=fit_predict(train[xown].to_numpy(float),ytr,test[xown].to_numpy(float))
                pe=fit_predict(train[xext].to_numpy(float),ytr,test[xext].to_numpy(float))
                mean=float(ytr.mean())
                for j,(_,r) in enumerate(test.iterrows()):
                    out.append({"target_instrument":target,"horizon":h,"decision_date":r.decision_date,
                      "target_end_date":r[endcol],"actual":yte[j],"pred_own_ridge":po[j],
                      "pred_extended_ridge":pe[j],"pred_zero":0.,"pred_train_mean":mean,
                      "train_n":len(train),"fold_month":str(month)})
    df=pd.DataFrame(out)
    if df.empty: raise RuntimeError("No OOS forecasts; inspect panel/minimum training threshold")
    return df.sort_values(["target_instrument","horizon","decision_date"]).reset_index(drop=True)

def summarize(pred):
    rows=[]; annual=[]; paired=[]
    models={"own_ridge":"pred_own_ridge","extended_ridge":"pred_extended_ridge","zero":"pred_zero","expanding_mean":"pred_train_mean"}
    for (target,h),g in pred.groupby(["target_instrument","horizon"]):
        zero_mse=metrics(g.actual,g.pred_zero)["mse"]
        for name,col in models.items():
            m=metrics(g.actual,g[col]); m.update({"target_instrument":target,"horizon":int(h),"model":name,
                "skill_vs_zero_mse":1-m["mse"]/zero_mse if zero_mse and np.isfinite(zero_mse) else np.nan})
            rows.append(m)
            gg=g.copy(); gg["year"]=pd.to_datetime(gg.decision_date).dt.year
            for year,yg in gg.groupby("year"):
                annual.append({"target_instrument":target,"horizon":int(h),"model":name,"year":int(year),**metrics(yg.actual,yg[col])})
        diff=(g.pred_extended_ridge-g.actual)**2-(g.pred_own_ridge-g.actual)**2
        b=paired_block_ci(diff.to_numpy(),seed=SEED+h+(0 if target=="IMOEX" else 100))
        paired.append({"target_instrument":target,"horizon":int(h),**b})
    p=pd.DataFrame(paired); mask=p.horizon.isin(PRIMARY); p["holm_p_family4"]=np.nan
    p.loc[mask,"holm_p_family4"]=holm(p.loc[mask,"p"].tolist(),family_size=4)
    return pd.DataFrame(rows),pd.DataFrame(annual),p

def incremental_diagnostics(pred, annual=False, cutoff=None):
    rows=[]
    s=pred.copy()
    s["decision_date"]=pd.to_datetime(s.decision_date)
    if cutoff is not None:
        s=s[s.decision_date.ge(pd.Timestamp(cutoff))]
    for (target,h),g in s.groupby(["target_instrument","horizon"]):
        groups=g.groupby(g.decision_date.dt.year) if annual else [(cutoff or "all",g)]
        for label,yg in groups:
            diff=(yg.pred_extended_ridge-yg.actual)**2-(yg.pred_own_ridge-yg.actual)**2
            if annual:
                rows.append({"target_instrument":target,"horizon":int(h),"year":int(label),
                             "period":str(label),"n":int(len(diff)),"delta_mse":float(np.mean(diff))})
            else:
                b=paired_block_ci(diff.to_numpy(),seed=SEED+int(h)+(0 if target=="IMOEX" else 100))
                rows.append({"target_instrument":target,"horizon":int(h),"year":None,"period":str(label),**b})
    return pd.DataFrame(rows)


def write_report(path,summary,annual,paired,annual_delta,post_delta,post_feb_delta,n):
    def f(v): return "NA" if pd.isna(v) else f"{v:.6g}"
    L=["# C1 Stage B — Ridge incremental OOS test","","Status: user-local run report; review required. Not causal identification.","",
    "## Frozen protocol","",
    "- Separate IMOEX and RGBI models; monthly expanding walk-forward, strictly prior training.",
    "- Purge any training label whose full forward target end is on/after test-month start.",
    f"- Minimum training history: {MIN_TRAIN} complete rows (~3 nominal trading years).",
    "- Own-only features: target trailing returns 1/5/20. Extended adds Stage-A frozen external features (IMOEX: S&P500 and VIX; RGBI: CNY/RUB).",
    f"- Ridge alpha={ALPHA}; train-fold-only standardization of X and y; no hyperparameter search.",
    "- Baselines: zero and expanding training mean; all evaluated on matched complete-case dates.",
    "- H1/H5 primary, H20 secondary. Four primary paired tests; Holm family size 4.",
    f"- Paired ΔMSE=extended−own-only; circular moving-block bootstrap {REPS} reps, block {BLOCK}, seed {SEED}. Negative favors external variables.",
    "- No threshold tuning, strategy/PnL or portfolio evaluation.","",
    "## OOS metrics","",
    "| Target | H | Model | N | RMSE | MAE | Pearson IC | MSE skill vs zero |","|---|---:|---|---:|---:|---:|---:|---:|"]
    for r in summary.sort_values(["target_instrument","horizon","model"]).itertuples():
        L.append(f"| {r.target_instrument} | H{r.horizon} | {r.model} | {r.n} | {f(r.rmse)} | {f(r.mae)} | {f(r.pearson_ic)} | {f(r.skill_vs_zero_mse)} |")
    L+=["","## Incremental value: extended vs own-only Ridge","","| Target | H | N | ΔMSE | 95% block CI | raw p | Holm p (family=4) |","|---|---:|---:|---:|---:|---:|---:|"]
    for r in paired.itertuples(): L.append(f"| {r.target_instrument} | H{r.horizon} | {r.n} | {f(r.delta_mse)} | [{f(r.ci_low)}, {f(r.ci_high)}] | {f(r.p)} | {f(r.holm_p_family4)} |")
    L+=["","## Annual OOS stability","","| Target | H | Model | Year | N | RMSE | MAE | Pearson IC |","|---|---:|---|---:|---:|---:|---:|---:|"]
    for r in annual.sort_values(["target_instrument","horizon","model","year"]).itertuples(): L.append(f"| {r.target_instrument} | H{r.horizon} | {r.model} | {r.year} | {r.n} | {f(r.rmse)} | {f(r.mae)} | {f(r.pearson_ic)} |")
    L+=["","## Annual paired incremental stability (ΔMSE extended−own)","",
    "Annual deltas are descriptive stability diagnostics; no annual p-values or independent-confirmation claims are made.",
    "| Target | H | Year | N | ΔMSE |","|---|---:|---:|---:|---:|"] 
    for r in annual_delta.sort_values(["target_instrument","horizon","year"]).itertuples():
        L.append(f"| {r.target_instrument} | H{r.horizon} | {r.year} | {r.n} | {f(r.delta_mse)} |")
    L+=["","## Post-2022 paired incremental test","","| Target | H | N | ΔMSE | 95% block CI | p |","|---|---:|---:|---:|---:|---:|"] 
    for r in post_delta.itertuples():
        L.append(f"| {r.target_instrument} | H{r.horizon} | {r.n} | {f(r.delta_mse)} | [{f(r.ci_low)}, {f(r.ci_high)}] | {f(r.p)} |")
    L+=["","## Post-2022-02-24 regime robustness (exploratory)","",
    "This alternative cut is a regime diagnostic only and does not add a confirmatory test family.",
    "| Target | H | N | ΔMSE | 95% block CI | p |","|---|---:|---:|---:|---:|---:|"] 
    for r in post_feb_delta.itertuples():
        L.append(f"| {r.target_instrument} | H{r.horizon} | {r.n} | {f(r.delta_mse)} | [{f(r.ci_low)}, {f(r.ci_high)}] | {f(r.p)} |")
    L+=["","## Interpretation guardrails","",
    "- Full-sample C1 association does not prove incremental OOS prediction.",
    "- Negative ΔMSE favors external predictors; CI crossing zero or Holm p≥0.05 is inconclusive/not survived, not evidence of exact zero effect.",
    "- Require post-2022 and annual stability before conditional survival; inspect post_2022_oos_metrics.csv.",
    "- This is not a causal test, trading rule or portfolio result.",f"- OOS prediction rows: {n}."]
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text("\n".join(L),encoding="utf-8")

def run(panel_path=DEFAULT_PANEL,out=DEFAULT_OUT,report=DEFAULT_REPORT):
    if not panel_path.exists(): raise FileNotFoundError(f"Stage A c1_panel.csv not found: {panel_path}; run Stage A first")
    panel=prepare_panel(pd.read_csv(panel_path)); pred=walk_forward(panel); summary,annual,paired=summarize(pred); annual_delta=incremental_diagnostics(pred,annual=True); post_delta=incremental_diagnostics(pred,cutoff="2022-01-01"); post_feb_delta=incremental_diagnostics(pred,cutoff="2022-02-24")
    out.mkdir(parents=True,exist_ok=True)
    pred.to_csv(out/"oos_predictions.csv",index=False); summary.to_csv(out/"oos_metrics.csv",index=False)
    annual.to_csv(out/"annual_oos_metrics.csv",index=False); paired.to_csv(out/"paired_incremental_tests.csv",index=False); annual_delta.to_csv(out/"annual_incremental_stability.csv",index=False); post_delta.to_csv(out/"post_2022_incremental.csv",index=False); post_feb_delta.to_csv(out/"post_2022_02_24_incremental.csv",index=False)
    post=pred[pd.to_datetime(pred.decision_date).ge("2022-01-01")]; postrows=[]
    for (target,h),g in post.groupby(["target_instrument","horizon"]):
        for name,col in [("own_ridge","pred_own_ridge"),("extended_ridge","pred_extended_ridge"),("zero","pred_zero"),("expanding_mean","pred_train_mean")]:
            postrows.append({"target_instrument":target,"horizon":int(h),"model":name,**metrics(g.actual,g[col])})
    pd.DataFrame(postrows).to_csv(out/"post_2022_oos_metrics.csv",index=False)
    write_report(report,summary,annual,paired,annual_delta,post_delta,post_feb_delta,len(pred))
    meta={"status":"COMPLETED","source_panel":str(panel_path),"prediction_rows":len(pred),"min_train_rows":MIN_TRAIN,
      "ridge_alpha":ALPHA,"primary_horizons":list(PRIMARY),"secondary_horizons":[20],"primary_family_size":4,
      "bootstrap_repetitions":REPS,"block_length":BLOCK,"seed":SEED,"post_2022_prediction_rows":len(post),"post_2022_02_24_cutoff":"2022-02-24"}
    (out/"run_metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(f"[C1 Stage B] complete: {len(pred)} OOS forecast rows")
    return meta

def main():
    p=argparse.ArgumentParser(description="Frozen C1 Stage B Ridge incremental-value test")
    p.add_argument("--panel",type=Path,default=DEFAULT_PANEL); p.add_argument("--output-dir",type=Path,default=DEFAULT_OUT); p.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    a=p.parse_args(); run(a.panel,a.output_dir,a.report)
if __name__=="__main__": main()
