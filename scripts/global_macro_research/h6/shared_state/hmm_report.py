from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .data import TARGET_IDS


def _read(directory, stem):
    parquet=directory/f"{stem}.parquet"; csv=directory/f"{stem}.csv"
    if parquet.exists():
        try: return pd.read_parquet(parquet)
        except (ImportError,ValueError,OSError):
            if not csv.exists(): raise
    if csv.exists(): return pd.read_csv(csv)
    raise FileNotFoundError(f"Missing HMM artifact: {parquet} or {csv}")


def _fmt(value):
    if value is None or pd.isna(value): return "—"
    if isinstance(value,(float,np.floating)): return f"{float(value):.5g}"
    return str(value)


def build_hmm_report(input_dir):
    directory=Path(input_dir)
    inference=_read(directory,"target_cell_inference")
    stability=_read(directory,"target_cell_stability")
    support=_read(directory,"source_state_support")
    fits=_read(directory,"fold_hmm_fits")
    with (directory/"run_metadata.json").open(encoding="utf-8") as handle: meta=json.load(handle)
    if len(inference)!=80 or inference.test_id.duplicated().any():
        raise ValueError("HMM report requires exactly 80 unique branch hypotheses")
    lines=[
        "# H6 HMM-A / HMM-B — complete walk-forward report","",
        "## Run provenance and coverage","",
        f"- Run UTC: {meta.get('created_utc')}",
        f"- Code commit: {meta.get('code_commit')}",
        f"- Canonical decision rows: {meta.get('decision_rows')}",
        f"- Monthly expanding folds: {meta.get('fold_count')}",
        f"- HMM hypotheses emitted: {len(inference)} / 80",
        f"- Tests completed: {int((inference.status=='TESTED').sum())} / 80",
        f"- Fold/K fits recorded: {len(fits)}",
        f"- Converged fits: {int(fits.get('converged',pd.Series(dtype=bool)).fillna(False).astype(bool).sum()) if len(fits) else 0}",
        "- Final Holm(140): BLOCKED until all 40 EDA raw p-values, 40 HMM-A, 40 HMM-B and 20 M3 tests are available.",
        "- HMM p-values in this report are raw and unadjusted; no confirmatory family-wise significance claim is made.","",
        "## Frozen model configuration","",
        f"- Gaussian emissions, diagonal covariance; K=2 and K=3.",
        f"- Deterministic initializations: {meta.get('seeds')}",
        f"- Maximum EM iterations: {meta.get('max_iter')}; convergence tolerance: {meta.get('tolerance')}.",
        f"- Diagonal covariance floor: {meta.get('covariance_floor')}.",
        "- Selection among converged starts uses training log-likelihood only. No OOS or profile-based model selection.",
        "- OOS output is filtered posterior only; no smoothing.",
        "- Missing canonical positions split sequences; posterior recursion resets at every gap.",
        "- EDA-States membership controls remain in every incremental regression; only HMM posterior coordinates are jointly tested.","",
        "## Statistical inference: all 80 registered HMM tests","",
        "| Branch | Target | Horizon | K | Status | N OOS | HAC lag | Wald chi-square | df | Raw p | Tested coordinates |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in inference.sort_values(["model","k","instrument_id","horizon"]).to_dict("records"):
        tested=row.get("tested_coordinates","—")
        if isinstance(tested,str): tested=tested.replace("|","\\|")
        else: tested=str(tested)
        lines.append(f"| {row['model']} | {row['instrument_id']} | {row['horizon']} | {row['k']} | {row['status']} | {_fmt(row.get('n_observations'))} | {_fmt(row.get('hac_lag'))} | {_fmt(row.get('test_statistic'))} | {_fmt(row.get('degrees_of_freedom'))} | {_fmt(row.get('p_value'))} | {tested} |")
    lines += ["","## Stability gates: all 80 target cells","","",
              "| Branch | K | Target | H | State support | Direction (+/-) | Direction gate | Max positive share | Concentration gate | 2024 model MSE | Baseline MSE | Relative degradation | 2024 gate | ALL |",
              "|---|---:|---|---:|---|---:|---|---:|---|---:|---:|---:|---|---|"]
    for row in stability.sort_values(["branch","k","target_instrument_id","target_horizon"]).to_dict("records"):
        lines.append(f"| {row['branch']} | {row['k']} | {row['target_instrument_id']} | {row['target_horizon']} | {row['supported_states']}/{row['state_count']} ({'PASS' if row['state_support_pass'] else 'FAIL'}) | {row['positive_direction_periods']}/{row['negative_direction_periods']} | {'PASS' if row['direction_consistency_pass'] else 'FAIL'} | {_fmt(row['max_positive_contribution_share'])} | {'PASS' if row['positive_contribution_concentration_pass'] else 'FAIL'} | {_fmt(row['2024_model_mse'])} | {_fmt(row['2024_baseline_mse'])} | {_fmt(row['2024_relative_mse_degradation'])} | {'PASS' if row['2024_degradation_pass'] else 'FAIL'} | {'PASS' if row['target_cell_stability_pass'] else 'FAIL'} |")
    lines += ["","## Branch summary","","",
              "| Branch | K | Cells | State support | Direction | Concentration | 2024+ MSE | All gates |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for branch in ("HMM-A","HMM-B"):
        for k in (2,3):
            part=stability[(stability.branch==branch)&(stability.k==k)]
            lines.append(f"| {branch} | {k} | {len(part)} | {int(part.state_support_pass.sum())} | {int(part.direction_consistency_pass.sum())} | {int(part.positive_contribution_concentration_pass.sum())} | {int(part['2024_degradation_pass'].sum())} | {int(part.target_cell_stability_pass.sum())} |")
    lines += ["","## State-period support diagnostics","","",
              f"- Source-state-period rows: {len(support)}.",
              f"- Failed state-period ESS>=60 rows: {int((~support.period_support_pass.astype(bool)).sum())}.",
              "- A state is supported only if ESS>=60 in at least 3 of 4 registered periods.",
              "- Train-state posterior mass and Kish ESS are retained in fold_hmm_fits for fit diagnostics.","",
              "## Interpretation constraints","","",
              "- A TESTED row means the joint incremental HAC calculation completed; it does not imply rejection.",
              "- HMM null: all K-1 filtered-posterior coefficients jointly zero, conditional on all EDA-States membership controls.",
              "- This is conditional association, not causality, trading utility, or evidence of incremental value for a Selector.",
              "- EDA-States K2/K3 branch-level KILLED verdicts do not authorize dropping EDA membership controls.",\n              "- HMM branch-level survival is not declared here: statistical gate status remains pending the registered Holm(140) family. Stability-only counts are descriptive, not a survival verdict.",
              "- Invalid fits and missing inputs remain explicit gaps; no interpolation or state deletion.",
              "- The 80 HMM tests are not a complete multiplicity family; use raw EDA and HMM p-values in the eventual Holm(140).","",
              "## Machine-readable artifacts","","",
              "- oos_filtered_posteriors.parquet (or .csv)",
              "- fold_hmm_fits.parquet (or .csv)",
              "- fold_transforms.parquet (or .csv)",\n              "- state_alignment.parquet (or .csv)",
              "- target_cell_inference.csv",
              "- source_state_support.csv",
              "- target_cell_stability.csv",
              "- run_metadata.json"]
    return "\n".join(lines)+"\n"
