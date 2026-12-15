"""AUTHOR TOY 2: exploratory macro regime HMM. NON-RESEARCH / NON-PRODUCTION."""
from __future__ import annotations
import argparse, json, sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "author_toys/macro_regime_hmm/output"
DEFAULT_REPORT = ROOT / "author_toys/macro_regime_hmm/RESULTS.md"
INSTRUMENTS = {"IMOEX":"IMOEX", "CNYRUB_TOM":"CNYRUB", "RGBI":"RGBI", "BRENT_FUT_YAHOO":"BRENT"}
TRADED = ("IMOEX", "CNYRUB", "RGBI")
MOM_WINDOWS, VOL_WINDOWS, CORR_WINDOWS = (5,20), (20,60), (20,60)
REL_PAIRS = (("BRENT","CNYRUB"),("BRENT","IMOEX"),("CNYRUB","IMOEX"))
KS, SEEDS = (1,2,3,4), (29,47,71,101,131)
TRAIN_FRAC, MAX_AGE, MIN_TRAIN = .70, 3, 500
MAX_ITER, TOL, VAR_FLOOR, EPS = 300, 1e-5, 1e-4, 1e-12

def readonly(path: Path):
    if not path.exists(): raise FileNotFoundError(f"SQLite database not found: {path}")
    c=sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True); c.row_factory=sqlite3.Row
    c.execute("PRAGMA query_only=ON"); return c

def load_series(conn, iid):
    rows=conn.execute("""SELECT observation_date,close,status,continuity_segment FROM observations
                         WHERE instrument_id=? ORDER BY observation_date,source_candle_time""",(iid,)).fetchall()
    byday={str(r["observation_date"])[:10]:dict(r) for r in rows}
    usable=[byday[d] for d in sorted(byday) if byday[d]["status"]=="USABLE" and byday[d]["close"] is not None and float(byday[d]["close"])>0]
    dates=pd.to_datetime([r["observation_date"] for r in usable])
    close=np.asarray([float(r["close"]) for r in usable])
    seg=np.asarray([int(r["continuity_segment"]) for r in usable])
    intervals={}
    for i in range(1,len(usable)):
        if seg[i]==seg[i-1]: intervals[(dates[i-1],dates[i])]=float(np.log(close[i]/close[i-1]))
    return {"dates":dates,"close":close,"segments":seg,"intervals":intervals,"n":len(usable)}

def prior_idx(s,d): return int(s["dates"].searchsorted(d,side="left")-1)

def mom(s,d,w):
    i=prior_idx(s,d); j=i-w
    if j<0 or not np.all(s["segments"][j:i+1]==s["segments"][i]): return np.nan
    return float(np.log(s["close"][i]/s["close"][j]))

def vol(s,d,w):
    i=prior_idx(s,d); j=i-w
    if j<0 or not np.all(s["segments"][j:i+1]==s["segments"][i]): return np.nan
    return float(np.std(np.diff(np.log(s["close"][j:i+1])),ddof=1))

def build_corr_cache(a,b):
    # Build exact shared intervals once. Prefix sums make each rolling
    # correlation O(log N) rather than intersecting/sorting dictionaries per date.
    keys=sorted(a["intervals"].keys() & b["intervals"].keys())
    if not keys:
        return {"ends":np.asarray([],dtype="datetime64[ns]"),"prefix":None}
    x=np.asarray([a["intervals"][k] for k in keys],dtype=float)
    y=np.asarray([b["intervals"][k] for k in keys],dtype=float)
    z=np.column_stack((x,y,x*x,y*y,x*y))
    prefix=np.vstack((np.zeros(5),np.cumsum(z,axis=0)))
    return {"ends":np.asarray([k[1] for k in keys],dtype="datetime64[ns]"),"prefix":prefix}

