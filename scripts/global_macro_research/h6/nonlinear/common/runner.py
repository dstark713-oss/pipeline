from __future__ import annotations

import json
import time
from pathlib import Path

from ...linear.data import DEFAULT_DB, DEFAULT_DECISION_DB, DEFAULT_OUTPUT, load_series, load_decision_dates
from ...linear.features import build_feature_panel
from .feature_registry import build_registry
from .walk_forward import run_walk_forward
from .evaluation import evaluate_predictions, period_robustness, robustness_gates
from .inference import build_inference
from .decisions import evaluate_gates

ROOT=Path(__file__).resolve().parents[6]
DEFAULT_OUTPUT_P3=ROOT/"data"/"gm_dataset"/"h6_nonlinear"
DEFAULT_REPORT=ROOT/"docs"/"research"/"global_macro_trading"/"reports"/"h6_phase3_nonlinear_report.md"


def run_nonlinear(input_db=DEFAULT_DB, decision_panel_db=DEFAULT_DECISION_DB,
                  output_dir=DEFAULT_OUTPUT_P3, report_path=DEFAULT_REPORT):
    started=time.perf_counter()
    print("[H6-P3] Loading read-only SQLite series and decision dates...",flush=True)
    metadata,series=load_series(input_db)
    dates=load_decision_dates(decision_panel_db,metadata)
    print(f"[H6-P3] Loaded {len(series)} series and {len(dates)} decision dates.",flush=True)

    print("[H6-P3] NumPy precomputing EDA feature panel once...",flush=True)
    panel,_=build_feature_panel(series,dates)
    registry=build_registry()
    print(f"[H6-P3] Panel ready: {len(panel):,} rows; {len(registry)} frozen features.",flush=True)

    pred,folds,audit=run_walk_forward(panel)
    metrics=evaluate_predictions(pred)
    periods=period_robustness(pred)
    robustness=robustness_gates(periods)
    matching_path=output_dir.parent/"h6_baselines"/"matching_oos_predictions.csv"
    inference=build_inference(pred,matching_path)
    local,summary=evaluate_gates(metrics,inference,robustness)

    output_dir.mkdir(parents=True,exist_ok=True)
    outputs={
        "predictions":output_dir/"nonlinear_oos_predictions.csv",
        "folds":output_dir/"fold_status.csv",
        "feature_audit":output_dir/"feature_availability.csv",
        "feature_registry":output_dir/"feature_registry.csv",
        "metrics":output_dir/"metrics.csv",
        "period_robustness":output_dir/"period_robustness.csv",
        "robustness_gates":output_dir/"robustness_gates.csv",
        "inference":output_dir/"inference_holm_124.csv",
        "local_gates":output_dir/"local_gates.csv",
        "family_verdict":output_dir/"family_verdict.csv",
        "metadata":output_dir/"run_metadata.json",
    }
    for key,frame in [("predictions",pred),("folds",folds),("feature_audit",audit),("feature_registry",registry),
                      ("metrics",metrics),("period_robustness",periods),("robustness_gates",robustness),
                      ("inference",inference),("local_gates",local),("family_verdict",summary)]:
        frame.to_csv(outputs[key],index=False)
    meta={"stage":"H6_PHASE3_NONLINEAR","processing_version":metadata.get("processing_version"),
          "source_inventory_fingerprint":metadata.get("source_inventory_fingerprint"),
          "sample_upper_bound_inclusive":metadata.get("sample_upper_bound_inclusive"),
          "targets":sorted(registry.instrument_id.unique().tolist()),"horizons":[5,20],
          "models":["decision_tree","hist_gradient_boosting"],"features_per_target":12,
          "feature_engineering":"NumPy precompute reused from Phase 2; 12-column fixed registry",
          "inference_family_size":124,"multiple_testing":"Holm FWER 0.05",
          "hac":"Newey-West Bartlett; lag H-1","parallelism":1,"seed":29,
          "prediction_rows":len(pred),"fold_records":len(folds)}
    outputs["metadata"].write_text(json.dumps(meta,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    report_path.parent.mkdir(parents=True,exist_ok=True)
    lines=["# H6 Phase 3 — Nonlinear challengers","",
           f"- Processing version: {meta['processing_version']}",
           f"- Panel rows: {len(panel):,}; prediction rows: {len(pred):,}; fold records: {len(folds):,}",
           f"- Runtime: {(time.perf_counter()-started)/60:.1f} minutes","",
           "## Model-family verdict","",summary.to_string(index=False) if not summary.empty else "No verdict rows.","",
           "## Local gates","",local.to_string(index=False) if not local.empty else "No local results.","",
           "## OOS metrics","",metrics.to_string(index=False) if not metrics.empty else "No metrics.","",
           "## Period robustness","",periods.to_string(index=False) if not periods.empty else "No period rows.","",
           "## Fixed 124-test inference family","",inference.to_string(index=False) if not inference.empty else "No inference rows.","",
           "## Fold status","",folds.groupby(["model","fold_status"],dropna=False).size().to_string() if not folds.empty else "No folds.","",
           "## Interpretation boundary","",
           "HAC/Newey-West tests use paired OOS loss differences and Bartlett weights with lag H-1. Holm is applied to the complete fixed family of 124 hypotheses; unavailable comparisons retain p=1. Random TOP-5 compares model-ranked five-instrument mean realized return with the same-date full-universe mean, the expected return of a uniformly random five-instrument subset. It is not a strategy or PnL simulation.",
           "Temporal robustness uses four predefined periods. Post-2024 degradation is assessed separately and is required for local survival. No Selector promotion is automatic."]
    report_path.write_text("\n".join(lines)+"\n",encoding="utf-8")
    outputs["report"]=report_path
    print(f"[H6-P3] Complete in {(time.perf_counter()-started)/60:.1f}m",flush=True)
    return outputs
