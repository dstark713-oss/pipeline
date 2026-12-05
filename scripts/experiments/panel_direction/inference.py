"""Dependence-aware inference for frozen Stage 4 panel-direction predictions."""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, log_loss, roc_auc_score
from .config import HORIZONS, MODEL_CANDIDATES, MODEL_FEATURE_SPECS, SEED

PRIMARY_HAC_LAG = 59
HAC_SENSITIVITY_LAGS = (59, 119, 239)
BOOTSTRAP_BLOCK_LENGTHS = (60, 120, 240)
BOOTSTRAP_REPLICATES = 1000
ALPHA = 0.05
PREDICTION_COLUMNS = ["date","target_date","horizon","fold","label_up","model_name",
 "feature_spec","p_up_model","p_up_prevalence","p_up_sign_last_block","sign_baseline_available"]
KEYS = ["horizon","fold","date"]
COMBO_KEYS = ["model_name","feature_spec","horizon"]

def _require(frame, columns, name):
    missing=set(columns).difference(frame.columns)
    if missing: raise ValueError(f"{name} missing columns: {sorted(missing)}")

def _holm_adjust(p_values):
    p=np.asarray(p_values,dtype=float)
    if p.ndim!=1 or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError("Holm correction requires finite p-values in [0,1].")
    m=len(p); order=np.argsort(p,kind="mergesort")
    adj_sorted=np.minimum(np.maximum.accumulate((m-np.arange(m))*p[order]),1.0)
    adjusted=np.empty(m); adjusted[order]=adj_sorted
    return adjusted

def _hac_mean_test(values,max_lag):
    x=np.asarray(values,dtype=float); x=x[np.isfinite(x)]; n=len(x)
    if n<2: raise ValueError("At least two observations are required for HAC inference.")
    mean=float(x.mean()); centered=x-mean; lag=min(int(max_lag),n-1)
    lrv=float(np.dot(centered,centered)/n)
    for k in range(1,lag+1):
        gamma=float(np.dot(centered[k:],centered[:-k])/n)
        lrv += 2*(1-k/(lag+1))*gamma
    se=math.sqrt(max(lrv,0)/n)
    if se==0:
        z=math.inf if mean>0 else (-math.inf if mean<0 else 0.0)
        p=0.0 if mean>0 else (1.0 if mean<0 else 0.5)
    else:
        z=mean/se; p=0.5*math.erfc(z/math.sqrt(2))
    return {"mean_improvement":mean,"hac_se":se,
      "hac_ci95_low":mean-1.959963984540054*se,
      "hac_ci95_high":mean+1.959963984540054*se,
      "hac_z":z,"p_one_sided":p,"hac_lag":lag}

def _circular_mbb_indices(n,block_length,reps,rng):
    block=min(int(block_length),n); blocks=int(math.ceil(n/block))
    starts=rng.integers(0,n,size=(reps,blocks)); offsets=np.arange(block)
    idx=(starts[:,:,None]+offsets[None,None,:])%n
    return idx.reshape(reps,-1)[:,:n]

def _moving_block_bss_ci(fold_losses,block_length,reps,seed):
    rng=np.random.default_rng(seed); sum_model=np.zeros(reps); sum_base=np.zeros(reps); total_n=0
    for lm,lb in fold_losses:
        lm=np.asarray(lm,float); lb=np.asarray(lb,float)
        if len(lm)!=len(lb) or not len(lm): raise ValueError("Invalid fold losses for bootstrap.")
        idx=_circular_mbb_indices(len(lm),block_length,reps,rng)
        sum_model += lm[idx].sum(axis=1); sum_base += lb[idx].sum(axis=1); total_n += len(lm)
    if np.any(sum_base<=0): raise ValueError("Bootstrap prevalence Brier loss must be positive.")
    bss=1-sum_model/sum_base
    return {"block_length":int(block_length),"replicates":int(reps),
      "bss_ci95_low":float(np.quantile(bss,.025)),
      "bss_ci95_high":float(np.quantile(bss,.975)),
      "bootstrap_probability_bss_positive":float(np.mean(bss>0)),
      "bss_bootstrap_median":float(np.median(bss)),"n_oos":int(total_n)}

