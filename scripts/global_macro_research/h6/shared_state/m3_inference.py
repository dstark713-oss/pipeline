from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS
from .eda_states_inference import newey_west_joint_test

HORIZONS = (5, 20)
M3_HYPOTHESIS_COUNT = 20
FACTOR_PREFIX = "m3__factor_"


def factor_columns(frame: pd.DataFrame) -> list[str]:
    return sorted(
        (column for column in frame.columns if column.startswith(FACTOR_PREFIX)),
        key=lambda value: int(value.rsplit("_", 1)[1]),
    )


def build_m3_confirmatory_tests(oos_frame: pd.DataFrame, train_baselines: dict) -> pd.DataFrame:
    """Emit the fixed 20 joint HAC tests of continuous factor scores."""
    required = {"fold_id", "decision_index"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"M3 OOS frame missing columns: {sorted(required - set(oos_frame.columns))}")
    columns = factor_columns(oos_frame)
    if not columns:
        raise ValueError("M3 OOS frame has no continuous factor coordinates")
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target = f"{iid}__H{horizon}"
            y_parts, x_parts, position_parts = [], [], []
            for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                baseline = train_baselines.get((str(fold_id), iid, horizon), np.nan)
                if not np.isfinite(baseline) or target not in group:
                    continue
                selected = group.copy()
                selected[target] = pd.to_numeric(selected[target], errors="coerce")
                selected = selected[selected[target].notna()].dropna(subset=columns)
                if selected.empty:
                    continue
                y_parts.append(selected[target].to_numpy(dtype=float) - float(baseline))
                x_parts.append(selected[columns].to_numpy(dtype=float))
                position_parts.append(selected["decision_index"].to_numpy(dtype=np.int64))
            if y_parts:
                y = np.concatenate(y_parts)
                x = np.concatenate(x_parts, axis=0)
                positions = np.concatenate(position_parts)
                order = np.argsort(positions, kind="mergesort")
                y, x, positions = y[order], x[order], positions[order]
                if len(np.unique(positions)) != len(positions):
                    raise ValueError("Duplicate OOS canonical positions within M3 hypothesis")
                result = newey_west_joint_test(y, x, positions, lag=horizon - 1)
            else:
                result = {
                    "status": "NO_OOS_OBSERVATIONS",
                    "p_value": 1.0,
                    "n_observations": 0,
                    "n_parameters": len(columns) + 1,
                    "degrees_of_freedom": len(columns),
                    "hac_lag": horizon - 1,
                }
            rows.append({
                "test_id": f"M3|{iid}|H{horizon}",
                "model": "M3",
                "instrument_id": iid,
                "horizon": horizon,
                "hypothesis_type": "JOINT_CONTINUOUS_FACTOR",
                "factor_coordinates": columns,
                **result,
            })
    result = pd.DataFrame(rows)
    if len(result) != M3_HYPOTHESIS_COUNT or result.test_id.duplicated().any():
        raise RuntimeError("M3 must emit exactly 20 unique confirmatory hypotheses")
    return result
