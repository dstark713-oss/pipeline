from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

from scripts.experiments.rs_rv_sizing.signals import build_rebalance_signals, fixed_rebalance_dates
from scripts.experiments.rs_rv_direction.config import DEFAULT_DB,DEFAULT_MEMBERSHIP,DEFAULT_OUTPUT,DEFAULT_REPORT,REBALANCE_INTERVAL,BOOTSTRAP_REPS,SEED
from .data import load_inputs
from .features import build_features
from .targets import build_targets
from .models import walk_forward_predictions
from .portfolio import simulate,metrics
from .inference import block_bootstrap_mean,holm_adjust,paired_daily_bootstrap


def parse_args():
    p=argparse.ArgumentParser(description="Layer 3 PIT volatility direction experiment")
    p.add_argument("--db",type=Path,default=DEFAULT_DB); p.add_argument("--membership",type=Path,default=DEFAULT_MEMBERSHIP)
    p.add_argument("--output-dir",type=Path,default=DEFAULT_OUTPUT); p.add_argument("--report-dir",type=Path,default=DEFAULT_REPORT)
    p.add_argument("--bootstrap-reps",type=int,default=BOOTSTRAP_REPS); p.add_argument("--random-controls",type=int,default=250)
    p.add_argument("--seed",type=int,default=SEED); return p.parse_args()


def main():
    a=parse_args(); a.output_dir.mkdir(parents=True,exist_ok=True); a.report_dir.mkdir(parents=True,exist_ok=True)
    print("[1/7] Read-only data loading",flush=True)
    membership,prices,returns,marked_returns,stale,terminal,calendar=load_inputs(a.db,a.membership)
    print(f"Calendar={len(calendar)} sessions; PIT names={membership.secid.nunique()}",flush=True)
    print("[2/7] Build PIT features and forward labels",flush=True)
    panel=build_features(returns,membership)
    targets=build_targets(returns)
    panel["date"]=pd.to_datetime(panel.date); targets["date"]=pd.to_datetime(targets.date)
    print("[3/7] Frozen RS 240 TOP10 signal schedule",flush=True)
    signals=build_rebalance_signals(membership,returns,calendar)
    raw_schedule=fixed_rebalance_dates(signals,calendar,REBALANCE_INTERVAL)
    signal_dates=set(pd.to_datetime(signals.date).unique())
    schedule=[pd.Timestamp(d) for d in raw_schedule if pd.Timestamp(d) in signal_dates]
    if not schedule: raise RuntimeError("No valid scheduled RS rebalance dates.")
    print(f"scheduled={len(raw_schedule)} with signal={len(schedule)}",flush=True)
    print("[4/7] Expanding walk-forward model fits",flush=True)
    forecasts,score_rows=walk_forward_predictions(panel,targets,calendar,schedule,signals)
    if forecasts.empty: raise RuntimeError("Walk-forward produced no eligible forecasts; minimum history/purge may dominate sample.")
    forecasts.to_csv(a.output_dir/"oos_predictions.csv",index=False)
    score_rows.to_csv(a.output_dir/"oos_scores_by_date.csv",index=False)
    print("[5/7] Simulate pure RS and model-controlled allocations",flush=True)
    # Restrict the marking frame to the same calendar slice as the frozen rebalance anchor.
    sim_returns=marked_returns.loc[marked_returns.index>=schedule[0]]
    benchmark=simulate(sim_returns,signals,schedule,None,"rs",a.seed)
    results=[{"variant":"pure_equal_weight_RS",**metrics(benchmark)}]
    paths={"pure_equal_weight_RS":benchmark}
    for model in ("logistic","gb"):
        pred=forecasts.loc[forecasts.model.eq(model)]
        path=simulate(sim_returns,signals,schedule,pred,"dynamic",a.seed,model=model)
        results.append({"variant":f"dynamic_{model}",**metrics(path)})
        paths[f"dynamic_{model}"]=path
        daily=path.merge(benchmark[["date","return"]],on="date",suffixes=("_model","_rs"))
        for block in (60,120,240):
            inf=paired_daily_bootstrap(daily["return_model"],daily["return_rs"],block,a.bootstrap_reps,a.seed+block)
            pd.DataFrame([inf]).to_csv(a.report_dir/f"portfolio_inference_{model}_block{block}.csv",index=False)
    print(f"[6/7] Matched random-direction controls: {a.random_controls}",flush=True)
    rng=np.random.default_rng(a.seed); control_metrics=[]
    for i in range(a.random_controls):
        p=simulate(sim_returns,signals,schedule,forecasts,"random",int(rng.integers(0,2**31-1)))
        control_metrics.append({"control":i,**metrics(p)})
    controls=pd.DataFrame(control_metrics); controls.to_csv(a.report_dir/"matched_random_direction_controls.csv",index=False)
    pd.DataFrame(results).to_csv(a.report_dir/"portfolio_metrics_vs_pure_RS.csv",index=False)
    for name,path in paths.items(): path.to_csv(a.output_dir/f"{name}.csv",index=False)

    print("[7/7] Statistical summaries and report",flush=True)
    score_summary=score_rows.groupby("model").agg(n_dates=("date","nunique"),n_rows=("n","sum"),
      mean_brier=("brier","mean"),mean_baseline_brier=("baseline_brier","mean")).reset_index()
    pvals=[]
    for model in ("logistic","gb"):
        sub=score_rows.loc[score_rows.model.eq(model)].sort_values("date")
        skill=(sub.baseline_brier-sub.brier).to_numpy()
        inf=block_bootstrap_mean(skill,5,a.bootstrap_reps,a.seed)
        inf.update({"model":model,"mean_brier_skill":float(np.mean(skill)),"n_oos_dates":len(skill)})
        pvals.append(inf)
    adj=holm_adjust([x["p_one_sided"] for x in pvals])
    for i,x in enumerate(pvals): x["holm_adjusted_p"]=float(adj[i])
    pd.DataFrame(pvals).to_csv(a.report_dir/"brier_skill_inference.csv",index=False)
    score_summary.to_csv(a.report_dir/"forecast_score_summary.csv",index=False)
    meta={"experiment":"Layer3 RV60 direction prediction","benchmark":"frozen RS240 TOP10 equal-weight 10% each",
      "schedule_dates":len(schedule),"forecast_rows":len(forecasts),"feature_rows":len(panel),"target_rows":len(targets),
      "random_direction_controls":a.random_controls,"bootstrap_reps":a.bootstrap_reps,"seed":a.seed,
      "note":"No full-data run is claimed by code publication. Cash earns zero; costs and dividend reinvestment excluded."}
    (a.output_dir/"run_metadata.json").write_text(json.dumps(meta,indent=2,default=str),encoding="utf-8")
    report=["# Layer 3 — Volatility direction forecast","",
      "## Frozen benchmark","Equal-weight RS TOP10, 10% per selected name. Layer 2 cash-heavy sizing is not a primary benchmark.","",
      "## Portfolio metrics",pd.DataFrame(results).to_string(index=False),"",
      "## OOS forecast scores",score_summary.to_string(index=False),"",
      "## Brier skill inference",pd.DataFrame(pvals).to_string(index=False),"",
      "## Random direction controls",controls.describe(include="all").to_string(),"",
      "## Limits","Gross historical comparison; zero-yield cash; no transaction costs, slippage, capacity or dividend reinvestment.",
      "A publication of this implementation is not evidence the local full-history run or tests have completed."]
    (a.report_dir/"LAYER3_DIRECTION_REPORT.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print(f"Done. Report: {a.report_dir/'LAYER3_DIRECTION_REPORT.md'}",flush=True)


if __name__=="__main__": main()