def _validate_predictions(predictions):
    _require(predictions,PREDICTION_COLUMNS,"Stage 4 predictions")
    f=predictions.loc[:,PREDICTION_COLUMNS].copy()
    f["date"]=pd.to_datetime(f.date).dt.normalize()
    f["target_date"]=pd.to_datetime(f.target_date).dt.normalize()
    for c in ("horizon","fold","label_up"):
        numeric=pd.to_numeric(f[c],errors="raise")
        if not np.isfinite(numeric.to_numpy(dtype=float)).all() or not np.equal(numeric, np.floor(numeric)).all():
            raise ValueError(f"{c} must contain finite integer values.")
        f[c]=numeric.astype(int)
    for c in ("p_up_model","p_up_prevalence","p_up_sign_last_block"): f[c]=pd.to_numeric(f[c],errors="raise").astype(float)
    if f[["date","target_date"]].isna().any().any(): raise ValueError("Dates must be present.")
    if f.target_date.le(f.date).any(): raise ValueError("Every forward target_date must be later than its formation date.")
    if f.duplicated(["model_name","feature_spec",*KEYS]).any(): raise ValueError("Duplicate Stage 4 prediction keys.")
    if set(f.model_name.unique())!=set(MODEL_CANDIDATES): raise ValueError("Unexpected Stage 4 model family.")
    if set(f.feature_spec.unique())!=set(MODEL_FEATURE_SPECS): raise ValueError("Unexpected feature specification family.")
    if set(f.horizon.unique())!=set(HORIZONS): raise ValueError("Unexpected horizon family.")
    if not set(f.label_up.unique()).issubset({0,1}): raise ValueError("Labels must be binary.")
    for c in ("p_up_model","p_up_prevalence","p_up_sign_last_block"):
        if not np.isfinite(f[c]).all() or not f[c].between(0,1).all():
            raise ValueError(f"{c} must be finite probabilities in [0,1].")
    expected={(m,s,int(h)) for m in MODEL_CANDIDATES for s in MODEL_FEATURE_SPECS for h in HORIZONS}
    actual=set(map(tuple,f[COMBO_KEYS].drop_duplicates().itertuples(index=False,name=None)))
    if actual!=expected or len(actual)!=36: raise ValueError("Expected exactly 36 frozen model/spec/horizon comparisons.")
    for h,g in f.groupby("horizon"):
        folds=sorted(g.fold.unique().tolist())
        if folds!=[1,2,3,4,5]: raise ValueError(f"Expected five OOS folds for H={h}; got {folds}.")
    for c in ("label_up","target_date","p_up_prevalence","p_up_sign_last_block","sign_baseline_available"):
        if (f.groupby(KEYS,dropna=False)[c].nunique(dropna=False)>1).any():
            raise ValueError(f"Stage 4 shared field {c} differs across candidates.")
    # OOS sample sizes legitimately differ by horizon because forward labels
    # require valid endpoints. Compare candidate key sets only within a horizon.
    references={}
    for key,g in f.groupby(COMBO_KEYS,sort=False):
        horizon=int(key[2])
        keys=g[KEYS].sort_values(KEYS).reset_index(drop=True)
        if horizon not in references:
            references[horizon]=keys
        else:
            try:
                pd.testing.assert_frame_equal(references[horizon],keys,check_dtype=False)
            except AssertionError as exc:
                raise ValueError(f"Candidate {key} has different OOS keys within H={horizon}.") from exc
    for h,g in f.groupby("horizon"):
        dates=g[["fold","date"]].drop_duplicates().sort_values("date").date
        if not dates.is_monotonic_increasing or dates.duplicated().any():
            raise ValueError(f"OOS dates are not unique and chronological for H={h}.")
    return f.sort_values(["horizon","date","fold","model_name","feature_spec"]).reset_index(drop=True)

