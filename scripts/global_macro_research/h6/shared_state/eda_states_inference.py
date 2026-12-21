from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2

from .data import TARGET_IDS
from .eda_states_design import design_feature_names

HORIZONS = (5, 20)
STATE_COUNTS = (2, 3)
EDA_HYPOTHESIS_COUNT = 40
PROSPECTIVE_FAMILY_SIZE = 140
FAMILY_ALPHA = 0.05


def newey_west_joint_test(outcome: np.ndarray, design: np.ndarray,
                          time_positions: np.ndarray, *, lag: int) -> dict:
    """OLS joint Wald test with Bartlett HAC using original canonical grid distances."""
    y = np.asarray(outcome, dtype=float)
    z = np.asarray(design, dtype=float)
    positions = np.asarray(time_positions, dtype=int)
    if y.ndim != 1 or z.ndim != 2 or positions.ndim != 1:
        raise ValueError("outcome/time_positions must be 1D and design must be 2D")
    if len(y) != len(z) or len(y) != len(positions):
        raise ValueError("Regression arrays must have matching row counts")
    if lag < 0 or np.any(np.diff(positions) <= 0):
        raise ValueError("HAC lag must be nonnegative and positions strictly increasing")
    if not len(y):
        return {"status": "NO_OOS_OBSERVATIONS", "p_value": 1.0, "n_observations": 0}
    if not np.isfinite(y).all() or not np.isfinite(z).all():
        raise ValueError("Regression inputs must be finite")
    x = np.column_stack([np.ones(len(y)), z])
    n, p = x.shape
    q = z.shape[1]
    if n <= p:
        return {"status": "INSUFFICIENT_OOS_OBSERVATIONS", "p_value": 1.0,
                "n_observations": int(n), "n_parameters": int(p), "degrees_of_freedom": int(q)}
    if np.linalg.matrix_rank(x) < p:
        return {"status": "RANK_DEFICIENT_DESIGN", "p_value": 1.0,
                "n_observations": int(n), "n_parameters": int(p), "degrees_of_freedom": int(q)}
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ (x.T @ y)
    scores = x * (y - x @ beta)[:, None]
    meat = scores.T @ scores
    lookup = {int(position): i for i, position in enumerate(positions)}
    for distance in range(1, lag + 1):
        left = [i for i, position in enumerate(positions)
                if int(position) + distance in lookup]
        if not left:
            continue
        right = [lookup[int(positions[i]) + distance] for i in left]
        cross = scores[left].T @ scores[right]
        meat += (1.0 - distance / (lag + 1.0)) * (cross + cross.T)
    covariance = xtx_inv @ meat @ xtx_inv
    tested_beta, tested_cov = beta[1:], covariance[1:, 1:]
    if not np.isfinite(tested_cov).all():
        return {"status": "NONFINITE_HAC_COVARIANCE", "p_value": 1.0,
                "n_observations": int(n), "n_parameters": int(p)}
    if np.linalg.matrix_rank(tested_cov) < q:
        return {"status": "SINGULAR_HAC_COVARIANCE", "p_value": 1.0,
                "n_observations": int(n), "n_parameters": int(p)}
    statistic = max(float(tested_beta.T @ np.linalg.solve(tested_cov, tested_beta)), 0.0)
    return {
        "status": "TESTED", "test_statistic": statistic, "degrees_of_freedom": int(q),
        "p_value": float(chi2.sf(statistic, df=q)), "n_observations": int(n),
        "n_parameters": int(p), "hac_lag": int(lag),
        "coefficients": beta[1:].tolist(), "hac_covariance": tested_cov.tolist(),
    }


def build_eda_hypothesis_grid() -> pd.DataFrame:
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            for k in STATE_COUNTS:
                rows.append({
                    "test_id": f"EDA|{iid}|H{horizon}|K{k}", "model": "EDA-States",
                    "instrument_id": iid, "horizon": horizon, "k": k,
                    "hypothesis_type": "JOINT_SOURCE_MEMBERSHIP",
                })
    frame = pd.DataFrame(rows)
    if len(frame) != EDA_HYPOTHESIS_COUNT or frame.test_id.duplicated().any():
        raise RuntimeError("EDA registry must contain exactly 40 unique hypotheses")
    return frame