def corr_from_cache(cache,d,w):
    ends=cache["ends"]; prefix=cache["prefix"]
    if prefix is None: return np.nan
    stop=int(np.searchsorted(ends,np.datetime64(d),side="left"))
    start=stop-w
    if start<0: return np.nan
    n=float(w); sx,sy,sxx,syy,sxy=prefix[stop]-prefix[start]
    vx=sxx-sx*sx/n; vy=syy-sy*sy/n
    if vx<=n*EPS*EPS or vy<=n*EPS*EPS: return np.nan
    cov=sxy-sx*sy/n
    return float(np.clip(cov/np.sqrt(vx*vy),-1.0,1.0))

def exact_corr(a,b,d,w):
    # Compatibility/reference implementation used by unit tests.
    keys=a["intervals"].keys() & b["intervals"].keys()
    common=sorted((k,a["intervals"][k],b["intervals"][k]) for k in keys if k[1]<d)
    if len(common)<w: return np.nan
    z=np.asarray([[v1,v2] for _,v1,v2 in common[-w:]])
    if np.std(z[:,0])<=EPS or np.std(z[:,1])<=EPS: return np.nan
    return float(np.corrcoef(z[:,0],z[:,1])[0,1])

def build_features(series,decision_dates):
    aliases=list(INSTRUMENTS.values())
    pairs=[(aliases[i],aliases[j]) for i in range(4) for j in range(i+1,4)]
    core=[f"{a.lower()}_{kind}_{w}" for a in aliases for kind,ws in (("mom",MOM_WINDOWS),("vol",VOL_WINDOWS)) for w in ws]
    corr=[f"corr_{a.lower()}_{b.lower()}_{w}" for a,b in pairs for w in CORR_WINDOWS]
    rel=[f"rel_mom20_{a.lower()}_minus_{b.lower()}" for a,b in REL_PAIRS]
    names=core+corr+rel; rows=[]
    rejected={"stale_or_missing":0,"insufficient_history_or_continuity":0,"incomplete_exact_interval_features":0}
    alias_to_id={v:k for k,v in INSTRUMENTS.items()}
    corr_cache={(a,b):build_corr_cache(series[alias_to_id[a]],series[alias_to_id[b]]) for a,b in pairs}
    for raw in decision_dates:
        d=pd.Timestamp(raw); r={"decision_date":d}; ok=True
        for iid,a in INSTRUMENTS.items():
            s=series[iid]; i=prior_idx(s,d)
            if i<0 or (d-s["dates"][i]).days>MAX_AGE:
                rejected["stale_or_missing"]+=1; ok=False; break
            for w in MOM_WINDOWS: r[f"{a.lower()}_mom_{w}"]=mom(s,d,w)
            for w in VOL_WINDOWS: r[f"{a.lower()}_vol_{w}"]=vol(s,d,w)
        if not ok: continue
        if not all(np.isfinite(r.get(n,np.nan)) for n in core):
            rejected["insufficient_history_or_continuity"]+=1; continue
        for a,b in pairs:
            for w in CORR_WINDOWS:
                r[f"corr_{a.lower()}_{b.lower()}_{w}"]=corr_from_cache(corr_cache[(a,b)],d,w)
        for a,b in REL_PAIRS: r[f"rel_mom20_{a.lower()}_minus_{b.lower()}"]=r[f"{a.lower()}_mom_20"]-r[f"{b.lower()}_mom_20"]
        if not all(np.isfinite(r.get(n,np.nan)) for n in names):
            rejected["incomplete_exact_interval_features"]+=1; continue
        rows.append(r)
    panel=pd.DataFrame(rows).sort_values("decision_date").reset_index(drop=True)
    if panel.empty: raise RuntimeError("No complete feature rows; inspect coverage and exact interval overlap.")
    return panel,{"feature_rows_n":len(panel),"rejected_decisions":rejected,"core_features":core,"intermarket_features":names,
      "core_feature_count":len(core),"intermarket_feature_count":len(names),
      "feature_rules":{"momentum":"Cumulative log return over 5/20 usable observations, prior to decision.",
      "volatility":"Sample standard deviation of one-step log returns over 20/60 usable observations, prior to decision.",
      "correlations":"20/60 rolling Pearson correlations over exact shared (start_date,end_date) return intervals.",
      "relative_momentum":"20-observation momentum differences: Brent-CNY/RUB, Brent-IMOEX, CNY/RUB-IMOEX.",
      "Brent":"Macro marker only; not a traded outcome asset."}}

