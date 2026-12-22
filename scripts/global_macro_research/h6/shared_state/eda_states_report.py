from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .eda_states_profiles import ESS_MINIMUM, MIN_SUPPORTED_PERIODS
from .data import TARGET_IDS

DEFAULT_INPUT = Path("data/gm_dataset/h6_shared_state/eda_states")
DEFAULT_REPORT = Path("docs/research/global_macro_trading/reports/h6_eda_states_report.md")
CELL_KEYS = ["k", "target_instrument_id", "target_horizon"]


def _read_frame(input_dir: Path, stem: str) -> pd.DataFrame:
    parquet_path, csv_path = input_dir / f"{stem}.parquet", input_dir / f"{stem}.csv"
    if parquet_path.exists():
        try:
            return pd.read_parquet(parquet_path)
        except (ImportError, ValueError, OSError):
            if not csv_path.exists():
                raise
    if csv_path.exists():
        return pd.read_csv(csv_path)
    raise FileNotFoundError(f"Missing artifact: {parquet_path} or {csv_path}")


def _as_bool(value) -> bool:
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if pd.isna(value):
        return False
    if isinstance(value, (int, np.integer)):
        return bool(value)
    return str(value).strip().lower() in {"true", "1", "yes", "pass"}


def _fmt(value, digits: int = 4) -> str:
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, (bool, np.bool_)):
        return "PASS" if value else "FAIL"
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        return f"{float(value):.{digits}g}"
    return str(value)


def _coefficient_text(value) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    parsed = value
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value.replace("|", "\\|")
    if isinstance(parsed, (list, tuple, np.ndarray)):
        return "[" + ", ".join(_fmt(x, 3) for x in parsed) + "]"
    return _fmt(parsed)