def build_eda_confirmatory_tests(oos_frame: pd.DataFrame,
                                 train_baselines: dict[tuple, float]) -> pd.DataFrame:
    required = {"fold_id", "decision_date", "decision_index", "k"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS frame missing columns: {sorted(required - set(oos_frame.columns))}")
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target_key = f"{iid}__H{horizon}"
            for k in STATE_COUNTS:
                features = design_feature_names(k)
                cell_rows = []
                for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                    baseline = train_baselines.get((fold_id, iid, horizon), np.nan)
                    if not np.isfinite(baseline) or target_key not in group:
                        continue
                    selected = group.copy()
                    selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
                    selected = selected[selected[target_key].notna()].copy()
                    selected = selected.dropna(subset=features)
                    if selected.empty:
                        continue
                    y = selected[target_key].to_numpy(dtype=float) - float(baseline)
                    x = selected[features].to_numpy(dtype=float)
                    test = newey_west_joint_test(
                        y, x, selected["decision_index"].to_numpy(dtype=int),
                        lag=horizon - 1,
                    )
                    cell_rows.append((test, len(selected)))
                # Pool fold OOS rows, but never let HAC bridge between fold boundaries.
                # Fold boundaries are represented by gaps in the global decision_index.
                if cell_rows:
                    combined = oos_frame[oos_frame["fold_id"].isin(
                        oos_frame["fold_id"].unique())].copy()
                    parts_y, parts_x, parts_pos = [], [], []
                    for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                        baseline = train_baselines.get((fold_id, iid, horizon), np.nan)
                        if not np.isfinite(baseline) or target_key not in group:
                            continue
                        selected = group.copy()
                        selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
                        selected = selected[selected[target_key].notna()].dropna(subset=features)
                        if len(selected):
                            parts_y.append(selected[target_key].to_numpy(dtype=float) - baseline)
                            parts_x.append(selected[features].to_numpy(dtype=float))
                            parts_pos.append(selected["decision_index"].to_numpy(dtype=int))
                    if parts_y:
                        y, x, positions = map(np.concatenate, (parts_y, parts_x, parts_pos))
                        order = np.argsort(positions, kind="mergesort")
                        result = newey_west_joint_test(y[order], x[order], positions[order], lag=horizon - 1)
                    else:
                        result = {"status": "NO_OOS_OBSERVATIONS", "p_value": 1.0, "n_observations": 0}
                else:
                    result = {"status": "NO_OOS_OBSERVATIONS", "p_value": 1.0, "n_observations": 0}
                rows.append({
                    "test_id": f"EDA|{iid}|H{horizon}|K{k}", "model": "EDA-States",
                    "instrument_id": iid, "horizon": horizon, "k": k,
                    "hypothesis_type": "JOINT_SOURCE_MEMBERSHIP", **result,
                })
    frame = pd.DataFrame(rows)
    if len(frame) != EDA_HYPOTHESIS_COUNT or frame.test_id.duplicated().any():
        raise RuntimeError("EDA inference must emit exactly 40 unique tests")
    return frame


def build_prospective_family(eda_tests: pd.DataFrame) -> pd.DataFrame:
    """Assemble the registered 140 IDs; unavailable downstream tests remain explicit."""
    expected = build_eda_hypothesis_grid()
    if len(eda_tests) != EDA_HYPOTHESIS_COUNT or set(eda_tests.test_id) != set(expected.test_id):
        raise ValueError("EDA tests do not match the fixed 40-hypothesis registry")
    rows = eda_tests.copy()
    for model, count in (("HMM-A", 40), ("HMM-B", 40), ("M3", 20)):
        if model == "M3":
            cells = [(iid, h, None) for iid in TARGET_IDS for h in HORIZONS]
        else:
            cells = [(iid, h, k) for iid in TARGET_IDS for h in HORIZONS for k in STATE_COUNTS]
        for iid, horizon, k in cells:
            suffix = f"|K{k}" if k is not None else ""
            rows.loc[len(rows)] = {
                "test_id": f"{model}|{iid}|H{horizon}{suffix}", "model": model,
                "instrument_id": iid, "horizon": horizon, "k": k,
                "hypothesis_type": "REGISTERED_DOWNSTREAM_PLACEHOLDER",
                "status": "NOT_AVAILABLE", "p_value": np.nan,
            }
    if len(rows) != PROSPECTIVE_FAMILY_SIZE or rows.test_id.duplicated().any():
        raise RuntimeError("Prospective registry must contain exactly 140 unique hypotheses")
    return rows


def holm_adjust_complete_prospective_family(family: pd.DataFrame) -> pd.DataFrame:
    if len(family) != PROSPECTIVE_FAMILY_SIZE or family.test_id.duplicated().any():
        raise ValueError("Prospective family must contain exactly 140 unique hypotheses")
    if "status" not in family or not (family.status == "TESTED").all():
        raise ValueError("Holm adjustment is blocked until all 140 registered tests are available")
    p = pd.to_numeric(family.p_value, errors="coerce").to_numpy(dtype=float)
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("All 140 p-values must be finite and in [0, 1]")
    result = family.copy().reset_index(drop=True)
    order = np.argsort(p, kind="mergesort")
    adjusted_sorted = np.maximum.accumulate(
        np.minimum(1.0, (PROSPECTIVE_FAMILY_SIZE - np.arange(PROSPECTIVE_FAMILY_SIZE)) * p[order])
    )
    adjusted = np.empty_like(adjusted_sorted)
    adjusted[order] = adjusted_sorted
    result["holm_adjusted_p"] = adjusted
    result["holm_reject_0_05"] = adjusted < FAMILY_ALPHA
    return result
