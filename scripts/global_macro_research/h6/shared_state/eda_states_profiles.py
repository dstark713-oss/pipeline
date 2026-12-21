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


def build_eda_train_profiles(train_frame: pd.DataFrame) -> pd.DataFrame:
    required = {"fold_id", "first_oos_date", "decision_date"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Training frame missing columns: {sorted(required - set(train_frame.columns))}")
    rows = []
    for (fold_id, k), group in train_frame.groupby(["fold_id", "k"], sort=True):
        first_oos = str(group["first_oos_date"].iloc[0])
        for iid in TARGET_IDS:
            for horizon in HORIZONS:
                fit = _train_fit(group, iid, horizon, int(k), first_oos)
                rows.append({
                    "fold_id": fold_id, "k": int(k), "instrument_id": iid,
                    "horizon": horizon, "first_oos_date": first_oos,
                    "unconditional_train_mean": fit["baseline"],
                    "profile_status": fit["status"],
                    "n_purged_train_observations": fit["n_observations"],
                    "intercept_and_coefficients": (
                        fit["beta"].tolist() if fit["beta"] is not None else None
                    ),
                })
    return pd.DataFrame(rows)


def build_eda_stability(oos_frame: pd.DataFrame, train_frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate all-source soft-weight support and target-cell stability gates."""
    required = {"fold_id", "decision_date", "period", "k"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS frame missing columns: {sorted(required - set(oos_frame.columns))}")
    train_fits = {}
    for (fold_id, k), group in train_frame.groupby(["fold_id", "k"], sort=True):
        first_oos = str(group["first_oos_date"].iloc[0])
        for iid in TARGET_IDS:
            for horizon in HORIZONS:
                train_fits[(fold_id, int(k), iid, horizon)] = _train_fit(
                    group, iid, horizon, int(k), first_oos
                )

    source_rows, cell_rows = [], []
    for (k, target_iid, horizon), cell in oos_frame.groupby(
        ["k", "target_instrument_id", "target_horizon"], sort=True
    ):
        target_key = f"{target_iid}__H{horizon}"
        cell = cell[pd.to_numeric(cell[target_key], errors="coerce").notna()].copy()
        diagnostics = []
        for source_iid in TARGET_IDS:
            categories = ("low", "high") if int(k) == 2 else ("low", "mid", "high")
            for category in categories:
                weight_key = f"{source_iid}__K{int(k)}__w_{category}"
                for period in PERIOD_ORDER:
                    subset = cell[cell["period"] == period]
                    weights = pd.to_numeric(subset.get(weight_key), errors="coerce").to_numpy(dtype=float)
                    values = pd.to_numeric(subset[target_key], errors="coerce").to_numpy(dtype=float)
                    valid = np.isfinite(weights) & (weights > 0.0) & np.isfinite(values)
                    weights, values = weights[valid], values[valid]
                    ess = kish_ess(weights)
                    excess_values = []
                    for row in subset.loc[valid].itertuples(index=False):
                        item = row._asdict()
                        baseline = train_fits.get(
                            (item["fold_id"], int(k), target_iid, int(horizon)), {}
                        ).get("baseline", np.nan)
                        if np.isfinite(baseline):
                            excess_values.append(float(item[target_key]) - float(baseline))
                    delta = (
                        float(np.dot(weights[:len(excess_values)], np.asarray(excess_values)) / weights[:len(excess_values)].sum())
                        if len(excess_values) and len(weights[:len(excess_values)]) else np.nan
                    )
                    passed = bool(ess >= ESS_MINIMUM)
                    record = {
                        "k": int(k), "target_instrument_id": target_iid,
                        "target_horizon": int(horizon), "source_instrument_id": source_iid,
                        "source_state": category, "period": period, "kish_ess": ess,
                        "conditional_excess_mean": delta, "period_support_pass": passed,
                    }
                    source_rows.append(record)
                    diagnostics.append(record)

        diag = pd.DataFrame(diagnostics)
        supported = diag[diag.period_support_pass]
        supported_period_count = int(
            diag.groupby(["source_instrument_id", "source_state"])["period_support_pass"]
            .sum().ge(MIN_SUPPORTED_PERIODS).sum()
        )
        expected_states = len(TARGET_IDS) * (2 if int(k) == 2 else 3)
        aggregate_support = supported_period_count == expected_states
        effects = pd.to_numeric(supported["conditional_excess_mean"], errors="coerce").dropna()
        positive = int((effects > 0).sum())
        negative = int((effects < 0).sum())
        direction_count = max(positive, negative)
        contributions = (
            pd.to_numeric(diag["kish_ess"], errors="coerce").fillna(0.0)
            * pd.to_numeric(diag["conditional_excess_mean"], errors="coerce").fillna(0.0).clip(lower=0.0)
        )
        total_positive = float(contributions.sum())
        max_share = float(contributions.max() / total_positive) if total_positive > 0 else 0.0

        squared_model, squared_baseline = [], []
        for row in cell[cell["period"] == "2024_onward"].itertuples(index=False):
            item = row._asdict()
            fit = train_fits.get((item["fold_id"], int(k), target_iid, int(horizon)), {})
            if fit.get("status") != "FITTED":
                continue
            names = design_feature_names(int(k))
            x = np.asarray([item.get(name, np.nan) for name in names], dtype=float)
            if not np.isfinite(x).all():
                continue
            prediction = float(np.dot(np.r_[1.0, x], np.asarray(fit["beta"], dtype=float)))
            y = float(item[target_key])
            squared_model.append((y - prediction) ** 2)
            squared_baseline.append((y - float(fit["baseline"])) ** 2)
        model_mse = float(np.mean(squared_model)) if squared_model else np.nan
        baseline_mse = float(np.mean(squared_baseline)) if squared_baseline else np.nan
        degradation = (
            model_mse / baseline_mse - 1.0
            if np.isfinite(model_mse) and np.isfinite(baseline_mse) and baseline_mse > 0
            else np.nan
        )
        direction_pass = direction_count >= MIN_SAME_DIRECTION_PERIODS
        concentration_pass = max_share <= MAX_POSITIVE_CONTRIBUTION_SHARE
        degradation_pass = bool(
            np.isfinite(degradation) and degradation <= MAX_2024_RELATIVE_MSE_DEGRADATION
        )
        cell_rows.append({
            "k": int(k), "target_instrument_id": target_iid,
            "target_horizon": int(horizon), "source_state_count": expected_states,
            "source_states_supported_in_3_of_4_periods": supported_period_count,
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
