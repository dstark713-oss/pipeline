"""Frozen Stage 4 model fitting and OOS prediction generation."""
from __future__ import annotations
import hashlib, json, warnings
from pathlib import Path
from sklearn import __version__ as sklearn_version
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
import numpy as np
import pandas as pd
from .config import HORIZONS, MODEL_CANDIDATES, MODEL_FEATURE_SPECS, SEED
from .validation import (build_validation_plan, build_fold_assignments,
                         build_baseline_oos_predictions, fit_transform_fold)

MODEL_CONFIGS = {
 "logistic_regression": {"class":"LogisticRegression","penalty":"l2","C":1.0,
  "solver":"lbfgs","max_iter":2000,"tol":1e-4,"class_weight":None,
  "preprocessing":"median_imputation+standard_scaling"},
 "gradient_boosting": {"class":"HistGradientBoostingClassifier","loss":"log_loss",
  "learning_rate":0.05,"max_iter":100,"max_leaf_nodes":7,"min_samples_leaf":50,
  "l2_regularization":1.0,"early_stopping":False,"random_state":SEED,
  "preprocessing":"median_imputation"}
}
PREDICTION_KEYS=["horizon","fold","date"]
def _require(frame, cols, name):
 missing=set(cols)-set(frame.columns)
 if missing: raise ValueError(f"{name} missing columns: {sorted(missing)}")
def _dates(frame, cols):
 out=frame.copy()
 for c in cols: out[c]=pd.to_datetime(out[c]).dt.normalize()
 return out
def _compare(actual, expected, name, keys):
 _require(actual, list(expected.columns), name)
 a=actual.loc[:,expected.columns].sort_values(keys).reset_index(drop=True)
 e=expected.sort_values(keys).reset_index(drop=True)
 try: pd.testing.assert_frame_equal(a,e,check_dtype=False,check_exact=False,rtol=1e-12,atol=1e-12)
 except AssertionError as exc: raise ValueError(f"Persisted Stage 3 {name} mismatch: {exc}") from exc
def verify_stage3_artifacts(targets, features, validation_dir):
 """Reconstruct and verify persisted Stage 3 manifest, roles and baselines."""
 d=Path(validation_dir)
 paths={n:d/n for n in ("walk_forward_folds.csv","fold_assignments.csv","baseline_oos_predictions.parquet")}
 missing=[str(p) for p in paths.values() if not p.exists()]
 if missing: raise FileNotFoundError(f"Missing Stage 3 artifacts: {missing}")
 folds, manifest=build_validation_plan(targets)
 roles=build_fold_assignments(targets,folds)
 baseline=build_baseline_oos_predictions(targets,features,folds)
 pm=pd.read_csv(paths["walk_forward_folds.csv"],parse_dates=["train_start","train_end","purge_start","purge_end","test_start","test_end"])
 pa=pd.read_csv(paths["fold_assignments.csv"],parse_dates=["date","target_date"])
 pb=pd.read_parquet(paths["baseline_oos_predictions.parquet"])
 date_cols=["train_start","train_end","purge_start","purge_end","test_start","test_end"]
 _compare(_dates(pm,date_cols),_dates(manifest,date_cols),"fold manifest",["horizon","fold"])
 _compare(_dates(pa,["date","target_date"]),_dates(roles,["date","target_date"]),
          "fold assignments",["horizon","fold","date"])
 _compare(_dates(pb,["date","target_date"]),_dates(baseline,["date","target_date"]),
          "baseline OOS predictions",PREDICTION_KEYS)
 counts={int(h):len(fs) for h,fs in folds.items()}
 if counts!={5:5,20:5,60:5}: raise ValueError(f"Expected five folds per horizon; got {counts}")
 return folds, pm, pa, pb
def _new_model(name):
 if name=="logistic_regression":
  return LogisticRegression(penalty="l2",C=1.0,solver="lbfgs",max_iter=2000,tol=1e-4,class_weight=None)
 if name=="gradient_boosting":
  return HistGradientBoostingClassifier(loss="log_loss",learning_rate=0.05,max_iter=100,
   max_leaf_nodes=7,min_samples_leaf=50,l2_regularization=1.0,
   early_stopping=False,random_state=SEED)
 raise ValueError(f"Unknown model: {name}")
def _p_positive(model,x):
 classes=np.asarray(model.classes_)
 loc=np.flatnonzero(classes==1)
 if len(loc)!=1 or set(classes.tolist())!={0,1}:
  raise ValueError(f"Model classes are not binary [0,1]: {classes}")
 p=np.asarray(model.predict_proba(x),dtype=float)[:,int(loc[0])]
 if not np.isfinite(p).all() or ((p<0)|(p>1)).any():
  raise ValueError("Invalid model probabilities; expected finite values in [0,1].")
 return p
