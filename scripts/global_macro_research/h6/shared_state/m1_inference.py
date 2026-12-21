from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2

from .data import ROOT, TARGET_IDS
from .m1_walk_forward import HORIZONS, select_profile_training_observations

FAMILY_SIZE = 140
FAMILY_ALPHA = 0.05
ALL_BRANCHES = ("M1-A", "M1-B", "M2", "M3")
M1_BRANCHES = ("M1-A", "M1-B")
STATE_COUNTS = (2, 3)
POSTERIOR_PREFIX = "posterior_state_"


def newey_west_joint_test(
    outcome: np.ndarray,
    posterior: np.ndarray,
    time_positions: np.ndarray,
    *,
    lag: int,
) -> dict:
    """OLS joint Wald test of K-1 posterior coordinates with date-grid Bartlett HAC."""
    y = np.asarray(outcome, dtype=float)
    probabilities = np.asarray(posterior, dtype=float)
    positions = np.asarray(time_positions, dtype=int)
    if y.ndim != 1 or probabilities.ndim != 2 or positions.ndim != 1:
        raise ValueError("outcome/time_positions must be 1D and posterior must be 2D")
    if len(y) != len(probabilities) or len(y) != len(positions):
        raise ValueError("Outcome, posterior and time positions must have equal row counts")
    if probabilities.shape[1] not in (2, 3):
        raise ValueError("Only registered K=2/K=3 posterior matrices are supported")
    if lag < 0:
        raise ValueError("HAC lag must be non-negative")
    if len(y) == 0:
        return {"status": "NO_OOS_OBSERVATIONS", "p_value": 1.0, "n_observations": 0}
    if not np.isfinite(y).all() or not np.isfinite(probabilities).all():
        raise ValueError("Regression inputs must be finite")
    if np.any(np.diff(positions) <= 0):
        raise ValueError("Time positions must be strictly increasing")
    if np.any(probabilities < 0.0) or np.any(probabilities > 1.0):
        raise ValueError("Posterior values must be probabilities")
    if not np.allclose(probabilities.sum(axis=1), 1.0, atol=1e-8, rtol=0.0):
        raise ValueError("Posterior rows must sum to one")

    # Drop the final probability because the K coordinates sum to one.
    x = np.column_stack([np.ones(len(y)), probabilities[:, :-1]])
    n, parameter_count = x.shape
    restriction_count = probabilities.shape[1] - 1
    if n <= parameter_count:
        return {
            "status": "INSUFFICIENT_OOS_OBSERVATIONS",
            "p_value": 1.0,
            "n_observations": int(n),
            "n_parameters": int(parameter_count),
        }
    if np.linalg.matrix_rank(x) < parameter_count:
        return {
            "status": "RANK_DEFICIENT_DESIGN",
            "p_value": 1.0,
            "n_observations": int(n),
            "n_parameters": int(parameter_count),
        }

    xtx_inverse = np.linalg.inv(x.T @ x)
    beta = xtx_inverse @ (x.T @ y)
    residuals = y - x @ beta
    scores = x * residuals[:, None]

    # Date-grid HAC: preserve gaps from unavailable target dates rather than
    # compressing the time axis after dropping those rows.
    meat = scores.T @ scores
    for distance in range(1, lag + 1):
        weight = 1.0 - distance / (lag + 1.0)
        right_lookup = {int(position): index for index, position in enumerate(positions)}
        left_indices = [
            index for index, position in enumerate(positions)
            if int(position) + distance in right_lookup
        ]
        if not left_indices:
            continue
        right_indices = [
            right_lookup[int(positions[index]) + distance] for index in left_indices
        ]
        cross = scores[left_indices].T @ scores[right_indices]
        meat += weight * (cross + cross.T)

    covariance = xtx_inverse @ meat @ xtx_inverse
    tested_beta = beta[1:]
    tested_covariance = covariance[1:, 1:]
    if not np.isfinite(tested_covariance).all():
        return {
            "status": "NONFINITE_HAC_COVARIANCE",
            "p_value": 1.0,
            "n_observations": int(n),
            "n_parameters": int(parameter_count),
        }
    if np.linalg.matrix_rank(tested_covariance) < restriction_count:
        return {
            "status": "SINGULAR_HAC_COVARIANCE",
            "p_value": 1.0,
            "n_observations": int(n),
            "n_parameters": int(parameter_count),
        }

    statistic = float(tested_beta.T @ np.linalg.solve(tested_covariance, tested_beta))
    statistic = max(statistic, 0.0)
    p_value = float(chi2.sf(statistic, df=restriction_count))
    return {
        "status": "TESTED",
        "test_statistic": statistic,
        "degrees_of_freedom": int(restriction_count),
        "p_value": p_value,
        "n_observations": int(n),
        "n_parameters": int(parameter_count),
        "hac_lag": int(lag),
        "coefficients": beta[1:].tolist(),
        "hac_covariance": tested_covariance.tolist(),
    }


