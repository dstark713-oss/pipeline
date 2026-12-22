from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS
from .eda_states_design import build_eda_design_matrix, design_feature_names
from .h6_common import select_profile_training_observations

HORIZONS = (5, 20)
PERIOD_ORDER = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")
ESS_MINIMUM = 60.0
MIN_SUPPORTED_PERIODS = 3
MIN_SAME_DIRECTION_PERIODS = 2
MAX_POSITIVE_CONTRIBUTION_SHARE = 0.60
MAX_2024_RELATIVE_MSE_DEGRADATION = 0.05


def period_label(value: str) -> str:
    date = pd.Timestamp(value)
    if date < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def kish_ess(weights: np.ndarray) -> float:
    w = np.asarray(weights, dtype=float)
    w = w[np.isfinite(w) & (w > 0.0)]
    if not len(w) or float(np.dot(w, w)) <= 0.0:
        return 0.0
    return float(w.sum() ** 2 / np.dot(w, w))


def aggregate_source_state_support(diagnostics: pd.DataFrame, *, expected_states: int) -> dict:
    required = {"source_instrument_id", "source_state", "period", "period_support_pass"}
    if not required.issubset(diagnostics.columns):
        raise ValueError(f"Support diagnostics missing columns: {sorted(required - set(diagnostics.columns))}")
    if diagnostics.duplicated(["source_instrument_id", "source_state", "period"]).any():
        raise ValueError("Duplicate source-state-period support rows")
    counts = diagnostics.groupby(["source_instrument_id", "source_state"])["period_support_pass"].sum()
    supported = int((counts >= MIN_SUPPORTED_PERIODS).sum())
    return {
        "expected_states": int(expected_states),
        "supported_states": supported,
        "aggregate_support_pass": bool(supported == expected_states),
    }


def _train_fit(train_group: pd.DataFrame, iid: str, horizon: int, k: int,
               first_oos_date: str) -> dict:
    target_key = f"{iid}__H{horizon}"
    selected = select_profile_training_observations(
        train_group, iid, horizon, first_oos_date
    )
    if selected.empty:
        return {"status": "NO_PURGED_TARGETS", "baseline": np.nan, "beta": None,
                "n_observations": 0}
    baseline = float(pd.to_numeric(selected[target_key], errors="coerce").mean())
    design = build_eda_design_matrix(selected, k)
    names = design_feature_names(k)
    y = pd.to_numeric(selected[target_key], errors="coerce").to_numpy(dtype=float)
    x = design[names].to_numpy(dtype=float)
    valid = np.isfinite(y) & np.isfinite(x).all(axis=1)
    y, x = y[valid], x[valid]
    matrix = np.column_stack([np.ones(len(y)), x])
    if len(y) <= matrix.shape[1] or np.linalg.matrix_rank(matrix) < matrix.shape[1]:
        return {"status": "RANK_OR_SAMPLE_FAILURE", "baseline": baseline,
                "beta": None, "n_observations": int(len(y))}
    beta = np.linalg.lstsq(matrix, y, rcond=None)[0]
    return {"status": "FITTED", "baseline": baseline, "beta": beta,
            "n_observations": int(len(y))}


