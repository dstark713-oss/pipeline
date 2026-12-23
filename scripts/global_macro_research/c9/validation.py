from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FACTOR_IDS


def validate_real_data_ols(
    aligned: pd.DataFrame,
    result: pd.DataFrame,
    target_id: str,
    *,
    rtol: float = 1e-7,
    atol: float = 1e-10,
) -> list[dict]:
    """Cross-check selected real-data expanding-OLS rows against direct lstsq.

    Checkpoints are the first, middle and last successfully decomposed intervals.
    For each checkpoint, the direct fit uses aligned rows strictly before that
    interval, independently reconstructing coefficients, intercept, condition
    number and both components.
    """
    if len(aligned) != len(result):
        raise ValueError(
            f"{target_id}: aligned/result length mismatch "
            f"({len(aligned)} != {len(result)})."
        )
    if result.empty:
        raise ValueError(f"{target_id}: no rows available for OLS validation.")

    ok_positions = np.flatnonzero(result["status"].eq("OK").to_numpy())
    if not len(ok_positions):
        raise ValueError(f"{target_id}: no successful rows available for OLS validation.")
    selected = sorted(set((
        int(ok_positions[0]),
        int(ok_positions[len(ok_positions) // 2]),
        int(ok_positions[-1]),
    )))

    x_all = aligned.loc[:, FACTOR_IDS].to_numpy(dtype=np.float64)
    y_all = aligned["target_return"].to_numpy(dtype=np.float64)
    checks = []

    for position in selected:
        observed = result.iloc[position]
        training_n = int(observed["training_observations"])
        if training_n != position:
            raise AssertionError(
                f"{target_id} position {position}: expected {position} prior "
                f"observations, found {training_n}."
            )
        if training_n < 2:
            raise AssertionError(f"{target_id} position {position}: insufficient direct-fit history.")

        x_train = x_all[:position]
        y_train = y_all[:position]
        means = x_train.mean(axis=0)
        scales = x_train.std(axis=0, ddof=1)
        if not np.isfinite(scales).all() or np.any(scales <= 0):
            raise AssertionError(
                f"{target_id} position {position}: invalid factor scale in direct fit."
            )
        standardized_x = (x_train - means) / scales
        direct_condition = float(np.linalg.cond(standardized_x))
        standardized_design = np.column_stack((
            np.ones(training_n, dtype=np.float64), standardized_x
        ))
        standardized_coefficients, _, direct_rank, _ = np.linalg.lstsq(
            standardized_design, y_train, rcond=None
        )
        if direct_rank != len(FACTOR_IDS) + 1:
            raise AssertionError(
                f"{target_id} position {position}: direct OLS design is rank deficient."
            )

        direct_beta = standardized_coefficients[1:] / scales
        direct_intercept = float(
            standardized_coefficients[0] - np.dot(means, direct_beta)
        )
        current_x = x_all[position]
        current_y = float(y_all[position])
        direct_factor = float(np.dot(direct_beta, current_x))
        direct_residual = float(current_y - direct_factor)

        observed_beta = np.asarray(
            [observed[f"beta_{factor}"] for factor in FACTOR_IDS],
            dtype=np.float64,
        )
        comparisons = {
            "beta": (observed_beta, direct_beta),
            "intercept": (float(observed["intercept"]), direct_intercept),
            "condition_number": (
                float(observed["condition_number"]), direct_condition
            ),
            "factor_component": (
                float(observed["factor_component"]), direct_factor
            ),
            "residual_component": (
                float(observed["residual_component"]), direct_residual
            ),
        }
        errors = {}
        for name, (actual, expected) in comparisons.items():
            if not np.allclose(actual, expected, rtol=rtol, atol=atol):
                max_error = float(np.max(np.abs(np.asarray(actual) - np.asarray(expected))))
                raise AssertionError(
                    f"{target_id} position {position}: {name} differs from direct "
                    f"OLS (max_abs_error={max_error:.12g}, rtol={rtol}, atol={atol})."
                )
            errors[name] = float(
                np.max(np.abs(np.asarray(actual) - np.asarray(expected)))
            )

        checks.append({
            "target_id": target_id,
            "position": position,
            "decision_date": str(observed["decision_date"]),
            "interval_end_date": str(observed["interval_end_date"]),
            "training_observations": training_n,
            "direct_rank": int(direct_rank),
            "incremental_condition_number": float(observed["condition_number"]),
            "direct_condition_number": direct_condition,
            "max_abs_errors": errors,
            "status": "PASS",
        })

    return checks
