from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2

from .data import TARGET_IDS


HORIZONS = (5, 20)
STATE_COUNTS = (2, 3)


def _joint_hmm_only(
    outcome: np.ndarray,
    design: np.ndarray,
    positions: np.ndarray,
    control_count: int,
    lag: int,
    control_names: list[str],
    tested_names: list[str],
) -> dict:
    """Full OLS with Bartlett HAC; Wald restriction covers HMM terms only."""
    y = np.asarray(outcome, dtype=float)
    z = np.asarray(design, dtype=float)
    time = np.asarray(positions, dtype=np.int64)
    if y.ndim != 1 or z.ndim != 2 or time.ndim != 1:
        raise ValueError("Invalid HMM regression array dimensions")
    if len(y) != len(z) or len(y) != len(time):
        raise ValueError("HMM regression arrays must have matching lengths")
    if not np.isfinite(y).all() or not np.isfinite(z).all():
        raise ValueError("HMM regression inputs must be finite")
    if lag < 0 or (len(time) > 1 and np.any(np.diff(time) <= 0)):
        raise ValueError("HAC positions must be strictly increasing")
    if z.shape[1] != control_count + len(tested_names):
        raise ValueError("Control and tested coordinate counts do not match the design")

    x = np.column_stack([np.ones(len(y)), z])
    n, p = x.shape
    q = len(tested_names)
    base = {
        "n_observations": int(n),
        "n_parameters": int(p),
        "hac_lag": int(lag),
        "degrees_of_freedom": int(q),
        "control_coordinates": control_names,
        "tested_coordinates": tested_names,
    }
    if n <= p:
        return {"status": "INSUFFICIENT_OOS_OBSERVATIONS", "p_value": 1.0, **base}
    if np.linalg.matrix_rank(x) < p:
        return {"status": "RANK_DEFICIENT_DESIGN", "p_value": 1.0, **base}

    xtx_inverse = np.linalg.inv(x.T @ x)
    beta = xtx_inverse @ (x.T @ y)
    scores = x * (y - x @ beta)[:, None]
    meat = scores.T @ scores

    for distance in range(1, lag + 1):
        right = np.searchsorted(time, time + distance)
        valid = right < len(time)
        left_indices = np.flatnonzero(valid)
        right_indices = right[valid]
        exact = time[right_indices] == time[left_indices] + distance
        left_indices = left_indices[exact]
        right_indices = right_indices[exact]
        if len(left_indices):
            cross = scores[left_indices].T @ scores[right_indices]
            meat += (1.0 - distance / (lag + 1.0)) * (cross + cross.T)

    covariance = xtx_inverse @ meat @ xtx_inverse
    tested_indices = np.arange(p - q, p)
    tested_beta = beta[tested_indices]
    tested_covariance = covariance[np.ix_(tested_indices, tested_indices)]
    if not np.isfinite(tested_covariance).all():
        return {"status": "NONFINITE_HAC_COVARIANCE", "p_value": 1.0, **base}
    if np.linalg.matrix_rank(tested_covariance) < q:
        return {"status": "SINGULAR_HAC_COVARIANCE", "p_value": 1.0, **base}

    statistic = max(
        float(tested_beta @ np.linalg.solve(tested_covariance, tested_beta)),
        0.0,
    )
    return {
        "status": "TESTED",
        "test_statistic": statistic,
        "p_value": float(chi2.sf(statistic, df=q)),
        "coefficients": beta[1:].tolist(),
        "tested_coefficients": tested_beta.tolist(),
        **base,
    }


def build_hmm_confirmatory_tests(
    oos_frame: pd.DataFrame,
    train_baselines: dict,
    branch: str,
) -> pd.DataFrame:
    """Emit the fixed 40 incremental tests for one HMM branch."""
    if branch not in {"HMM-A", "HMM-B"}:
        raise ValueError("Unknown HMM branch")

    rows = []
    for instrument_id in TARGET_IDS:
        for horizon in HORIZONS:
            target_key = f"{instrument_id}__H{horizon}"
            for k in STATE_COUNTS:
                states = ("high",) if k == 2 else ("mid", "high")
                control_names = [
                    f"src__{source_id}__K{k}__w_{state}"
                    for source_id in TARGET_IDS
                    for state in states
                ]
                tested_names = [
                    f"hmm__posterior_state_{state}" for state in range(k - 1)
                ]
                design_names = control_names + tested_names
                y_parts, x_parts, position_parts = [], [], []

                for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                    baseline = train_baselines.get(
                        (str(fold_id), k, instrument_id, horizon), np.nan
                    )
                    if not np.isfinite(baseline) or target_key not in group:
                        continue
                    selected = group.copy()
                    selected[target_key] = pd.to_numeric(
                        selected[target_key], errors="coerce"
                    )
                    selected = selected[selected[target_key].notna()].dropna(
                        subset=design_names
                    )
                    if selected.empty:
                        continue
                    y_parts.append(
                        selected[target_key].to_numpy(dtype=float) - float(baseline)
                    )
                    x_parts.append(selected[design_names].to_numpy(dtype=float))
                    position_parts.append(
                        selected["decision_index"].to_numpy(dtype=np.int64)
                    )

                if y_parts:
                    y = np.concatenate(y_parts)
                    x = np.concatenate(x_parts, axis=0)
                    positions = np.concatenate(position_parts)
                    order = np.argsort(positions, kind="mergesort")
                    y, x, positions = y[order], x[order], positions[order]
                    if len(np.unique(positions)) != len(positions):
                        raise ValueError("Duplicate OOS canonical positions within HMM hypothesis")
                    result = _joint_hmm_only(
                        y,
                        x,
                        positions,
                        len(control_names),
                        horizon - 1,
                        control_names,
                        tested_names,
                    )
                else:
                    result = {
                        "status": "NO_OOS_OBSERVATIONS",
                        "p_value": 1.0,
                        "n_observations": 0,
                        "n_parameters": len(design_names) + 1,
                        "hac_lag": horizon - 1,
                        "degrees_of_freedom": k - 1,
                        "control_coordinates": control_names,
                        "tested_coordinates": tested_names,
                    }

                rows.append(
                    {
                        "test_id": f"{branch}|{instrument_id}|H{horizon}|K{k}",
                        "model": branch,
                        "instrument_id": instrument_id,
                        "horizon": horizon,
                        "k": k,
                        "hypothesis_type": "INCREMENTAL_HMM_POSTERIOR",
                        **result,
                    }
                )

    result_frame = pd.DataFrame(rows)
    if len(result_frame) != 40 or result_frame["test_id"].duplicated().any():
        raise RuntimeError("Each HMM branch must emit exactly 40 unique hypotheses")
    return result_frame