def log_emit(x,mu,var):
    diff=x[:,None,:]-mu[None,:,:]
    return -.5*(np.sum(np.log(2*np.pi*var)[None,:,:],axis=2)+np.sum(diff*diff/var[None,:,:],axis=2))

def fb(lb,pi,A):
    n,k=lb.shape; la=np.log(np.maximum(A,EPS)); lp=np.log(np.maximum(pi,EPS))
    alpha=np.empty((n,k)); alpha[0]=lp+lb[0]
    for t in range(1,n): alpha[t]=lb[t]+logsumexp(alpha[t-1][:,None]+la,axis=0)
    ll=float(logsumexp(alpha[-1])); beta=np.zeros((n,k))
    for t in range(n-2,-1,-1): beta[t]=logsumexp(la+lb[t+1][None,:]+beta[t+1][None,:],axis=1)
    gl=alpha+beta; gl-=logsumexp(gl,axis=1,keepdims=True); gamma=np.exp(gl)
    # Vectorized expected transition counts; avoids a Python loop over T.
    q=(alpha[:-1,:,None]+la[None,:,:]+lb[1:,None,:]+beta[1:,None,:])
    q-=logsumexp(q,axis=(1,2),keepdims=True)
    xis=np.exp(q).sum(axis=0)
    return gamma,xis,ll

def fit_hmm(x,k,seed):
    n,d=x.shape
    if k==1:
        mu=x.mean(0,keepdims=True); var=np.maximum(x.var(0,keepdims=True),VAR_FLOOR)
        return {"pi":np.ones(1),"A":np.ones((1,1)),"mu":mu,"var":var,
                "ll":float(log_emit(x,mu,var).sum()),"iterations":1,"converged":True}
    if n<k*10: raise ValueError(f"Insufficient sample {n} for K={k}")
    labels=KMeans(n_clusters=k,n_init=5,random_state=seed).fit_predict(x)
    mu=np.vstack([x[labels==s].mean(0) for s in range(k)])
    gv=np.maximum(x.var(0),VAR_FLOOR)
    var=np.vstack([np.maximum(x[labels==s].var(0) if (labels==s).sum()>1 else gv,VAR_FLOOR) for s in range(k)])
    A=np.full((k,k),1/k)
    for t in range(n-1): A[labels[t],labels[t+1]]+=1
    A/=A.sum(1,keepdims=True); pi=np.full(k,1/k); old=-np.inf; conv=False
    for it in range(1,MAX_ITER+1):
        gamma,xis,ll=fb(log_emit(x,mu,var),pi,A)
        pi=np.maximum(gamma[0],EPS); pi/=pi.sum()
        A=xis+1e-3; A/=A.sum(1,keepdims=True)
        weights=gamma.sum(0)+EPS; mu=(gamma.T@x)/weights[:,None]
        for s in range(k):
            diff=x-mu[s]; var[s]=np.maximum((gamma[:,s,None]*diff*diff).sum(0)/weights[s],VAR_FLOOR)
        if np.isfinite(old) and abs(ll-old)<=TOL*(1+abs(old)): conv=True; break
        old=ll
    ll=float(fb(log_emit(x,mu,var),pi,A)[2])
    return {"pi":pi,"A":A,"mu":mu,"var":var,"ll":ll,"iterations":it,"converged":conv}

def filter_probs(x,m,initial=None):
    lb=log_emit(x,m["mu"],m["var"]); A=m["A"]
    prior=m["pi"] if initial is None else initial@A
    probs=np.empty((len(x),len(m["pi"]))); scores=np.empty(len(x))
    for t in range(len(x)):
        q=np.log(np.maximum(prior,EPS))+lb[t]; z=float(logsumexp(q))
        probs[t]=np.exp(q-z); scores[t]=z; prior=probs[t]@A
    return probs,scores