def holm_adjust_fixed_family(
    tests: pd.DataFrame,
    *,
    family_size: int = FAMILY_SIZE,
    alpha: float = FAMILY_ALPHA,
) -> pd.DataFrame:
    """Holm step-down adjustment over the complete registered family."""
    if "p_value" not in tests:
        raise ValueError("tests must contain p_value")
    if len(tests) != family_size:
        raise ValueError(f"Fixed family must contain exactly {family_size} tests")
    result = tests.copy().reset_index(drop=True)
    p_values = pd.to_numeric(result["p_value"], errors="coerce").to_numpy(dtype=float)
    if not np.isfinite(p_values).all() or np.any(p_values < 0.0) or np.any(p_values > 1.0):
        raise ValueError("All family p-values must be finite and in [0, 1]")
    order = np.argsort(p_values, kind="mergesort")
    adjusted_sorted = np.empty(family_size, dtype=float)
    running_max = 0.0
    for rank, original_index in enumerate(order):
        multiplier = family_size - rank
        candidate = min(1.0, multiplier * p_values[original_index])
        running_max = max(running_max, candidate)
        adjusted_sorted[rank] = running_max
    adjusted = np.empty(family_size, dtype=float)
    adjusted[order] = adjusted_sorted
    result["holm_adjusted_p"] = adjusted
    result["holm_reject_0_05"] = adjusted < alpha
    return result