def build_eda_train_fits(train_frame: pd.DataFrame) -> dict[tuple, dict]:
    """Fit compact fold-local train models; callers should discard the input panel."""
    required = {"fold_id", "first_oos_date", "k"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Training frame missing columns: {sorted(required - set(train_frame.columns))}")
    fits = {}
    for (fold_id, k), group in train_frame.groupby(["fold_id", "k"], sort=True):
        first_oos = str(group["first_oos_date"].iloc[0])
        for iid in TARGET_IDS:
            for horizon in HORIZONS:
                fits[(fold_id, int(k), iid, horizon)] = _train_fit(
                    group, iid, horizon, int(k), first_oos
                )
    return fits


def build_eda_train_profiles(train_frame: pd.DataFrame, train_fits: dict[tuple, dict] | None = None) -> pd.DataFrame:
    """Persist purged train profiles with vectorized source-state summaries."""
    required = {"fold_id", "first_oos_date", "decision_date"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Training frame missing columns: {sorted(required - set(train_frame.columns))}")
    rows = []
    fit_lookup = train_fits or {}
    for (fold_id, k), group in train_frame.groupby(["fold_id", "k"], sort=True):
        first_oos = str(group["first_oos_date"].iloc[0])
        categories = ("low", "high") if int(k) == 2 else ("low", "mid", "high")
        weight_keys = [
            (source_iid, category, f"{source_iid}__K{int(k)}__w_{category}")
            for source_iid in TARGET_IDS for category in categories
        ]
        for iid in TARGET_IDS:
            for horizon in HORIZONS:
                fit = fit_lookup.get((fold_id, int(k), iid, horizon))
                if fit is None:
                    fit = _train_fit(group, iid, horizon, int(k), first_oos)
                selected = select_profile_training_observations(group, iid, horizon, first_oos)
                target_key = f"{iid}__H{horizon}"
                values = pd.to_numeric(selected[target_key], errors="coerce").to_numpy(dtype=float)
                weight_matrix = selected[[item[2] for item in weight_keys]].apply(
                    pd.to_numeric, errors="coerce"
                ).to_numpy(dtype=float)
                valid = np.isfinite(values)[:, None] & np.isfinite(weight_matrix) & (weight_matrix > 0.0)
                weights = np.where(valid, weight_matrix, 0.0)
                weight_sums = weights.sum(axis=0)
                weighted_sums = (weights * np.where(np.isfinite(values), values, 0.0)[:, None]).sum(axis=0)
                squared_sums = np.square(weights).sum(axis=0)
                weighted_means = np.divide(
                    weighted_sums, weight_sums,
                    out=np.full(len(weight_keys), np.nan), where=weight_sums > 0.0
                )
                esses = np.divide(
                    np.square(weight_sums), squared_sums,
                    out=np.zeros(len(weight_keys)), where=squared_sums > 0.0
                )
                row = {
                    "fold_id": fold_id, "k": int(k), "instrument_id": iid,
                    "horizon": horizon, "first_oos_date": first_oos,
                    "unconditional_train_mean": fit["baseline"],
                    "profile_status": fit["status"],
                    "n_purged_train_observations": fit["n_observations"],
                    "intercept_and_additive_coefficients": (
                        fit["beta"].tolist() if fit["beta"] is not None else None
                    ),
                }
                for index, (source_iid, category, _) in enumerate(weight_keys):
                    profile_key = f"source_profile__{source_iid}__{category}"
                    row[f"{profile_key}__weighted_mean"] = (
                        float(weighted_means[index]) if np.isfinite(weighted_means[index]) else np.nan
                    )
                    row[f"{profile_key}__kish_ess"] = float(esses[index])
                rows.append(row)
    return pd.DataFrame(rows)

def build_eda_stability(oos_frame: pd.DataFrame, train_fits: dict[tuple, dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate source-state ESS and target-cell gates using array operations."""
    required = {"fold_id", "decision_date", "period", "k"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS frame missing columns: {sorted(required - set(oos_frame.columns))}")
    source_rows, cell_rows = [], []
    folds = oos_frame["fold_id"].to_numpy()
    periods = oos_frame["period"].astype(str).to_numpy()

    for k in (2, 3):
        k_frame = oos_frame.loc[oos_frame["k"].to_numpy() == k]
        if k_frame.empty:
            continue
        folds_k = k_frame["fold_id"].to_numpy()
        periods_k = k_frame["period"].astype(str).to_numpy()
        categories = ("low", "high") if k == 2 else ("low", "mid", "high")
        names = design_feature_names(k)
        x_all = k_frame[names].to_numpy(dtype=float, copy=False)

        for target_iid in TARGET_IDS:
            for horizon in HORIZONS:
                target_key = f"{target_iid}__H{horizon}"
                y_all = pd.to_numeric(k_frame[target_key], errors="coerce").to_numpy(dtype=float)
                baseline_by_fold = {
                    fold_id: float(train_fits.get((fold_id, k, target_iid, horizon), {}).get("baseline", np.nan))
                    for fold_id in pd.unique(folds_k)
                }
                baseline_all = np.fromiter(
                    (baseline_by_fold.get(fold_id, np.nan) for fold_id in folds_k),
                    dtype=float, count=len(folds_k)
                )
                target_valid = np.isfinite(y_all) & np.isfinite(baseline_all)
                diagnostics = []
                for source_iid in TARGET_IDS:
                    for category in categories:
                        weight_key = f"{source_iid}__K{k}__w_{category}"
                        weights_all = pd.to_numeric(k_frame[weight_key], errors="coerce").to_numpy(dtype=float)
                        for period in PERIOD_ORDER:
                            mask = target_valid & (periods_k == period) & np.isfinite(weights_all) & (weights_all > 0.0)
                            weights = weights_all[mask]
                            values = y_all[mask]
                            baselines = baseline_all[mask]
                            ess = kish_ess(weights)
                            delta = (
                                float(np.dot(weights, values - baselines) / weights.sum())
                                if len(weights) else np.nan
                            )
                            record = {
                                "k": k, "target_instrument_id": target_iid,
                                "target_horizon": horizon, "source_instrument_id": source_iid,
                                "source_state": category, "period": period,
                                "kish_ess": ess, "conditional_excess_mean": delta,
                                "period_support_pass": bool(ess >= ESS_MINIMUM),
                            }
                            source_rows.append(record)
                            diagnostics.append(record)

                diag = pd.DataFrame(diagnostics)
                expected_states = len(TARGET_IDS) * len(categories)
                support_summary = aggregate_source_state_support(diag, expected_states=expected_states)
                supported_state_count = support_summary["supported_states"]
                aggregate_support = support_summary["aggregate_support_pass"]
                supported = diag[
                    diag.period_support_pass
                    & pd.to_numeric(diag["conditional_excess_mean"], errors="coerce").notna()
                ]
                period_effects = supported.groupby("period")["conditional_excess_mean"].mean()
                positive = int((period_effects > 0).sum())
                negative = int((period_effects < 0).sum())
                direction_count = max(positive, negative)
                period_contributions = (
                    supported.assign(
                        positive_contribution=(
                            pd.to_numeric(supported["kish_ess"], errors="coerce").fillna(0.0)
                            * pd.to_numeric(supported["conditional_excess_mean"], errors="coerce").clip(lower=0.0)
                        )
                    ).groupby("period")["positive_contribution"].sum()
                )
                total_positive = float(period_contributions.sum())
                max_share = (
                    float(period_contributions.max() / total_positive)
                    if total_positive > 0 else 0.0
                )

                # Evaluate the 2024+ forecast in vectorized fold blocks.
                recent = (periods_k == "2024_onward") & target_valid & np.isfinite(x_all).all(axis=1)
                model_errors, baseline_errors = [], []
                for fold_id in pd.unique(folds_k[recent]):
                    mask = recent & (folds_k == fold_id)
                    fit = train_fits.get((fold_id, k, target_iid, horizon), {})
                    if fit.get("status") != "FITTED" or not mask.any():
                        continue
                    beta = np.asarray(fit["beta"], dtype=float)
                    prediction = beta[0] + x_all[mask] @ beta[1:]
                    model_errors.append((y_all[mask] - prediction) ** 2)
                    baseline_errors.append((y_all[mask] - float(fit["baseline"])) ** 2)
                model_mse = float(np.mean(np.concatenate(model_errors))) if model_errors else np.nan
                baseline_mse = float(np.mean(np.concatenate(baseline_errors))) if baseline_errors else np.nan
                degradation = (
                    model_mse / baseline_mse - 1.0
                    if np.isfinite(model_mse) and np.isfinite(baseline_mse) and baseline_mse > 0
                    else np.nan
                )
                direction_pass = direction_count >= MIN_SAME_DIRECTION_PERIODS
                concentration_pass = max_share <= MAX_POSITIVE_CONTRIBUTION_SHARE
                degradation_pass = bool(np.isfinite(degradation) and degradation <= MAX_2024_RELATIVE_MSE_DEGRADATION)
                cell_rows.append({
                    "k": k, "target_instrument_id": target_iid,
                    "target_horizon": horizon, "source_state_count": expected_states,
                    "source_states_supported_in_3_of_4_periods": supported_state_count,
                    "aggregate_support_pass": aggregate_support,
                    "positive_direction_periods": positive, "negative_direction_periods": negative,
                    "same_direction_count": direction_count, "direction_consistency_pass": direction_pass,
                    "max_positive_contribution_share": max_share,
                    "positive_contribution_concentration_pass": concentration_pass,
                    "2024_model_mse": model_mse, "2024_baseline_mse": baseline_mse,
                    "2024_relative_mse_degradation": degradation,
                    "2024_degradation_pass": degradation_pass,
                    "target_cell_stability_pass": bool(
                        aggregate_support and direction_pass and concentration_pass and degradation_pass
                    ),
                })
    return pd.DataFrame(source_rows), pd.DataFrame(cell_rows)