def _sha(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
 return h.hexdigest()
def run_stage4(targets,features,validation_dir,output_dir,input_paths=None):
 """Run all 180 frozen fits; fail closed on upstream mismatch or invalid output."""
 outdir=Path(output_dir); outdir.mkdir(parents=True,exist_ok=True)
 _require(targets,["date","target_date","horizon","label_up"],"target_dataset")
 targets=targets.copy()
 targets["date"]=pd.to_datetime(targets.date).dt.normalize()
 targets["target_date"]=pd.to_datetime(targets.target_date).dt.normalize()
 if targets.duplicated(["horizon","date"]).any(): raise ValueError("Duplicate target (horizon,date) keys.")
 labels=pd.to_numeric(targets.label_up.dropna())
 if not set(labels.unique()).issubset({0,1}): raise ValueError("Labels must be binary 0/1 or missing.")
 feats=sorted({f for spec in MODEL_FEATURE_SPECS.values() for f in spec})
 _require(features,["date",*feats],"feature_matrix")
 features=features.copy(); features["date"]=pd.to_datetime(features.date).dt.normalize()
 if features.date.duplicated().any(): raise ValueError("Duplicate feature dates.")
 folds,_,_,baselines=verify_stage3_artifacts(targets,features,validation_dir)
 if baselines.duplicated(PREDICTION_KEYS).any(): raise ValueError("Duplicate persisted Stage 3 baseline keys.")
 predictions=[]; fit_rows=[]; expected_keys=[]
 for horizon in HORIZONS:
  ht=targets.loc[targets.horizon.eq(horizon)].copy().reset_index(drop=True)
  merged=ht.merge(features[["date",*feats]],on="date",how="left",validate="one_to_one",sort=False,indicator=True)
  if merged._merge.ne("both").any():
   miss=merged.loc[merged._merge.ne("both"),"date"].head(10).astype(str).tolist()
   raise ValueError(f"Missing feature rows H={horizon}: {miss}")
  merged=merged.drop(columns="_merge")
  # Preserve Stage 3 target-row order: fold indices refer to this exact order.
  for fold in folds[int(horizon)]:
   train=merged.iloc[fold.train_indices]; test=merged.iloc[fold.test_indices]
   if set(fold.train_indices)&set(fold.test_indices): raise AssertionError("Train/test index overlap.")
   if not train.target_date.lt(fold.test_start).all(): raise AssertionError("Immature label in training.")
   if train.date.ge(fold.test_start).any(): raise AssertionError("Training row overlaps OOS period.")
   if test.date.min()!=fold.test_start or test.date.max()!=fold.test_end:
    raise AssertionError("OOS rows do not match Stage 3 fold boundaries.")
   if train.label_up.isna().any() or test.label_up.isna().any():
    raise AssertionError("Invalid labels entered training or OOS scoring.")
   y=train.label_up.astype(int).to_numpy()
   if set(np.unique(y))!={0,1}:
    raise ValueError(f"One-class training fold H={horizon} fold={fold.fold}.")
   expected=test[["date","horizon"]].copy(); expected["fold"]=int(fold.fold)
   expected_keys.append(expected[PREDICTION_KEYS])
   for model_name in MODEL_CANDIDATES:
    for spec_name,columns in MODEL_FEATURE_SPECS.items():
     xtr,xte,_=fit_transform_fold(train,test,list(columns),scale=(model_name=="logistic_regression"))
     model=_new_model(model_name)
     with warnings.catch_warnings(record=True) as caught:
      warnings.simplefilter("always"); model.fit(xtr,y)
     warning_text=[f"{w.category.__name__}: {w.message}" for w in caught]
     if any(issubclass(w.category,ConvergenceWarning) for w in caught):
      raise RuntimeError(f"Logistic Regression convergence failure H={horizon} fold={fold.fold} spec={spec_name}: {warning_text}")
     p=_p_positive(model,xte)
     if len(p)!=len(test): raise AssertionError("OOS prediction count mismatch.")
     frame=test[["date","target_date","horizon","label_up"]].copy()
     frame["fold"]=int(fold.fold); frame["model_name"]=model_name
     frame["feature_spec"]=spec_name; frame["p_up_model"]=p
     predictions.append(frame)
     missing_share=train.loc[:,list(columns)].replace([np.inf,-np.inf],np.nan).isna().mean().to_dict()
     fit_rows.append({
      "model_name":model_name,"feature_spec":spec_name,"horizon":int(horizon),"fold":int(fold.fold),
      "n_train":len(train),"n_oos":len(test),"train_positive_n":int((y==1).sum()),
      "train_negative_n":int((y==0).sum()),"train_prevalence":float(y.mean()),
      "feature_names":json.dumps(list(columns)),"train_feature_missing_share":json.dumps(missing_share,sort_keys=True),
      "preprocessing":MODEL_CONFIGS[model_name]["preprocessing"],
      "model_config":json.dumps(MODEL_CONFIGS[model_name],sort_keys=True),
      "sklearn_version":sklearn_version,"fit_warnings":json.dumps(warning_text)})
 pred=pd.concat(predictions,ignore_index=True)
 if len(fit_rows)!=180: raise AssertionError(f"Expected 180 fits, got {len(fit_rows)}.")
 if pred.duplicated(["model_name","feature_spec",*PREDICTION_KEYS]).any():
  raise AssertionError("Duplicate model OOS keys.")
 expected=pd.concat(expected_keys,ignore_index=True).sort_values(PREDICTION_KEYS).reset_index(drop=True)
 base=baselines.copy(); base["date"]=pd.to_datetime(base.date).dt.normalize()
 _compare(pred[PREDICTION_KEYS].drop_duplicates(),expected,"generated OOS key set",PREDICTION_KEYS)
 _compare(expected,base[PREDICTION_KEYS],"Stage 3 baseline OOS key set",PREDICTION_KEYS)
 pred=pred.merge(base[["date","horizon","fold","target_date","label_up",
  "p_up_prevalence","p_up_sign_last_block","sign_baseline_available"]],
  on=PREDICTION_KEYS,how="left",validate="many_to_one",suffixes=("","_baseline"),indicator=True)
 if pred._merge.ne("both").any(): raise AssertionError("Baseline join left unmatched model predictions.")
 if not np.array_equal(pd.to_datetime(pred.target_date).to_numpy(),pd.to_datetime(pred.target_date_baseline).to_numpy()) or not np.array_equal(pd.to_numeric(pred.label_up).to_numpy(),pd.to_numeric(pred.label_up_baseline).to_numpy()):
  raise AssertionError("Baseline join changed target identity.")
 pred=pred.drop(columns=["_merge","target_date_baseline","label_up_baseline"])
 if pred[["p_up_prevalence","p_up_sign_last_block"]].isna().any().any():
  raise AssertionError("Missing Stage 3 baseline values after join.")
 if not np.isfinite(pred.p_up_model).all() or not pred.p_up_model.between(0,1).all():
  raise AssertionError("Invalid model probability output.")
 pred=pred.sort_values(["horizon","fold","model_name","feature_spec","date"]).reset_index(drop=True)
 fits=pd.DataFrame(fit_rows).sort_values(["horizon","fold","model_name","feature_spec"]).reset_index(drop=True)
 pred_path=outdir/"model_predictions.parquet"; fit_path=outdir/"model_fit_manifest.csv"
 pred.to_parquet(pred_path,index=False); fits.to_csv(fit_path,index=False)
 frozen_config={"seed":SEED,"model_configs":MODEL_CONFIGS,
  "feature_specs":{k:list(v) for k,v in MODEL_FEATURE_SPECS.items()},"model_candidates":list(MODEL_CANDIDATES),"horizons":list(HORIZONS)}
 config_hash=hashlib.sha256(json.dumps(frozen_config,sort_keys=True).encode("utf-8")).hexdigest()
 metadata={"experiment":"panel_direction","stage":"stage4_model_training","implementation_version":"stage4_frozen_v1",
  "configuration_sha256":config_hash,"created_utc":pd.Timestamp.now(tz="UTC").isoformat(),
  "seed":SEED,"sklearn_version":sklearn_version,"model_configs":MODEL_CONFIGS,
  "feature_specs":{k:list(v) for k,v in MODEL_FEATURE_SPECS.items()},
  "model_candidates":list(MODEL_CANDIDATES),"horizons":list(HORIZONS),"fit_count":len(fits),
  "prediction_rows":len(pred),"inputs":{str(p):_sha(p) for p in (input_paths or []) if Path(p).exists()}}
 meta_path=outdir/"stage4_run_metadata.json"; meta_path.write_text(json.dumps(metadata,indent=2,default=str),encoding="utf-8")
 return {"predictions":pred,"fit_manifest":fits,"prediction_path":pred_path,
         "fit_manifest_path":fit_path,"metadata_path":meta_path,"metadata":metadata}