def _metrics(g):
    y=g.label_up.to_numpy(int); p=g.p_up_model.to_numpy(float)
    p0=g.p_up_prevalence.to_numpy(float); ps=g.p_up_sign_last_block.to_numpy(float)
    lm=float(np.mean((y-p)**2)); lb=float(np.mean((y-p0)**2)); ls=float(np.mean((y-ps)**2))
    eps=1e-15
    return {"n_oos":len(g),"positive_share":float(y.mean()),"mean_p_model":float(p.mean()),
      "mean_p_prevalence":float(p0.mean()),"brier_model":lm,"brier_prevalence":lb,
      "brier_skill_vs_prevalence":float(1-lm/lb) if lb>0 else np.nan,
      "brier_sign_baseline":ls,"brier_skill_vs_sign":float(1-lm/ls) if ls>0 else np.nan,
      "log_loss_model":float(log_loss(y,np.clip(p,eps,1-eps),labels=[0,1])),
      "log_loss_prevalence":float(log_loss(y,np.clip(p0,eps,1-eps),labels=[0,1])),
      "roc_auc":float(roc_auc_score(y,p)) if len(np.unique(y))==2 else np.nan,
      "accuracy_at_0_5":float(accuracy_score(y,p>=.5)),
      "balanced_accuracy_at_0_5":float(balanced_accuracy_score(y,p>=.5)),
      "calibration_in_the_large":float(y.mean()-p.mean()),
      "sign_baseline_accuracy":float(accuracy_score(y,ps>=.5))}

def _comparison(frame,model,spec,horizon,reps):
    g=frame.loc[frame.model_name.eq(model)&frame.feature_spec.eq(spec)&frame.horizon.eq(horizon)].sort_values(["date","fold"]).reset_index(drop=True)
    y=g.label_up.to_numpy(int); p=g.p_up_model.to_numpy(float); p0=g.p_up_prevalence.to_numpy(float)
    lm=(y-p)**2; lb=(y-p0)**2; d=lb-lm
    hac=_hac_mean_test(d,PRIMARY_HAC_LAG); fold_rows=[]; fold_losses=[]
    for fold,part in g.groupby("fold",sort=True):
        fy=part.label_up.to_numpy(int); fp=part.p_up_model.to_numpy(float); fb=part.p_up_prevalence.to_numpy(float)
        flm=(fy-fp)**2; flb=(fy-fb)**2; delta=flb-flm; fold_losses.append((flm,flb))
        bm=float(flm.mean()); bb=float(flb.mean())
        fold_rows.append({"model_name":model,"feature_spec":spec,"horizon":int(horizon),"fold":int(fold),
          "n_oos":len(part),"positive_share":float(fy.mean()),"brier_model":bm,"brier_prevalence":bb,
          "brier_skill_vs_prevalence":float(1-bm/bb) if bb>0 else np.nan,
          "mean_brier_improvement":float(delta.mean()),"mean_p_model":float(fp.mean())})
    loo=[]
    for omitted in sorted(g.fold.unique()):
        keep=g.loc[g.fold.ne(omitted)]; ky=keep.label_up.to_numpy(int)
        loo.append(float(np.mean((ky-keep.p_up_prevalence.to_numpy(float))**2-(ky-keep.p_up_model.to_numpy(float))**2)))
    boot_rows=[]; seed_base=SEED+int(horizon)*100000+list(MODEL_CANDIDATES).index(model)*10000+list(MODEL_FEATURE_SPECS).index(spec)*100
    for block in BOOTSTRAP_BLOCK_LENGTHS:
        boot=_moving_block_bss_ci(fold_losses,block,reps,seed_base+block)
        boot_rows.append({"model_name":model,"feature_spec":spec,"horizon":int(horizon),**boot})
    result={"model_name":model,"feature_spec":spec,"horizon":int(horizon),**_metrics(g),
      "mean_brier_improvement":hac["mean_improvement"],"hac_lag_primary":hac["hac_lag"],
      "hac_se_primary":hac["hac_se"],"hac_ci95_low_primary":hac["hac_ci95_low"],
      "hac_ci95_high_primary":hac["hac_ci95_high"],"hac_z_primary":hac["hac_z"],
      "p_one_sided_raw":hac["p_one_sided"],"positive_folds":int(sum(x["mean_brier_improvement"]>0 for x in fold_rows)),
      "fold_count":len(fold_rows),"min_leave_one_fold_out_improvement":min(loo),
      "all_leave_one_fold_out_positive":all(x>0 for x in loo)}
    for lag in HAC_SENSITIVITY_LAGS:
        test=_hac_mean_test(d,lag)
        result[f"hac{lag}_ci95_low"]=test["hac_ci95_low"]; result[f"hac{lag}_ci95_high"]=test["hac_ci95_high"]
        result[f"hac{lag}_p_one_sided"]=test["p_one_sided"]
    return result,fold_rows,boot_rows

