from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROOT, TARGET_IDS
from .m1_diagnostics import kish_effective_sample_size
from .m1_walk_forward import HORIZONS, select_profile_training_observations

PERIOD_ESS_MINIMUM = 60.0
MIN_SUPPORTED_PERIODS = 3
MIN_SAME_DIRECTION_PERIODS = 2
MAX_POSITIVE_CONTRIBUTION_SHARE = 0.60
MAX_2024_RELATIVE_MSE_DEGRADATION = 0.05
POSTERIOR_PREFIX = "posterior_state_"
PERIOD_ORDER = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")


def positive_contribution(ess: float, delta: float) -> float:
    """Registered period contribution: ESS * positive part of conditional excess."""
    if not np.isfinite(ess) or not np.isfinite(delta) or ess < 0.0:
        raise ValueError("ESS and delta must be finite, and ESS must be non-negative")
    return float(ess * max(delta, 0.0))


def relative_mse_degradation(state_mse: float, baseline_mse: float) -> float:
    """Relative OOS MSE increase of the state-profile forecast over baseline."""
    if not np.isfinite(state_mse) or not np.isfinite(baseline_mse):
        return float("nan")
    if baseline_mse <= 0.0:
        return float("nan")
    return float(state_mse / baseline_mse - 1.0)


def summarize_period_stability(period_frame: pd.DataFrame) -> dict:
    """Apply support, direction and positive-contribution concentration gates."""
    required = {"period", "kish_ess", "conditional_excess_mean"}
    if not required.issubset(period_frame.columns):
        raise ValueError(f"Period frame missing columns: {sorted(required - set(period_frame.columns))}")
    if period_frame["period"].duplicated().any():
        raise ValueError("Period frame must contain at most one row per period")

    frame = period_frame.copy()
    frame["period_support_pass"] = (
        pd.to_numeric(frame["kish_ess"], errors="coerce") >= PERIOD_ESS_MINIMUM
    )
    frame["positive_contribution"] = [
        positive_contribution(float(ess), float(delta))
        if np.isfinite(ess) and np.isfinite(delta) else 0.0
        for ess, delta in zip(frame["kish_ess"], frame["conditional_excess_mean"])
    ]
    total_positive = float(frame["positive_contribution"].sum())
    max_contribution = float(frame["positive_contribution"].max()) if len(frame) else 0.0
    max_share = max_contribution / total_positive if total_positive > 0.0 else 0.0

    supported = frame[frame["period_support_pass"]]
    positive_directions = int(
        (pd.to_numeric(supported["conditional_excess_mean"], errors="coerce") > 0.0).sum()
    )
    negative_directions = int(
        (pd.to_numeric(supported["conditional_excess_mean"], errors="coerce") < 0.0).sum()
    )
    same_direction_count = max(positive_directions, negative_directions)
    supported_count = int(len(supported))

    return {
        "supported_period_count": supported_count,
        "period_support_pass": supported_count >= MIN_SUPPORTED_PERIODS,
        "positive_direction_periods": positive_directions,
        "negative_direction_periods": negative_directions,
        "same_direction_period_count": same_direction_count,
        "direction_consistency_pass": same_direction_count >= MIN_SAME_DIRECTION_PERIODS,
        "total_positive_contribution": total_positive,
        "max_positive_contribution": max_contribution,
        "max_positive_contribution_share": max_share,
        "positive_contribution_concentration_pass": (
            max_share <= MAX_POSITIVE_CONTRIBUTION_SHARE
        ),
    }