def fit_best(x,k):
    seeds=SEEDS[:1] if k==1 else SEEDS; models=[]; runs=[]
    for seed in seeds:
        m=fit_hmm(x,k,seed); models.append(m)
        runs.append({"seed":seed,"train_loglik":m["ll"],"iterations":m["iterations"],"converged":m["converged"]})
    best_i=int(np.argmax([m["ll"] for m in models])); best=models[best_i]
    labels=[np.argmax(filter_probs(x,m)[0],axis=1) for m in models]
    ari=[adjusted_rand_score(labels[best_i],labels[j]) for j in range(len(labels)) if j!=best_i]
    runs.append({"mean_adjusted_rand_vs_best":float(np.mean(ari)) if ari else 1.0})
    return best,runs

def bic(ll,n,d,k):
    p=(k-1)+k*(k-1)+2*k*d
    return float(-2*ll+p*np.log(n))

def forward_return(s,d,h):
    dates=s["dates"]; start=int(dates.searchsorted(d,side="right")); prior,end=start-1,start+h-1
    if prior<0 or end>=len(dates) or not np.all(s["segments"][prior:end+1]==s["segments"][prior]): return np.nan
    return float(np.log(s["close"][end]/s["close"][prior]))

def state_profiles(probs,m,cols,scaler,split,feature_set):
    labels=np.argmax(probs,axis=1); means=scaler.inverse_transform(m["mu"]); rows=[]
    for s in range(probs.shape[1]):
        mask=labels==s
        r={"feature_set":feature_set,"split":split,"state":s,"n":int(mask.sum()),
           "occupancy":float(mask.mean()),"mean_posterior":float(probs[:,s].mean()),
           "mean_max_posterior":float(probs[mask].max(1).mean()) if mask.any() else np.nan,
           "expected_duration_obs":float(1/max(1e-9,1-m["A"][s,s]))}
        for j,c in enumerate(cols): r[f"emission_mean_{c}"]=float(means[s,j])
        rows.append(r)
    return rows