def run_stage5(predictions,output_dir,input_path=None,bootstrap_replicates=BOOTSTRAP_REPLICATES):
    if bootstrap_replicates<100: raise ValueError("Use at least 100 bootstrap replicates.")
    frame=_validate_predictions(predictions); cr=[]; fr=[]; br=[]
    for model in MODEL_CANDIDATES:
        for spec in MODEL_FEATURE_SPECS:
            for h in HORIZONS:
                r,folds,boots=_comparison(frame,model,spec,int(h),int(bootstrap_replicates))
                cr.append(r); fr.extend(folds); br.extend(boots)
    comparisons=pd.DataFrame(cr); comparisons["p_holm_adjusted"]=_holm_adjust(comparisons.p_one_sided_raw.to_numpy())
    bootstrap=pd.DataFrame(br)
    gate=bootstrap.pivot(index=COMBO_KEYS,columns="block_length",values="bss_ci95_low").rename(
      columns={n:f"mbb{n}_ci95_low" for n in BOOTSTRAP_BLOCK_LENGTHS}).reset_index()
    comparisons=comparisons.merge(gate,on=COMBO_KEYS,how="left",validate="one_to_one")
    comparisons["statistical_gate_pass"]=(
      comparisons.brier_skill_vs_prevalence.gt(0)&comparisons.hac_ci95_low_primary.gt(0)&
      comparisons.p_holm_adjusted.lt(ALPHA)&
      comparisons[[f"mbb{n}_ci95_low" for n in BOOTSTRAP_BLOCK_LENGTHS]].gt(0).all(axis=1)&
      comparisons.positive_folds.ge(4)&comparisons.all_leave_one_fold_out_positive)
    comparisons=comparisons.sort_values(["p_holm_adjusted","brier_skill_vs_prevalence"],ascending=[True,False]).reset_index(drop=True)
    folds=pd.DataFrame(fr).sort_values(["horizon","model_name","feature_spec","fold"]).reset_index(drop=True)
    bootstrap=bootstrap.sort_values(["horizon","model_name","feature_spec","block_length"]).reset_index(drop=True)
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    cp=out/"stage5_comparison_results.csv"; fp=out/"stage5_fold_results.csv"; bp=out/"stage5_bootstrap_sensitivity.csv"
    comparisons.to_csv(cp,index=False); folds.to_csv(fp,index=False); bootstrap.to_csv(bp,index=False)
    digest=None
    if input_path is not None and Path(input_path).exists():
        sha=hashlib.sha256()
        with Path(input_path).open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""): sha.update(chunk)
        digest=sha.hexdigest()
    metadata={"experiment":"panel_direction","stage":"stage5_statistical_inference",
      "created_utc":pd.Timestamp.now(tz="UTC").isoformat(),"input_path":str(input_path) if input_path else None,
      "input_sha256":digest,"input_rows":len(frame),"comparison_count":len(comparisons),
      "fold_result_rows":len(folds),"bootstrap_result_rows":len(bootstrap),
      "bootstrap_replicates":int(bootstrap_replicates),"primary_hac_lag":PRIMARY_HAC_LAG,
      "hac_sensitivity_lags":list(HAC_SENSITIVITY_LAGS),"bootstrap_block_lengths":list(BOOTSTRAP_BLOCK_LENGTHS),
      "multiplicity":"Holm step-down across all 36 primary one-sided HAC p-values",
      "statistical_gate_pass_count":int(comparisons.statistical_gate_pass.sum()),"seed":SEED}
    mp=out/"stage5_run_metadata.json"; mp.write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    return {"comparisons":comparisons,"fold_results":folds,"bootstrap_results":bootstrap,
      "comparison_path":cp,"fold_path":fp,"bootstrap_path":bp,"metadata_path":mp,"metadata":metadata}

def _md_table(frame,columns,headers,digits=5):
    lines=["| "+" | ".join(headers)+" |","| "+" | ".join(["---"]*len(headers))+" |"]
    for _,row in frame[columns].iterrows():
        vals=[]
        for v in row:
            vals.append("NA" if isinstance(v,(float,np.floating)) and not np.isfinite(v) else
              (f"{v:.{digits}f}" if isinstance(v,(float,np.floating)) else str(v)))
        lines.append("| "+" | ".join(vals)+" |")
    return "\n".join(lines)

