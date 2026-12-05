import argparse
import json
from pathlib import Path
import pandas as pd
from .config import DEFAULT_DB,DEFAULT_MEMBERSHIP,DEFAULT_OUTPUT,DEFAULT_REPORT,HORIZONS,MIN_TARGET_COVERAGE,ALL_FEATURES
from .data import load_inputs
from .features import build_features,feature_audit
from .targets import build_targets

def parse_args():
    p=argparse.ArgumentParser(description="Build panel-direction target and feature datasets only.")
    p.add_argument("--db",type=Path,default=DEFAULT_DB)
    p.add_argument("--membership",type=Path,default=DEFAULT_MEMBERSHIP)
    p.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT)
    p.add_argument("--report-dir",type=Path,default=DEFAULT_REPORT)
    p.add_argument("--min-target-coverage",type=float,default=MIN_TARGET_COVERAGE)
    return p.parse_args()

def main():
    a=parse_args(); a.output_dir.mkdir(parents=True,exist_ok=True); a.report_dir.mkdir(parents=True,exist_ok=True)
    print("[1/4] Loading established read-only PIT membership and adjusted prices.",flush=True)
    membership,prices,returns,calendar=load_inputs(a.db,a.membership)
    print(f"membership dates={membership.tradedate.nunique():,}; securities={membership.secid.nunique():,}; sessions={len(calendar):,}",flush=True)
    print("[2/4] Building fixed-cohort forward targets.",flush=True)
    targets=build_targets(membership,prices,calendar,HORIZONS,a.min_target_coverage)
    targets.to_parquet(a.output_dir/"target_dataset.parquet",index=False)
    print("[3/4] Building date-level feature matrix.",flush=True)
    features=build_features(membership,prices,returns); audit=feature_audit(features)
    features.to_parquet(a.output_dir/"feature_matrix.parquet",index=False)
    audit.to_csv(a.output_dir/"feature_audit.csv",index=False,encoding="utf-8-sig")
    meta={"experiment":"panel_direction","stage":"target_and_feature_dataset",
      "membership_dates":int(membership.tradedate.nunique()),"membership_rows":len(membership),
      "unique_securities":int(membership.secid.nunique()),"calendar_sessions":len(calendar),
      "target_rows":len(targets),"target_valid_rows":int(targets.label_up.notna().sum()),
      "feature_rows":len(features),"feature_columns":list(ALL_FEATURES),"horizons":list(HORIZONS),
      "target_min_coverage":a.min_target_coverage,"price_basis":"adjusted_close",
      "dividend_total_return_limitation":True,"source_database_modified":False}
    (a.output_dir/"run_metadata.json").write_text(json.dumps(meta,indent=2,default=str),encoding="utf-8")
    valid=targets.loc[targets.label_up.notna()]
    summary=valid.groupby("horizon").agg(n_dates=("date","nunique"),positive_share=("label_up","mean"),
      mean_target_return=("target_return","mean"),median_coverage=("coverage","median"),min_coverage=("coverage","min")).reset_index()
    report=["# Panel Direction — Stage 1/2 Dataset Build","","## Scope",
      "Targets and features only. No model fitting, walk-forward validation, predictive-skill test or economic evaluation.",
      "","## Target contract","Formation-date PIT cohort is fixed and initially equal-weighted.",
      "Forward return is the arithmetic mean of valid constituent adjusted-price simple returns.",
      f"Target retained only when endpoint coverage is at least {a.min_target_coverage:.0%}.",
      "Missing constituent returns are not imputed; valid names are renormalized.",
      "This is a coverage-gated observed-subset proxy, not a complete investable total-return index.",
      "Dividend/total-return completeness is not guaranteed by the adjusted-price target.","",
      "## Target summary",summary.to_string(index=False) if len(summary) else "No valid targets.",
      "","## Feature missingness and distribution",audit[["feature","family","missing_share","mean","std"]].to_string(index=False),
      "","## Feature definitions",audit[["feature","family","provenance","rationale"]].to_string(index=False),
      "","## Limitations","- This report is a construction artifact, not predictive evidence.",
      "- No broad re-audit was run; concrete defects should be fixed when surfaced.",
      "- Historical panel volatility uses each historical date's own PIT cohort.",
      "- S_xs uses the formation-date cohort for its trailing reference distribution.",
      "- rho60 is pairwise-complete mean correlation and requires synthetic validation before modeling.",
      "- Raw Parquet outputs remain local; push this Markdown report for review."]
    path=a.report_dir/"PANEL_DIRECTION_STAGE1_2_DATASET_REPORT.md"
    path.write_text("\n".join(report)+"\n",encoding="utf-8")
    print(f"[4/4] Complete. Push report: {path}",flush=True)

if __name__=="__main__": main()