def _train_baselines(train_frame: pd.DataFrame) -> dict[tuple, float]:
    required = {"fold_id", "first_oos_date", "branch", "k"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Train artifact missing columns: {sorted(required - set(train_frame.columns))}")
    baselines: dict[tuple, float] = {}
    for (fold_id, branch, k), group in train_frame.groupby(
        ["fold_id", "branch", "k"], sort=True
    ):
        for instrument_id in TARGET_IDS:
            for horizon in HORIZONS:
                selected = select_profile_training_observations(
                    group, instrument_id, horizon, str(group["first_oos_date"].iloc[0])
                )
                target_key = f"{instrument_id}__H{horizon}"
                value = (
                    float(pd.to_numeric(selected[target_key], errors="coerce").mean())
                    if len(selected) else float("nan")
                )
                if np.isfinite(value):
                    baselines[(fold_id, branch, int(k), instrument_id, horizon)] = value
    return baselines


def build_m1_confirmatory_tests(
    oos_frame: pd.DataFrame,
    train_frame: pd.DataFrame,
) -> pd.DataFrame:
    """Build 80 M1 joint tests and 60 unavailable fixed-family placeholders."""
    required = {"fold_id", "decision_date", "branch", "k"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS artifact missing columns: {sorted(required - set(oos_frame.columns))}")
    baselines = _train_baselines(train_frame)
    rows: list[dict] = []

    for branch in M1_BRANCHES:
        for k in STATE_COUNTS:
            model_rows = oos_frame[
                (oos_frame["branch"] == branch) & (oos_frame["k"] == k)
            ].copy()
            if len(model_rows) and "decision_index" not in model_rows:
                all_dates = np.sort(model_rows["decision_date"].astype(str).unique())
                date_positions = {date: index for index, date in enumerate(all_dates)}
            else:
                date_positions = {}

            for instrument_id in TARGET_IDS:
                for horizon in HORIZONS:
                    target_key = f"{instrument_id}__H{horizon}"
                    end_key = f"{target_key}__end_date"
                    posterior_columns = [
                        f"{POSTERIOR_PREFIX}{state}" for state in range(k)
                    ]
                    test_key = f"{branch}|{instrument_id}|H{horizon}|K{k}"
                    selected_rows = model_rows.copy()
                    if target_key not in selected_rows or end_key not in selected_rows:
                        selected_rows = selected_rows.iloc[0:0]
                    else:
                        selected_rows = selected_rows[
                            pd.to_numeric(selected_rows[target_key], errors="coerce").notna()
                            & selected_rows[end_key].notna()
                        ].copy()
                    selected_rows = selected_rows.sort_values("decision_date")
                    if selected_rows["decision_date"].duplicated().any():
                        raise ValueError(
                            f"Duplicate OOS decision dates for {test_key}; refusing to inflate HAC sample"
                        )

                    outcomes: list[float] = []
                    posterior_rows: list[list[float]] = []
                    positions: list[int] = []
                    missing_baseline = False
                    for row in selected_rows.itertuples(index=False):
                        row_data = row._asdict()
                        baseline_key = (
                            row_data["fold_id"], branch, k, instrument_id, horizon
                        )
                        baseline = baselines.get(baseline_key)
                        if baseline is None:
                            missing_baseline = True
                            continue
                        outcomes.append(float(row_data[target_key]) - baseline)
                        posterior_rows.append([
                            float(row_data[column]) for column in posterior_columns
                        ])
                        positions.append(
                            int(row_data["decision_index"])
                            if "decision_index" in row_data
                            else date_positions[str(row_data["decision_date"])]
                        )

                    if missing_baseline and not outcomes:
                        result = {
                            "status": "MISSING_PURGED_TRAIN_BASELINE",
                            "p_value": 1.0,
                            "n_observations": 0,
                        }
                    else:
                        result = newey_west_joint_test(
                            np.asarray(outcomes, dtype=float),
                            np.asarray(posterior_rows, dtype=float).reshape(-1, k),
                            np.asarray(positions, dtype=int),
                            lag=horizon - 1,
                        )
                    rows.append({
                        "test_id": test_key,
                        "family": "H6_CONFIRMATORY_140",
                        "model": branch,
                        "instrument_id": instrument_id,
                        "horizon": horizon,
                        "k": k,
                        "hypothesis_type": "JOINT_STATE_POSTERIOR",
                        **result,
                    })

    for model, count in (("M2", 40), ("M3", 20)):
        if model == "M2":
            for k in STATE_COUNTS:
                for instrument_id in TARGET_IDS:
                    for horizon in HORIZONS:
                        rows.append({
                            "test_id": f"M2|{instrument_id}|H{horizon}|K{k}",
                            "family": "H6_CONFIRMATORY_140",
                            "model": "M2",
                            "instrument_id": instrument_id,
                            "horizon": horizon,
                            "k": k,
                            "hypothesis_type": "UNAVAILABLE_PLACEHOLDER",
                            "status": "NOT_IMPLEMENTED_IN_M1_STAGE",
                            "p_value": 1.0,
                            "n_observations": 0,
                        })
        else:
            for instrument_id in TARGET_IDS:
                for horizon in HORIZONS:
                    rows.append({
                        "test_id": f"M3|{instrument_id}|H{horizon}",
                        "family": "H6_CONFIRMATORY_140",
                        "model": "M3",
                        "instrument_id": instrument_id,
                        "horizon": horizon,
                        "k": None,
                        "hypothesis_type": "UNAVAILABLE_PLACEHOLDER",
                        "status": "NOT_IMPLEMENTED_IN_M1_STAGE",
                        "p_value": 1.0,
                        "n_observations": 0,
                    })

    frame = pd.DataFrame(rows)
    if len(frame) != FAMILY_SIZE or frame["test_id"].duplicated().any():
        raise RuntimeError("The fixed 140-test family is incomplete or contains duplicate IDs")
    return holm_adjust_fixed_family(frame)


def run(
    output_dir: Path = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_inference.md",
) -> dict:
    oos_path = output_dir / "m1_oos_posterior_and_targets.csv"
    train_path = output_dir / "m1_profile_train_posterior_and_targets.csv"
    oos_frame = pd.read_csv(oos_path)
    train_frame = pd.read_csv(train_path)
    tests = build_m1_confirmatory_tests(oos_frame, train_frame)
    output_path = output_dir / "m1_confirmatory_140_tests.csv"
    tests.to_csv(output_path, index=False)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    m1 = tests[tests["model"].isin(M1_BRANCHES)]
    lines = [
        "# H6 M1 — confirmatory inference",
        "",
        f"- Fixed family size: {FAMILY_SIZE}",
        f"- Holm FWER alpha: {FAMILY_ALPHA}",
        f"- M1 joint tests available: {int((m1.status == 'TESTED').sum())} / 80",
        f"- M1 Holm rejections: {int(m1.holm_reject_0_05.sum())} / 80",
        "- Regression outcome is the realized OOS cumulative target minus its fold-specific unconditional train mean, computed after target-end purge and source-close deduplication.",
        "- Regressors are an intercept and the first K-1 fold-aligned OOS posterior coordinates; the omitted Kth coordinate is redundant because posterior probabilities sum to one.",
        "- Newey-West HAC uses a Bartlett kernel and lag H-1. The time grid retains original OOS decision-date positions when target observations are missing; gaps are not compressed.",
        "- All 140 registered hypotheses remain in the Holm family. M2/M3 are unavailable at this M1 stage and retain p=1; unavailable M1 tests also retain p=1.",
        "- This report does not apply the local period-stability gates or assign M1-A/M1-B SURVIVED/KILLED verdicts.",
        "",
        "## M1 results by branch",
        "",
        "| Branch | Tests | Tested | Holm p<0.05 |",
        "|---|---:|---:|---:|",
    ]
    for branch in M1_BRANCHES:
        subset = m1[m1.model == branch]
        lines.append(
            f"| {branch} | {len(subset)} | {int((subset.status == 'TESTED').sum())} | "
            f"{int(subset.holm_reject_0_05.sum())} |"
        )
    lines += ["", "## Status counts", ""]
    for status, count in tests.status.value_counts(dropna=False).items():
        lines.append(f"- {status}: {int(count)}")
    lines += ["", "The CSV is the authoritative machine-readable result; no hypothesis was removed from the fixed family.", ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return {"tests": output_path, "report": report_path, "frame": tests}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run registered M1 HAC joint tests and Holm correction over the fixed 140 family."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_inference.md",
    )
    args = parser.parse_args()
    result = run(args.output_dir, args.report)
    frame = result["frame"]
    print(f"Fixed family: {len(frame)} tests")
    print(f"M1 tested: {int((frame.model.isin(M1_BRANCHES) & (frame.status == 'TESTED')).sum())}/80")
    print(f"Results: {result['tests']}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