def _fold_train_profiles(train_frame: pd.DataFrame) -> dict[tuple, dict]:
    required = {"fold_id", "first_oos_date", "branch", "k", "decision_date"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Train artifact missing columns: {sorted(required - set(train_frame.columns))}")
    result: dict[tuple, dict] = {}
    for (fold_id, branch, k), group in train_frame.groupby(
        ["fold_id", "branch", "k"], sort=True
    ):
        k = int(k)
        for instrument_id in TARGET_IDS:
            for horizon in HORIZONS:
                target_key = f"{instrument_id}__H{horizon}"
                selected = select_profile_training_observations(
                    group, instrument_id, horizon, str(group["first_oos_date"].iloc[0])
                )
                if selected.empty:
                    continue
                values = pd.to_numeric(selected[target_key], errors="coerce").to_numpy(dtype=float)
                valid = np.isfinite(values)
                values = values[valid]
                selected = selected.loc[valid]
                if not len(values):
                    continue
                baseline = float(np.mean(values))
                state_means = []
                for state in range(k):
                    weights = pd.to_numeric(
                        selected[f"{POSTERIOR_PREFIX}{state}"], errors="coerce"
                    ).to_numpy(dtype=float)
                    usable = np.isfinite(weights) & (weights > 0.0)
                    state_means.append(
                        float(np.dot(values[usable], weights[usable]) / weights[usable].sum())
                        if usable.any() else float("nan")
                    )
                result[(fold_id, branch, k, instrument_id, horizon)] = {
                    "baseline": baseline,
                    "state_means": np.asarray(state_means, dtype=float),
                }
    return result


def build_local_profile_stability(
    oos_frame: pd.DataFrame,
    train_frame: pd.DataFrame,
) -> pd.DataFrame:
    """Evaluate the registered local period gates for every M1 state profile."""
    required = {"fold_id", "decision_date", "branch", "k", "period"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS artifact missing columns: {sorted(required - set(oos_frame.columns))}")
    train_profiles = _fold_train_profiles(train_frame)
    output: list[dict] = []

    for branch in ("M1-A", "M1-B"):
        for k in (2, 3):
            branch_frame = oos_frame[
                (oos_frame["branch"] == branch) & (oos_frame["k"] == k)
            ].copy()
            for instrument_id in TARGET_IDS:
                for horizon in HORIZONS:
                    target_key = f"{instrument_id}__H{horizon}"
                    end_key = f"{target_key}__end_date"
                    posterior_columns = [f"{POSTERIOR_PREFIX}{state}" for state in range(k)]
                    needed = {target_key, end_key, *posterior_columns}
                    if not needed.issubset(branch_frame.columns):
                        raise ValueError(f"OOS artifact missing columns for {branch}/{instrument_id}/H{horizon}/K{k}")
                    cell = branch_frame[
                        pd.to_numeric(branch_frame[target_key], errors="coerce").notna()
                        & branch_frame[end_key].notna()
                    ].copy()
                    period_rows: list[dict] = []
                    squared_state_errors: list[float] = []
                    squared_baseline_errors: list[float] = []

                    degradation_rows = cell[cell["period"] == "2024_onward"]
                    for row in degradation_rows.itertuples(index=False):
                        item = row._asdict()
                        key = (item["fold_id"], branch, k, instrument_id, horizon)
                        profile = train_profiles.get(key)
                        if profile is None:
                            continue
                        y = float(item[target_key])
                        baseline = profile["baseline"]
                        posterior = np.asarray([item[column] for column in posterior_columns], dtype=float)
                        state_means = profile["state_means"]
                        if (
                            not np.isfinite(posterior).all()
                            or not np.isfinite(state_means).all()
                            or not np.isclose(posterior.sum(), 1.0, atol=1e-8, rtol=0.0)
                        ):
                            continue
                        state_prediction = float(np.dot(posterior, state_means))
                        squared_state_errors.append((y - state_prediction) ** 2)
                        squared_baseline_errors.append((y - baseline) ** 2)

                    for period in PERIOD_ORDER:
                        period_group = cell[cell["period"] == period]
                        for state in range(k):
                            weights_list: list[float] = []
                            excess_list: list[float] = []
                            for row in period_group.itertuples(index=False):
                                item = row._asdict()
                                profile = train_profiles.get(
                                    (item["fold_id"], branch, k, instrument_id, horizon)
                                )
                                if profile is None:
                                    continue
                                weight = float(item[posterior_columns[state]])
                                value = float(item[target_key])
                                if np.isfinite(weight) and weight > 0.0 and np.isfinite(value):
                                    weights_list.append(weight)
                                    excess_list.append(value - profile["baseline"])
                            weights = np.asarray(weights_list, dtype=float)
                            excess = np.asarray(excess_list, dtype=float)
                            ess = kish_effective_sample_size(weights) if len(weights) else 0.0
                            delta = (
                                float(np.dot(weights, excess) / weights.sum())
                                if len(weights) and weights.sum() > 0.0 else float("nan")
                            )
                            period_rows.append({
                                "period": period,
                                "state_id": state,
                                "kish_ess": ess,
                                "conditional_excess_mean": delta,
                            })

                    period_frame = pd.DataFrame(period_rows)
                    for state in range(k):
                        state_periods = period_frame[period_frame["state_id"] == state].drop(columns=["state_id"]).copy()
                        stability = summarize_period_stability(state_periods)
                        state_mse = (
                            float(np.mean(squared_state_errors))
                            if squared_state_errors else float("nan")
                        )
                        baseline_mse = (
                            float(np.mean(squared_baseline_errors))
                            if squared_baseline_errors else float("nan")
                        )
                        degradation = relative_mse_degradation(state_mse, baseline_mse)
                        degradation_pass = bool(
                            np.isfinite(degradation)
                            and degradation <= MAX_2024_RELATIVE_MSE_DEGRADATION
                        )
                        output.append({
                            "branch": branch,
                            "k": k,
                            "instrument_id": instrument_id,
                            "horizon": horizon,
                            "state_id": state,
                            **stability,
                            "2024_state_profile_mse": state_mse,
                            "2024_unconditional_baseline_mse": baseline_mse,
                            "2024_relative_mse_degradation": degradation,
                            "2024_degradation_pass": degradation_pass,
                            "local_stability_pass": bool(
                                stability["period_support_pass"]
                                and stability["direction_consistency_pass"]
                                and stability["positive_contribution_concentration_pass"]
                                and degradation_pass
                            ),
                        })
    return pd.DataFrame(output)


def run(
    output_dir: Path = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_stability.md",
) -> dict:
    oos_frame = pd.read_csv(output_dir / "m1_oos_posterior_and_targets.csv")
    train_frame = pd.read_csv(output_dir / "m1_profile_train_posterior_and_targets.csv")
    result = build_local_profile_stability(oos_frame, train_frame)
    output_path = output_dir / "m1_local_profile_stability_gates.csv"
    result.to_csv(output_path, index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# H6 M1 — local profile stability gates",
        "",
        f"- Profile cells: {len(result)}",
        f"- Local stability passes: {int(result.local_stability_pass.sum())}",
        "- Period excess is the OOS posterior-weighted mean of realized target minus the corresponding fold's purged unconditional train-fold mean.",
        "- Period ESS is computed from OOS posterior weights and realized-target-available observations only.",
        "- Positive contribution is ESS_period × max(conditional excess mean, 0); the largest period share must be <= 60%.",
        "- At least three periods must have ESS >= 60; at least two supported periods must share a non-zero direction.",
        "- The 2024-onward state-profile forecast is the OOS posterior-weighted mixture of fold-specific purged train state means. It passes only when its relative MSE increase over the unconditional train-fold-mean forecast is <= 5%.",
        "- This module reports local profile gates only. It does not apply Holm significance or assign branch-level SURVIVED/KILLED verdicts.",
        "",
        "| Branch | K | Profile cells | Local passes |",
        "|---|---:|---:|---:|",
    ]
    for (branch, k), group in result.groupby(["branch", "k"], sort=True):
        lines.append(
            f"| {branch} | {k} | {len(group)} | {int(group.local_stability_pass.sum())} |"
        )
    lines.append("")
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return {"gates": output_path, "report": report_path, "frame": result}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate registered M1 local period-stability gates."
    )
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward")
    parser.add_argument("--report", type=Path, default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_stability.md")
    args = parser.parse_args()
    result = run(args.output_dir, args.report)
    frame = result["frame"]
    print(f"Local profile gates: {len(frame)}")
    print(f"Local passes: {int(frame.local_stability_pass.sum())}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
