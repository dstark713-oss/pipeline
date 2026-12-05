"""CLI runner for frozen Stage 4 model training."""
import argparse, json
from pathlib import Path
import pandas as pd
from .config import DEFAULT_OUTPUT, DEFAULT_REPORT
from .modeling import run_stage4

def parse_args():
 p=argparse.ArgumentParser(description="Fit frozen panel-direction models and generate Stage 3-aligned OOS probabilities.")
 p.add_argument("--input-dir",type=Path,default=DEFAULT_OUTPUT)
 p.add_argument("--validation-dir",type=Path,default=DEFAULT_OUTPUT/"validation")
 p.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT)
 p.add_argument("--report-dir",type=Path,default=DEFAULT_REPORT)
 return p.parse_args()
def main():
 a=parse_args(); target=a.input_dir/"target_dataset.parquet"; feature=a.input_dir/"feature_matrix.parquet"
 required=[target,feature,a.validation_dir/"walk_forward_folds.csv",a.validation_dir/"fold_assignments.csv",a.validation_dir/"baseline_oos_predictions.parquet"]
 missing=[str(p) for p in required if not p.exists()]
 if missing: raise FileNotFoundError(f"Stage 1/2 and Stage 3 artifacts required: {missing}")
 print("[1/3] Reading frozen Stage 1/2 and Stage 3 artifacts.",flush=True)
 targets=pd.read_parquet(target); features=pd.read_parquet(feature)
 print("[2/3] Verifying Stage 3 artifacts and running 180 frozen fits.",flush=True)
 result=run_stage4(targets,features,a.validation_dir,a.output_dir,input_paths=required)
 a.report_dir.mkdir(parents=True,exist_ok=True); fits=result["fit_manifest"]; pred=result["predictions"]
 lines=[
 "# Panel Direction — Stage 4 Model Training Report","",
 "## Scope",
 "Trained the pre-registered Logistic Regression and Gradient Boosting candidates on the exact Stage 3 expanding walk-forward folds.",
 "This report records implementation and artifact integrity only. It does not select a model, claim predictive skill, test significance, or evaluate economics.","",
 "## Frozen experiment family",
 "- Algorithms: Logistic Regression and HistGradientBoostingClassifier.",
 "- Six frozen feature specifications from config.py; horizons H=5/20/60.",
 "- Five chronological OOS folds per horizon; 180 independent fits in total.",
 "- No tuning, feature search, calibration, probability post-processing, or economic simulation.","",
 "## Fit and prediction integrity",
 f"- Completed fits: {len(fits)} (expected 180).",
 f"- OOS prediction rows: {len(pred):,}.",
 f"- Unique model/spec/horizon/fold combinations: {fits[['model_name','feature_spec','horizon','fold']].drop_duplicates().shape[0]}.",
 f"- Probability range: [{pred.p_up_model.min():.8f}, {pred.p_up_model.max():.8f}].",
 f"- All model probabilities finite and within [0,1]: {bool(pred.p_up_model.notna().all() and pred.p_up_model.between(0,1).all())}.",
 "- Every candidate uses the exact Stage 3 OOS keys and unchanged Stage 3 baseline values.",
 "- Stage 3 fold manifest, date-level role assignments and baseline predictions were reconstructed and compared before fitting.","",
 "## Fold-level fit counts",
 fits.groupby(["horizon","fold"]).agg(fits=("model_name","size"),n_train=("n_train","first"),n_oos=("n_oos","first")).reset_index().to_string(index=False),"",
 "## Frozen model parameters",
 json.dumps(result["metadata"]["model_configs"],indent=2),"",
 "## Preprocessing and missingness",
 "- Logistic Regression: median imputation and standard scaling fit on each training fold only.",
 "- Gradient Boosting: median imputation fit on each training fold only; no scaling.",
 "- A feature entirely missing in a training fold causes a hard failure.",
 "- Per-fit training feature missingness is recorded in the local fit manifest.","",
 "## Warnings",
 f"- Fits with non-empty warnings: {int(fits.fit_warnings.map(lambda x: x != '[]').sum())}.",
 "- Logistic Regression convergence warnings cause a hard failure; no failed fit is silently replaced.","",
 "## Local artifacts",
 f"- Predictions: {result['prediction_path']}",
 f"- Fit manifest: {result['fit_manifest_path']}",
 f"- Run metadata: {result['metadata_path']}",
 "- Raw machine artifacts remain local and ignored by Git. Push this Markdown report for review.","",
 "## Boundary",
 "Stage 4 is a training and OOS probability-generation stage only. Stage 5 owns Brier Skill, log loss, calibration, dependence-aware inference and multiplicity correction. No model winner or economic value is asserted."
 ]
 report=a.report_dir/"PANEL_DIRECTION_STAGE4_MODEL_REPORT.md"
 report.write_text("\n".join(str(x) for x in lines)+"\n",encoding="utf-8")
 print(f"[3/3] Complete. Push report: {report}",flush=True)
if __name__=="__main__": main()