def build_eda_states_report(input_dir: Path = DEFAULT_INPUT) -> str:
    input_dir = Path(input_dir)
    inference = _read_frame(input_dir, "target_cell_inference")
    stability = _read_frame(input_dir, "target_cell_stability")
    support = _read_frame(input_dir, "source_state_support")
    with (input_dir / "run_metadata.json").open("r", encoding="utf-8") as handle:
        metadata = json.load(handle)

    required = {
        "inference": (inference, {"test_id", "instrument_id", "horizon", "k", "status", "p_value"}),
        "stability": (stability, set(CELL_KEYS + [
            "aggregate_support_pass", "positive_direction_periods", "negative_direction_periods",
            "same_direction_count", "direction_consistency_pass", "max_positive_contribution_share",
            "positive_contribution_concentration_pass", "2024_model_mse", "2024_baseline_mse",
            "2024_relative_mse_degradation", "2024_degradation_pass", "target_cell_stability_pass",
        ])),
        "support": (support, set(CELL_KEYS + [
            "source_instrument_id", "source_state", "period", "kish_ess", "period_support_pass",
        ])),
    }
    for name, (frame, columns) in required.items():
        missing = columns - set(frame.columns)
        if missing:
            raise ValueError(f"{name} artifact missing columns: {sorted(missing)}")

    for column in ("p_value", "n_observations", "test_statistic", "hac_lag", "degrees_of_freedom"):
        if column in inference:
            inference[column] = pd.to_numeric(inference[column], errors="coerce")
    for column in ("aggregate_support_pass", "direction_consistency_pass",
                   "positive_contribution_concentration_pass", "2024_degradation_pass",
                   "target_cell_stability_pass"):
        stability[column] = stability[column].map(_as_bool)
    support["period_support_pass"] = support["period_support_pass"].map(_as_bool)
    support["kish_ess"] = pd.to_numeric(support["kish_ess"], errors="coerce")

    tested = inference["status"].eq("TESTED")
    raw_sig = tested & inference["p_value"].lt(0.05)
    state_periods = support.groupby(
        CELL_KEYS + ["source_instrument_id", "source_state"], dropna=False
    ).agg(
        periods_pass=("period_support_pass", "sum"),
        min_ess=("kish_ess", "min"),
        max_ess=("kish_ess", "max"),
    ).reset_index()
    state_periods["source_state_support_pass"] = state_periods["periods_pass"] >= MIN_SUPPORTED_PERIODS
    period_ess = support.pivot_table(
        index=CELL_KEYS + ["source_instrument_id", "source_state"],
        columns="period", values="kish_ess", aggfunc="first"
    ).reset_index()
    state_periods = state_periods.merge(
        period_ess, on=CELL_KEYS + ["source_instrument_id", "source_state"],
        how="left", validate="one_to_one"
    )
    support_summary = state_periods.groupby(CELL_KEYS).agg(
        source_states_total=("source_state", "size"),
        source_states_supported=("source_state_support_pass", "sum"),
        failed_source_states=("source_state_support_pass", lambda x: int((~x).sum())),
        minimum_source_state_periods_pass=("periods_pass", "min"),
        minimum_source_state_ess=("min_ess", "min"),
    ).reset_index()
    stability = stability.merge(support_summary, on=CELL_KEYS, how="left", validate="one_to_one")
    stability = stability.sort_values(CELL_KEYS).reset_index(drop=True)
    inference = inference.sort_values(["k", "instrument_id", "horizon"]).reset_index(drop=True)

    lines = [
        "# H6 EDA-States — complete walk-forward report", "",
        "## Run and coverage", "",
        f"- Run UTC: {metadata.get('created_utc', 'not recorded')}",
        f"- Code commit: {metadata.get('code_commit') or 'not recorded'}",
        f"- Canonical decision rows: {metadata.get('decision_rows', 'not recorded')}",
        f"- Monthly expanding folds: {metadata.get('fold_count', 'not recorded')}",
        f"- EDA tests emitted: {len(inference)} / 40",
        f"- Joint tests with status TESTED: {int(tested.sum())} / 40",
        f"- Source-state-period diagnostics: {len(support)}",
        f"- Target-cell stability rows: {len(stability)}",
        f"- Raw p-values below 0.05 (unadjusted): {int(raw_sig.sum())}",
        "- Holm-adjusted significance: NOT AVAILABLE; the prospective 140-test family is incomplete.",
        "- No significance claim is made from unadjusted p-values.",
        "- Inference is conditional association, not causality or a trading signal.",
        "- Memberships are deterministic fuzzy ECDF weights, not posterior probabilities.", "",
        "## Gate definitions", "",
        f"- Source support: every source-instrument/state must have Kish ESS >= {ESS_MINIMUM:g} in at least {MIN_SUPPORTED_PERIODS} of 4 registered periods.",
        "- Direction consistency: the dominant sign must occur in at least 2 periods.",
        "- Positive-contribution concentration: maximum period share <= 0.60.",
        "- 2024+ relative MSE degradation: model MSE / unconditional-baseline MSE - 1 <= 0.05.",
        "- A target cell passes only when all four gates pass.", "",
        "## Gate summary by K", "",
        "| K | Cells | Support pass | Direction pass | Concentration pass | 2024+ MSE pass | All gates pass |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k in (2, 3):
        part = stability[stability.k == k]
        lines.append(
            f"| {k} | {len(part)} | {int(part.aggregate_support_pass.sum())} | "
            f"{int(part.direction_consistency_pass.sum())} | "
            f"{int(part.positive_contribution_concentration_pass.sum())} | "
            f"{int(part['2024_degradation_pass'].sum())} | {int(part.target_cell_stability_pass.sum())} |"
        )

    lines += [
        "", "## Statistical inference: all 40 registered EDA tests", "",
        "P-values are raw and unadjusted. Coefficients follow the fixed design-column order:",
        "- K2: high membership for each source instrument in TARGET_IDS order: " + ", ".join(f"{iid}:high" for iid in TARGET_IDS),
        "- K3: mid then high membership for each source instrument in TARGET_IDS order: " + ", ".join(f"{iid}:mid,high" for iid in TARGET_IDS), "",
        "| Test | Status | N OOS | HAC lag | Wald chi-square | df | Raw p | Coefficients |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in inference.to_dict("records"):
        coeffs = _coefficient_text(row.get("coefficients"))
        lines.append(
            f"| {row['test_id']} | {row['status']} | {_fmt(row.get('n_observations'), 0)} | "
            f"{_fmt(row.get('hac_lag'), 0)} | {_fmt(row.get('test_statistic'))} | "
            f"{_fmt(row.get('degrees_of_freedom'), 0)} | {_fmt(row.get('p_value'))} | {coeffs} |"
        )

    lines += [
        "", "## Target-cell gate metrics: all 40 cells", "",
        "| K | Target | H | Source states passed / total | Failed states | Min periods passed | Min ESS | Support | Direction (+ / -) | Direction gate | Max positive share | Concentration gate | 2024 model MSE | Baseline MSE | Relative degradation | 2024 gate | ALL |",
        "|---:|---|---:|---:|---:|---:|---:|---|---:|---|---:|---|---:|---:|---:|---|---|",
    ]
    for row in stability.to_dict("records"):
        lines.append(
            f"| {row['k']} | {row['target_instrument_id']} | {row['target_horizon']} | "
            f"{_fmt(row.get('source_states_supported'), 0)}/{_fmt(row.get('source_states_total'), 0)} | "
            f"{_fmt(row.get('failed_source_states'), 0)} | {_fmt(row.get('minimum_source_state_periods_pass'), 0)} | "
            f"{_fmt(row.get('minimum_source_state_ess'))} | {_fmt(row.get('aggregate_support_pass'))} | "
            f"{_fmt(row.get('positive_direction_periods'), 0)} / {_fmt(row.get('negative_direction_periods'), 0)} | "
            f"{_fmt(row.get('direction_consistency_pass'))} | {_fmt(row.get('max_positive_contribution_share'))} | "
            f"{_fmt(row.get('positive_contribution_concentration_pass'))} | "
            f"{_fmt(row.get('2024_model_mse'))} | {_fmt(row.get('2024_baseline_mse'))} | "
            f"{_fmt(row.get('2024_relative_mse_degradation'))} | {_fmt(row.get('2024_degradation_pass'))} | "
            f"{_fmt(row.get('target_cell_stability_pass'))} |"
        )

    failed = state_periods[~state_periods.source_state_support_pass].sort_values(
        CELL_KEYS + ["source_instrument_id", "source_state"]
    )
    lines += [
        "", "## Source-state support failures", "",
        f"- Failed source-state groups: {len(failed)}; each group is one source instrument/state within one target × horizon × K cell.",
        f"- A group fails when it reaches ESS >= {ESS_MINIMUM:g} in fewer than {MIN_SUPPORTED_PERIODS} of 4 periods.", "",
        "| K | Target | H | Source instrument | State | Periods passed | Pre-2020 ESS | 2020–21 ESS | 2022–23 ESS | 2024+ ESS | Min ESS | Max ESS |",
        "|---:|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in failed.to_dict("records"):
        lines.append(
            f"| {row['k']} | {row['target_instrument_id']} | {row['target_horizon']} | "
            f"{row['source_instrument_id']} | {row['source_state']} | {int(row['periods_pass'])} | "
            f"{_fmt(row.get('pre_2020'))} | {_fmt(row.get('2020_2021'))} | "
            f"{_fmt(row.get('2022_2023'))} | {_fmt(row.get('2024_onward'))} | "
            f"{_fmt(row['min_ess'])} | {_fmt(row['max_ess'])} |"
        )
    if failed.empty:
        lines.append("| — | — | — | — | — | — | — | — | — | — | — | — |")

    lines += [
        "", "## Interpretation constraints", "",
        "- TESTED means the joint HAC calculation completed; it does not mean the null was rejected.",
        "- Unadjusted p < 0.05 is descriptive only and is not confirmatory evidence.",
        "- A stability pass is a conjunction of support, direction, concentration and 2024+ MSE gates; it is not statistical significance.",
        "- K2/K3 are fixed fuzzy partitions from train-only ECDF ranks, not discovered natural clusters.",
        "- H5/H20 future targets are excluded from descriptor and membership construction.",
        "- This report does not authorize HMM execution or Selector integration.", "",
        "## Machine-readable source artifacts", "",
        "- target_cell_inference.csv",
        "- target_cell_stability.csv",
        "- source_state_support.parquet (or .csv fallback)",
        "- run_metadata.json",
        "- fold_memberships.parquet and fold_train_profiles.parquet",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the complete EDA-States Markdown report from run artifacts.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    report = build_eda_states_report(args.input_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