def write_stage5_report(result,report_path):
    c=result["comparisons"]; m=result["metadata"]
    lines=["# Panel Direction — Stage 5 Statistical Inference Report","",
      "## Executive result","",
      f"- Frozen comparisons: {m['comparison_count']} (2 algorithms × 6 feature specifications × 3 horizons).",
      f"- OOS prediction rows checked: {m['input_rows']:,}.",
      f"- Candidates clearing the predeclared statistical gate: {m['statistical_gate_pass_count']}.",
      "- Predictive-skill inference only. No economic evaluation, portfolio simulation or trading rule was tested.","",
      "## Frozen inference protocol","",
      "- Primary metric: Brier Skill against the fold-specific matured-training prevalence baseline.",
      "- Paired loss improvement: prevalence Brier loss minus model Brier loss; positive favors the model.",
      f"- Primary HAC lag: {PRIMARY_HAC_LAG}; sensitivity lags: {', '.join(map(str,HAC_SENSITIVITY_LAGS))}.",
      f"- Moving-block bootstrap: {m['bootstrap_replicates']:,} replicates; block lengths {', '.join(map(str,BOOTSTRAP_BLOCK_LENGTHS))}; resampling within fold.",
      "- Holm family-wise correction across all 36 primary one-sided HAC tests.",
      "- Gate also requires positive bootstrap lower bounds at every block length, at least 4/5 positive folds and positive leave-one-fold-out effects.","",
      "## Primary comparison results","",
      _md_table(c,["model_name","feature_spec","horizon","n_oos","brier_skill_vs_prevalence",
        "mean_brier_improvement","hac_ci95_low_primary","p_one_sided_raw","p_holm_adjusted",
        "positive_folds","statistical_gate_pass"],
        ["Model","Feature spec","H","N","Brier Skill","Δ Brier loss","HAC 95% low","Raw p","Holm p","+ folds","Gate"]), "",
      "## Secondary diagnostics","",
      "Log loss, ROC-AUC, accuracy, balanced accuracy and calibration-in-the-large are descriptive only. Sign-last-block is a Brier/directional reference, not a second inferential family. Its log loss is omitted because it can issue exact 0/1 probabilities.","",
      _md_table(c.head(12),["model_name","feature_spec","horizon","log_loss_model","log_loss_prevalence",
        "roc_auc","accuracy_at_0_5","balanced_accuracy_at_0_5","calibration_in_the_large","brier_skill_vs_sign"],
        ["Model","Feature spec","H","Log loss","Prev. log loss","ROC-AUC","Accuracy","Balanced acc.","Calibration","BSS vs sign"]), "",
      "## Dependence sensitivity","",
      "HAC sensitivity confidence bounds for lags 119 and 239 are in the local comparison CSV. Moving-block bootstrap intervals for every candidate and all three block lengths are in the local bootstrap CSV. No lag or block length is selected after observing results.","",
      "## Interpretation and limitations","",
      "- Passing this gate establishes only statistical predictive skill against the frozen prevalence baseline. It does not establish tradability, net returns, causality or standalone portfolio value.",
      "- The target is adjusted-price-only and does not guarantee complete dividend/total-return treatment.",
      "- Fixed formation-date PIT TOP50 membership and endpoint-coverage rules retain the documented observed-subset limitations.",
      "- Previously inspected EDA2 findings and the earlier Level 2 Breadth × Dispersion null result are separate research context, not independent replications or part of these p-values.",
      "- If no candidate clears, close the panel-direction branch and evaluate the supported Level 1 RS Ridge selector. Do not invent a replacement regime proxy.",
      "- If a candidate clears, the next step is design of the full RS Ridge TOP10 × panel-direction × exposure-orchestrator economic test only; do not test classifier economics in isolation.","",
      "## Run provenance","",
      f"- Input: {m['input_path']}",
      f"- Input SHA-256: {m['input_sha256']}",
      f"- Created UTC: {m['created_utc']}",
      f"- Local comparison results: {result['comparison_path']}",
      f"- Local fold results: {result['fold_path']}",
      f"- Local bootstrap sensitivity: {result['bootstrap_path']}",
      f"- Local metadata: {result['metadata_path']}"]
    path=Path(report_path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(lines)+"\n",encoding="utf-8"); return path
