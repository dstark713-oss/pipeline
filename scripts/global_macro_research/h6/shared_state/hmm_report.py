from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def _read(directory: Path, stem: str) -> pd.DataFrame:
    parquet_path = directory / f"{stem}.parquet"
    csv_path = directory / f"{stem}.csv"
    if parquet_path.exists():
        try:
            return pd.read_parquet(parquet_path)
        except (ImportError, ValueError, OSError):
            if not csv_path.exists():
                raise
    if csv_path.exists():
        # Older runs could contain Parquet bytes under a .csv suffix because
        # the writer ignored the requested suffix. Detect the Parquet magic
        # marker so report-only recovery can reuse completed multi-hour runs.
        with csv_path.open("rb") as handle:
            signature = handle.read(4)
        if signature == b"PAR1":
            return pd.read_parquet(csv_path)
        return pd.read_csv(csv_path)
    raise FileNotFoundError(f"Missing HMM artifact: {parquet_path} or {csv_path}")


def _as_bool(value) -> bool:
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if pd.isna(value):
        return False
    if isinstance(value, (int, np.integer)):
        return bool(value)
    return str(value).strip().lower() in {"true", "1", "yes", "pass"}


def _fmt(value):
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, (float, np.floating)):
        return f"{float(value):.5g}"
    return str(value)


