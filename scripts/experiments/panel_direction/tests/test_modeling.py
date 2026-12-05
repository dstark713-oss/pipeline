import tempfile, unittest
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.experiments.panel_direction.config import MODEL_CANDIDATES, MODEL_FEATURE_SPECS, SEED
from scripts.experiments.panel_direction.modeling import MODEL_CONFIGS, _new_model, _p_positive, verify_stage3_artifacts, run_stage4
from scripts.experiments.panel_direction.validation import build_validation_plan, build_fold_assignments, build_baseline_oos_predictions

def synthetic_inputs(n=200):
 dates=pd.bdate_range("2020-01-01",periods=n+61); rows=[]
 for h in (5,20,60):
  for i in range(n):
   rows.append({"date":dates[i],"target_date":dates[i+h],"horizon":h,"label_up":int((i%3)!=0)})
 targets=pd.DataFrame(rows); rng=np.random.default_rng(42); features=pd.DataFrame({"date":dates[:n]})
 for name in set(f for spec in MODEL_FEATURE_SPECS.values() for f in spec): features[name]=rng.normal(size=n)
 return targets,features

class Stage4ModelingTests(unittest.TestCase):
 def test_frozen_model_family_and_parameters(self):
  self.assertEqual(tuple(MODEL_CANDIDATES),("logistic_regression","gradient_boosting"))
  self.assertEqual(len(MODEL_FEATURE_SPECS),6); self.assertEqual(MODEL_CONFIGS["logistic_regression"]["C"],1.0)
  self.assertEqual(MODEL_CONFIGS["logistic_regression"],{
   "class":"LogisticRegression","penalty":"l2","C":1.0,"solver":"lbfgs",
   "max_iter":2000,"tol":1e-4,"class_weight":None,
   "preprocessing":"median_imputation+standard_scaling"})
  self.assertEqual(MODEL_CONFIGS["gradient_boosting"],{
   "class":"HistGradientBoostingClassifier","loss":"log_loss","learning_rate":0.05,
   "max_iter":100,"max_leaf_nodes":7,"min_samples_leaf":50,"l2_regularization":1.0,
   "early_stopping":False,"random_state":SEED,"preprocessing":"median_imputation"})
  self.assertIsNone(_new_model("logistic_regression").class_weight)
 def test_fixed_models_are_deterministic(self):
  rng=np.random.default_rng(20261206)
  x_train=rng.normal(size=(120,7)); x_test=rng.normal(size=(15,7))
  y=(x_train[:,0]+0.2*x_train[:,1]>0).astype(int)
  for name in MODEL_CANDIDATES:
   first=_new_model(name); second=_new_model(name)
   first.fit(x_train,y); second.fit(x_train,y)
   np.testing.assert_allclose(_p_positive(first,x_test),_p_positive(second,x_test),rtol=0,atol=1e-12)
 def test_positive_class_probability_uses_label_mapping(self):
  class Dummy:
   classes_=np.array([1,0])
   def predict_proba(self,x): return np.array([[.8,.2],[.3,.7]])
  np.testing.assert_allclose(_p_positive(Dummy(),None),[.8,.3])
 def test_single_class_model_rejected(self):
  class Dummy:
   classes_=np.array([0])
   def predict_proba(self,x): return np.ones((len(x),1))
  with self.assertRaisesRegex(ValueError,"binary"): _p_positive(Dummy(),np.zeros((2,1)))
 def _write_stage3(self,d,targets,features):
  folds,manifest=build_validation_plan(targets)
  manifest.to_csv(d/"walk_forward_folds.csv",index=False)
  build_fold_assignments(targets,folds).to_csv(d/"fold_assignments.csv",index=False)
  build_baseline_oos_predictions(targets,features,folds).to_parquet(d/"baseline_oos_predictions.parquet",index=False)
  return folds,manifest
 def test_exact_stage3_reconstruction_passes(self):
  targets,features=synthetic_inputs()
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp); self._write_stage3(d,targets,features)
   folds,*_=verify_stage3_artifacts(targets,features,d)
   self.assertEqual({h:len(v) for h,v in folds.items()},{5:5,20:5,60:5})
 def test_full_stage4_emits_complete_predictions_and_baselines(self):
  targets,features=synthetic_inputs()
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); validation=root/"validation"; output=root/"output"; validation.mkdir()
   self._write_stage3(validation,targets,features)
   result=run_stage4(targets,features,validation,output)
   pred=result["predictions"]; fits=result["fit_manifest"]
   self.assertEqual(len(fits),180)
   self.assertEqual(fits.groupby(["model_name","feature_spec","horizon","fold"]).ngroups,180)
   self.assertEqual(len(pred),3600)
   self.assertTrue(pred.p_up_model.between(0,1).all())
   self.assertTrue(np.isfinite(pred.p_up_model).all())
   self.assertFalse(pred.duplicated(["model_name","feature_spec","horizon","fold","date"]).any())
   self.assertTrue(pred[["p_up_prevalence","p_up_sign_last_block"]].notna().all().all())
   baseline=build_baseline_oos_predictions(targets,features,build_validation_plan(targets)[0])
   sample=pred.loc[pred.model_name.eq("logistic_regression") & pred.feature_spec.eq("core")]
   joined=sample.merge(baseline,on=["horizon","fold","date"],suffixes=("_model","_stage3"),validate="one_to_one")
   np.testing.assert_allclose(joined.p_up_prevalence_model,joined.p_up_prevalence_stage3,rtol=0,atol=0)
   np.testing.assert_allclose(joined.p_up_sign_last_block_model,joined.p_up_sign_last_block_stage3,rtol=0,atol=0)
   self.assertTrue(result["prediction_path"].exists())
 def test_manifest_mismatch_fails_closed(self):
  targets,features=synthetic_inputs()
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp); _,manifest=self._write_stage3(d,targets,features)
   bad=manifest.copy(); bad.loc[0,"test_n"]+=1; bad.to_csv(d/"walk_forward_folds.csv",index=False)
   with self.assertRaisesRegex(ValueError,"fold manifest mismatch"): verify_stage3_artifacts(targets,features,d)
 def test_baseline_mismatch_fails_closed(self):
  targets,features=synthetic_inputs()
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp); self._write_stage3(d,targets,features)
   base=pd.read_parquet(d/"baseline_oos_predictions.parquet")
   base.loc[0,"p_up_prevalence"]=0.123456
   base.to_parquet(d/"baseline_oos_predictions.parquet",index=False)
   with self.assertRaisesRegex(ValueError,"baseline OOS predictions mismatch"):
    verify_stage3_artifacts(targets,features,d)
 def test_assignment_mismatch_fails_closed(self):
  targets,features=synthetic_inputs()
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp); folds,manifest=self._write_stage3(d,targets,features)
   roles=build_fold_assignments(targets,folds); roles.loc[0,"role"]="test"; roles.to_csv(d/"fold_assignments.csv",index=False)
   with self.assertRaisesRegex(ValueError,"fold assignments mismatch"): verify_stage3_artifacts(targets,features,d)

if __name__=="__main__": unittest.main()