def run(processed_db=DEFAULT_PROCESSED,panel_db=DEFAULT_PANEL,output_dir=DEFAULT_OUT,report_path=DEFAULT_REPORT):
    with closing(readonly(processed_db)) as c:
        series={iid:load_series(c,iid) for iid in INSTRUMENTS}
        meta={r["key"]:r["value"] for r in c.execute("SELECT key,value FROM metadata")}
    with closing(readonly(panel_db)) as c:
        pm={r["key"]:r["value"] for r in c.execute("SELECT key,value FROM metadata")}
        decisions=[r["decision_date"] for r in c.execute("SELECT decision_date FROM decision_points ORDER BY decision_date")]
    if meta.get("processing_version")!=pm.get("source_processing_version") or meta.get("source_inventory_fingerprint")!=pm.get("source_inventory_fingerprint"):
        raise RuntimeError("Processed DB and decision panel lineage do not match.")
    if any(s["n"]==0 for s in series.values()): raise RuntimeError("A fixed instrument has no usable observations.")
    panel,fmeta=build_features(series,decisions); cut=int(np.floor(len(panel)*TRAIN_FRAC))
    train,test=panel.iloc[:cut].copy(),panel.iloc[cut:].copy()
    if len(train)<MIN_TRAIN or test.empty: raise RuntimeError(f"Insufficient split: train={len(train)}, test={len(test)}")
    output_dir.mkdir(parents=True,exist_ok=True)
    metrics=[]; profiles=[]; trans=[]; probs_out=[]; chars=[]; seeds_out=[]
    feature_sets={"CORE_16":fmeta["core_features"],"INTERMARKET_31":fmeta["intermarket_features"]}
    for fs,cols in feature_sets.items():
        scaler=StandardScaler(); xt=scaler.fit_transform(train[cols].to_numpy(float)); xv=scaler.transform(test[cols].to_numpy(float))
        xa=np.vstack([xt,xv])
        for k in KS:
            m,runs=fit_best(xt,k); ptrain,_=filter_probs(xt,m); pall,sall=filter_probs(xa,m)
            ptest,score=pall[len(train):],sall[len(train):]
            stability=runs[-1]["mean_adjusted_rand_vs_best"]
            metrics.append({"feature_set":fs,"k":k,"train_n":len(train),"test_n":len(test),"feature_count":len(cols),
                "train_loglik":m["ll"],"train_bic":bic(m["ll"],len(train),len(cols),k),
                "test_mean_log_score":float(score.mean()),"seed_stability_ari":stability,
                "iterations":m["iterations"],"converged":m["converged"]})
            seeds_out += [{"feature_set":fs,"k":k,**q} for q in runs]
            profiles += state_profiles(ptrain,m,cols,scaler,"train",fs)+state_profiles(ptest,m,cols,scaler,"test",fs)
            for i in range(k):
                for j in range(k): trans.append({"feature_set":fs,"k":k,"from_state":i,"to_state":j,"probability":float(m["A"][i,j])})
            if fs=="INTERMARKET_31" and k>1:
                for i,row in enumerate(test.itertuples(index=False)):
                    st=int(np.argmax(ptest[i]))
                    for asset in TRADED:
                        iid=next(q for q,a in INSTRUMENTS.items() if a==asset)
                        for h in (5,20):
                            chars.append({"k":k,"decision_date":row.decision_date,"state":st,"asset":asset,"horizon":h,
                                "forward_log_return":forward_return(series[iid],pd.Timestamp(row.decision_date),h)})
            for i,row in enumerate(test.itertuples(index=False)):
                rec={"feature_set":fs,"k":k,"decision_date":row.decision_date,"filtered_state":int(np.argmax(ptest[i])),
                     "max_posterior":float(ptest[i].max()),"entropy":float(-np.sum(ptest[i]*np.log(np.maximum(ptest[i],EPS))))}
                for s in range(k): rec[f"p_state_{s}"]=float(ptest[i,s])
                probs_out.append(rec)
    frames={"model_comparison.csv":pd.DataFrame(metrics),"state_profiles.csv":pd.DataFrame(profiles),
      "transition_matrices.csv":pd.DataFrame(trans),"test_filtered_probabilities.csv":pd.DataFrame(probs_out),
      "traded_asset_state_characterization.csv":pd.DataFrame(chars),"seed_stability.csv":pd.DataFrame(seeds_out)}
    for name,df in frames.items(): df.to_csv(output_dir/name,index=False)
    metadata={"classification":"AUTHOR TOY 2 — NON-RESEARCH / NON-PRODUCTION","research_integration":False,
      "instruments":INSTRUMENTS,"traded_assets":TRADED,"Brent_role":"macro marker only",
      "feature_metadata":fmeta,"feature_sets":feature_sets,"state_counts":KS,"seeds":SEEDS,
      "model":"Custom Gaussian HMM, diagonal emission covariance, Baum-Welch EM, causal forward filtering.",
      "split":f"Chronological 70/30; cutoff={test.iloc[0]['decision_date']}; scaler and HMM fit on train only.",
      "test_inference":"Filtered P(S_t | X_1,...,X_t), no smoothing or full-sample Viterbi.",
      "correlation_alignment":"Exact shared return intervals, identical start and end dates.",
      "processing_version":meta.get("processing_version"),"source_inventory_fingerprint":meta.get("source_inventory_fingerprint"),
      "decision_panel_fingerprint":pm.get("source_inventory_fingerprint"),"no_trading_or_portfolio_metrics":True}
    (output_dir/"run_metadata.json").write_text(json.dumps(metadata,indent=2,default=str),encoding="utf-8")
    report=render_report(frames["model_comparison.csv"],frames["state_profiles.csv"],frames["traded_asset_state_characterization.csv"],fmeta,test.iloc[0]["decision_date"])
    report_path.parent.mkdir(parents=True,exist_ok=True); report_path.write_text(report,encoding="utf-8")
    print(f"AUTHOR TOY 2 complete: {len(metrics)} model fits; report={report_path}")
    return {"frames":frames,"metadata":metadata,"report":report}

