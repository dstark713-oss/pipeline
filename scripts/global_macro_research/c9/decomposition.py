from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FACTOR_IDS, MAX_CONDITION_NUMBER, MIN_OLS_HISTORY


def expanding_ols_decomposition(
    aligned: pd.DataFrame,
    target_id: str,
    min_history: int = MIN_OLS_HISTORY,
    max_condition_number: float = MAX_CONDITION_NUMBER,
) -> pd.DataFrame:
    """Build strictly-prior expanding OLS components using sufficient statistics.

    Welford-style updates keep history accumulation linear in sample length.
    The current interval is decomposed before it is added to the estimation set.
    """
    if min_history < len(FACTOR_IDS) + 1:
        raise ValueError("min_history is too small for a four-factor regression.")
    if max_condition_number <= 1:
        raise ValueError("max_condition_number must exceed one.")
    if aligned.empty:
        raise ValueError("Cannot decompose an empty common-interval panel.")

    x_values = aligned.loc[:, FACTOR_IDS].to_numpy(dtype=np.float64)
    y_values = aligned["target_return"].to_numpy(dtype=np.float64)
    if not np.isfinite(x_values).all() or not np.isfinite(y_values).all():
        raise ValueError("Aligned common-interval panel contains non-finite values.")

    n = 0
    mean_x = np.zeros(len(FACTOR_IDS), dtype=np.float64)
    mean_y = 0.0
    centered_xx = np.zeros((len(FACTOR_IDS), len(FACTOR_IDS)), dtype=np.float64)
    centered_xy = np.zeros(len(FACTOR_IDS), dtype=np.float64)
    output = []

    for idx, (x, y) in enumerate(zip(x_values, y_values)):
        row = {
            "target_id": target_id,
            "decision_date": aligned.iloc[idx]["decision_date"],
            "interval_start_date": aligned.iloc[idx]["interval_start_date"],
            "interval_end_date": aligned.iloc[idx]["interval_end_date"],
            "target_return": float(y),
            "factor_component": np.nan,
            "residual_component": np.nan,
            "intercept": np.nan,
            "condition_number": np.nan,
            "training_observations": int(n),
            "status": "INSUFFICIENT_HISTORY",
        }
        for factor in FACTOR_IDS:
            row[f"beta_{factor}"] = np.nan

        if n >= min_history:
            std_x = np.sqrt(np.diag(centered_xx) / (n - 1))
            if not np.isfinite(std_x).all() or np.any(std_x <= 0):
                row["status"] = "RANK_DEFICIENT"
            else:
                corr = centered_xx / (
                    (n - 1) * np.outer(std_x, std_x)
                )
                corr = (corr + corr.T) * 0.5
                eigenvalues = np.linalg.eigvalsh(corr)
                max_eigenvalue = float(np.max(eigenvalues))
                min_eigenvalue = float(np.min(eigenvalues))
                if min_eigenvalue <= 0 or max_eigenvalue <= 0:
                    row["status"] = "RANK_DEFICIENT"
                else:
                    condition_number = float(np.sqrt(
                        max_eigenvalue / min_eigenvalue
                    ))
                    row["condition_number"] = condition_number
                    rank = int(np.linalg.matrix_rank(corr))
                    if rank < len(FACTOR_IDS):
                        row["status"] = "RANK_DEFICIENT"
                    elif condition_number > max_condition_number:
                        row["status"] = "CONDITION_NUMBER_EXCEEDED"
                    else:
                        standardized_xy = centered_xy / ((n - 1) * std_x)
                        try:
                            beta_standardized = np.linalg.solve(
                                corr, standardized_xy
                            )
                            beta = beta_standardized / std_x
                            intercept = float(mean_y - np.dot(mean_x, beta))
                            factor_component = float(np.dot(beta, x))
                            residual_component = float(y - factor_component)
                            if not (
                                np.isfinite(beta).all()
                                and np.isfinite(intercept)
                                and np.isfinite(factor_component)
                                and np.isfinite(residual_component)
                            ):
                                row["status"] = "NONFINITE_ESTIMATE"
                            else:
                                row["status"] = "OK"
                                row["intercept"] = intercept
                                row["factor_component"] = factor_component
                                row["residual_component"] = residual_component
                                for factor, coefficient in zip(FACTOR_IDS, beta):
                                    row[f"beta_{factor}"] = float(coefficient)
                        except np.linalg.LinAlgError:
                            row["status"] = "RANK_DEFICIENT"

        output.append(row)

        # The current observation enters the history only after its own estimate.
        n_next = n + 1
        delta_x = x - mean_x
        delta_y = y - mean_y
        mean_x_next = mean_x + delta_x / n_next
        mean_y_next = mean_y + delta_y / n_next
        centered_xx += np.outer(delta_x, x - mean_x_next)
        centered_xy += delta_x * (y - mean_y_next)
        mean_x = mean_x_next
        mean_y = float(mean_y_next)
        n = n_next

    return pd.DataFrame(output)