def build_hmm_report(input_dir) -> str:
    directory = Path(input_dir)
    inference = _read(directory, "target_cell_inference")
    stability = _read(directory, "target_cell_stability")
    support = _read(directory, "source_state_support")
    fits = _read(directory, "fold_hmm_fits")
    alignment = _read(directory, "state_alignment")
    with (directory / "run_metadata.json").open(encoding="utf-8") as handle:
        metadata = json.load(handle)

    if len(inference) != 80 or inference["test_id"].duplicated().any():
        raise ValueError("HMM report requires exactly 80 unique branch hypotheses")
    if len(stability) != 80 or stability.duplicated(
        ["branch", "k", "target_instrument_id", "target_horizon"]
    ).any():
        raise ValueError("HMM report requires exactly 80 unique target-cell stability rows")

    for column in (
        "state_support_pass",
        "direction_consistency_pass",
        "positive_contribution_concentration_pass",
        "2024_degradation_pass",
        "target_cell_stability_pass",
    ):
        stability[column] = stability[column].map(_as_bool)
    support["period_support_pass"] = support["period_support_pass"].map(_as_bool)

    lines = [
        "# H6 HMM-A / HMM-B — complete walk-forward report",
        "",
        "## Run provenance and coverage",
        "",
        f"- Run UTC: {metadata.get('created_utc')}",
        f"- Code commit: {metadata.get('code_commit')}",
        f"- Canonical decision rows: {metadata.get('decision_rows')}",
        f"- Monthly expanding folds: {metadata.get('fold_count')}",
        f"- HMM hypotheses emitted: {len(inference)} / 80",
        f"- Joint tests completed: {int((inference['status'] == 'TESTED').sum())} / 80",
        f"- Fold/K fit records: {len(fits)}",
        f"- Converged fits: {int(fits['converged'].map(_as_bool).sum()) if 'converged' in fits else 0}",
        f"- State-alignment records: {len(alignment)}",
        f"- State-period support records: {len(support)}",
        "- Final Holm(140): BLOCKED until all 40 EDA raw p-values, 40 HMM-A, 40 HMM-B and 20 M3 tests are available.",
        "- HMM p-values below are raw and unadjusted; no family-wise significance claim is made.",
        "",
        "## Frozen model configuration",
        "",
        "- Gaussian emissions with diagonal covariance; K=2 and K=3.",
        f"- Deterministic initialization seeds: {metadata.get('seeds')}",
        f"- Maximum EM iterations: {metadata.get('max_iter')}; convergence tolerance: {metadata.get('tolerance')}.",
        f"- Diagonal covariance floor: {metadata.get('covariance_floor')}.",
        "- Five starts are attempted; among converged starts, selection uses training log-likelihood only.",
        "- No OOS likelihood, profile quality, stability or p-value is used to select a start.",
        "- OOS output is filtered posterior only; no smoothing.",
        "- Missing canonical positions split sequences; posterior recursion resets at every gap.",
        "- EDA-States membership controls remain in every incremental regression; only HMM posterior coordinates are jointly tested.",
        "",
        "## Statistical inference: all 80 registered HMM tests",
        "",
        "| Branch | Target | Horizon | K | Status | N OOS | HAC lag | Wald chi-square | df | Raw p | Tested coordinates |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in inference.sort_values(["model", "k", "instrument_id", "horizon"]).to_dict("records"):
        coordinates = row.get("tested_coordinates", "—")
        if not isinstance(coordinates, str):
            coordinates = str(coordinates)
        coordinates = coordinates.replace("|", "\\|")
        lines.append(
            f"| {row['model']} | {row['instrument_id']} | {row['horizon']} | {row['k']} | "
            f"{row['status']} | {_fmt(row.get('n_observations'))} | {_fmt(row.get('hac_lag'))} | "
            f"{_fmt(row.get('test_statistic'))} | {_fmt(row.get('degrees_of_freedom'))} | "
            f"{_fmt(row.get('p_value'))} | {coordinates} |"
        )

    lines += [
        "",
        "## Stability gates: all 80 target cells",
        "",
        "| Branch | K | Target | H | State support | Direction (+/-) | Direction gate | Max positive share | Concentration gate | 2024 model MSE | Baseline MSE | Relative degradation | 2024 gate | ALL |",
        "|---|---:|---|---:|---|---:|---|---:|---|---:|---:|---:|---|---|",
    ]
    for row in stability.sort_values(
        ["branch", "k", "target_instrument_id", "target_horizon"]
    ).to_dict("records"):
        lines.append(
            f"| {row['branch']} | {row['k']} | {row['target_instrument_id']} | {row['target_horizon']} | "
            f"{row['supported_states']}/{row['state_count']} ({'PASS' if row['state_support_pass'] else 'FAIL'}) | "
            f"{row['positive_direction_periods']}/{row['negative_direction_periods']} | "
            f"{'PASS' if row['direction_consistency_pass'] else 'FAIL'} | "
            f"{_fmt(row['max_positive_contribution_share'])} | "
            f"{'PASS' if row['positive_contribution_concentration_pass'] else 'FAIL'} | "
            f"{_fmt(row['2024_model_mse'])} | {_fmt(row['2024_baseline_mse'])} | "
            f"{_fmt(row['2024_relative_mse_degradation'])} | "
            f"{'PASS' if row['2024_degradation_pass'] else 'FAIL'} | "
            f"{'PASS' if row['target_cell_stability_pass'] else 'FAIL'} |"
        )

    lines += [
        "",
        "## Branch summary by K",
        "",
        "| Branch | K | Cells | State support | Direction | Concentration | 2024+ MSE | All stability gates |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for branch in ("HMM-A", "HMM-B"):
        for k in (2, 3):
            part = stability[(stability["branch"] == branch) & (stability["k"] == k)]
            lines.append(
                f"| {branch} | {k} | {len(part)} | {int(part.state_support_pass.sum())} | "
                f"{int(part.direction_consistency_pass.sum())} | "
                f"{int(part.positive_contribution_concentration_pass.sum())} | "
                f"{int(part['2024_degradation_pass'].sum())} | "
                f"{int(part.target_cell_stability_pass.sum())} |"
            )

    failed_support = support[~support["period_support_pass"]]
    invalid_fits = fits[fits["status"] != "FITTED"] if "status" in fits else fits
    lines += [
        "",
        "## Support and invalid-fit diagnostics",
        "",
        f"- State-period support rows: {len(support)}.",
        f"- Failed state-period ESS>=60 rows: {len(failed_support)}.",
        "- Each HMM state must reach Kish ESS>=60 in at least 3 of 4 registered periods for a target cell to pass support.",
        f"- Invalid fold/K fits: {len(invalid_fits)}.",
        "- Train-state posterior mass and Kish ESS are stored in fold_hmm_fits.",
        f"- Train-state support failures (mass < {metadata.get('minimum_train_state_mass')} or ESS < {metadata.get('minimum_train_state_ess')}): {int((~fits.get('train_state_support_pass', pd.Series(dtype=bool)).map(_as_bool)).sum())}.",
        "- Train-state support is reported as a fold/K diagnostic; no state is deleted and no model is refit to a reduced K.",
        "- Full Hungarian cost matrices and current-to-canonical assignments are stored in state_alignment.",
        "",
        "## Interpretation constraints",
        "",
        "- TESTED means the joint incremental HAC calculation completed; it does not mean the null was rejected.",
        "- HMM null: all K-1 filtered-posterior coefficients jointly zero, conditional on all EDA-States membership controls.",
        "- This is conditional association, not causality, trading utility, or evidence of incremental value for a Selector.",
        "- EDA-States K2/K3 branch-level KILLED verdicts do not authorize dropping EDA membership controls.",
        "- HMM branch-level survival is not declared here: statistical gate status remains pending the registered Holm(140) family. Stability-only counts are descriptive, not a survival verdict.",
        "- Invalid fits and missing inputs remain explicit gaps; no interpolation or state deletion.",
        "- The 80 HMM tests are not a complete multiplicity family; use raw EDA and HMM p-values in the eventual Holm(140).",
        "",
        "## Machine-readable artifacts",
        "",
        "- oos_filtered_posteriors.parquet (or .csv)",
        "- fold_hmm_fits.parquet (or .csv)",
        "- fold_transforms.parquet (or .csv)",
        "- state_alignment.parquet (or .csv)",
        "- target_cell_inference.csv",
        "- source_state_support.csv",
        "- target_cell_stability.csv",
        "- run_metadata.json",
    ]
    return "\n".join(lines) + "\n"