def render_report(metrics,profiles,chars,fmeta,cutoff):
    lines=["# AUTHOR TOY 2 — Macro Regime Discovery (HMM)","",
    "> NON-RESEARCH / NON-PRODUCTION. Exploratory state discovery only; not part of Global Macro Research, Stage 2, Selector, portfolio, or production.","",
    "## Question","","Do observations support persistent latent states beyond one Gaussian state, and do intermarket features add useful structure?","","## Fixed design","",
    "- IMOEX, CNY/RUB, RGBI are traded assets for ex-post characterization; Brent is a macro marker only.",
    f"- CORE: {fmeta['core_feature_count']} features: momentum 5/20 and volatility 20/60 for each market.",
    f"- INTERMARKET: {fmeta['intermarket_feature_count']} features: CORE + correlations 20/60 for all six pairs + three relative momentum differences.",
    "- Correlations use exact shared return intervals; all features are prior-only and complete-case.",
    "- Gaussian HMM, diagonal emissions, Baum-Welch EM; five initializations for K=2/3/4.",
    "- K=1 is the no-switching baseline. K>1 must beat it; otherwise no evidence for discrete states.",
    "- Chronological 70/30; scaler/model fit on train only; frozen parameters and causal forward filter on test.",
    f"- Test begins: {cutoff}. No smoothing or full-sample Viterbi decoding.","",
    "## Coverage","",f"- Complete rows: {fmeta['feature_rows_n']}",f"- Rejections: {json.dumps(fmeta['rejected_decisions'])}","",
    "## Model comparison","","| Features | K | Train BIC | Test mean log score | Seed ARI | Converged |","|---|---:|---:|---:|---:|---|"]
    for r in metrics.itertuples(): lines.append(f"| {r.feature_set} | {r.k} | {r.train_bic:.2f} | {r.test_mean_log_score:.5f} | {r.seed_stability_ari:.3f} | {r.converged} |")
    lines += ["","BIC and test log scores are compared only within each feature set; neither is directly comparable across CORE and INTERMARKET because dimensions differ. Across feature sets, inspect occupancy, transitions, stability and ex-post outcome profiles descriptively.","",
    "## State occupancy","","| Features | Split | State | N | Occupancy | Mean posterior | Expected duration (obs) |","|---|---|---:|---:|---:|---:|---:|"]
    for r in profiles.itertuples(): lines.append(f"| {r.feature_set} | {r.split} | {r.state} | {r.n} | {r.occupancy:.3f} | {r.mean_posterior:.3f} | {r.expected_duration_obs:.1f} |")
    lines += ["","## Ex-post traded-asset characterization","","Forward H5/H20 returns are not model inputs or fitting targets. Brent is excluded."]
    if not chars.empty:
        g=chars.groupby(["k","asset","horizon","state"])["forward_log_return"].agg(["count","mean","median","std"]).reset_index()
        lines += ["","| K | Asset | H | State | N | Mean | Median | Std |","|---:|---|---:|---:|---:|---:|---:|---:|"]
        for r in g.itertuples(): lines.append(f"| {r.k} | {r.asset} | H{r.horizon} | {r.state} | {r.count} | {r.mean:.5f} | {r.median:.5f} | {r.std:.5f} |")
    lines += ["","## Interpretation limits","",
    "- A model with K>1 will partition data by construction; that alone does not establish natural macro regimes.",
    "- Overlapping rolling features can create persistence mechanically; duration alone is not proof of regimes.",
    "- Diagonal covariance assumes conditional independence within state; chosen to control parameter count.",
    "- Useful states require better held-out log score than K=1, supportive within-set BIC, non-degenerate occupancy, seed stability, and interpretable profiles.",
    "- Forward returns are descriptive only. No strategy, signal, causality, or production integration is tested.",""]
    return "\n".join(lines)

def main():
    p=argparse.ArgumentParser(description="AUTHOR TOY 2 — Macro Regime Discovery HMM")
    p.add_argument("--processed-db",type=Path,default=DEFAULT_PROCESSED); p.add_argument("--decision-panel-db",type=Path,default=DEFAULT_PANEL)
    p.add_argument("--output-dir",type=Path,default=DEFAULT_OUT); p.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    a=p.parse_args(); run(a.processed_db,a.decision_panel_db,a.output_dir,a.report)
if __name__=="__main__": main()
