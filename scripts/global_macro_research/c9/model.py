from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import RobustScaler

from .features import FEATURES_BY_CELL

MODEL_PARAMS = {
    "penalty": "l2",
    "C": 1.0,
    "solver": "lbfgs",
    "max_iter": 2000,
    "tol": 1e-6,
    "class_weight": None,
    "random_state": 29,
}
MIN_TRAIN_OBSERVATIONS = 756

# Stage 4 starts from the ten Stage 2 features. The matched C9 baseline
# uses the closest applicable own-return and risk-control coordinates:
# non-overlapping past-return blocks and sigma_60. Cross-security beta /
# residual features require a PIT leave-one-out constituent benchmark, which
# does not exist for these two standalone macro targets. PIT liquidity rank
# is likewise not defined for the target series. Those coordinates are not
# replaced with invented proxies.
MATCHED_BASELINE_BY_CELL = {
    ("NASDAQ100_INDEX", "FACTOR", 5): (
        "RET_BLOCK_0_5", "RET_BLOCK_20_60", "SIGMA_60",
    ),
    ("NASDAQ100_INDEX", "FACTOR", 20): (
        "RET_BLOCK_0_5", "RET_BLOCK_20_60", "SIGMA_60",
    ),
    ("NASDAQ100_INDEX", "RESIDUAL", 5): (
        "RET_BLOCK_0_20", "SIGMA_60",
    ),
    ("NASDAQ100_INDEX", "RESIDUAL", 20): (
        "RET_BLOCK_0_20", "SIGMA_60",
    ),
    ("BTCUSDT_SPOT", "FACTOR", 5): (
        "RET_BLOCK_0_20", "SIGMA_60",
    ),
    ("BTCUSDT_SPOT", "FACTOR", 20): (
        "RET_BLOCK_0_60", "SIGMA_60",
    ),
    ("BTCUSDT_SPOT", "RESIDUAL", 5): (
        "RET_BLOCK_0_60", "RET_BLOCK_60_120", "SIGMA_60",
    ),
    ("BTCUSDT_SPOT", "RESIDUAL", 20): (
        "RET_BLOCK_0_60", "RET_BLOCK_60_120", "SIGMA_60",
    ),
}
BASELINE_FEATURE_COLUMNS = (
    "RET_BLOCK_0_5", "RET_BLOCK_5_20", "RET_BLOCK_20_60",
    "RET_BLOCK_60_120", "RET_BLOCK_120_240",
    "RET_BLOCK_0_20", "RET_BLOCK_0_60", "SIGMA_60",
)


def _baseline_values(history: list[float]) -> dict[str, float]:
    values = np.asarray(history, dtype=np.float64)
    out = {name: float("nan") for name in BASELINE_FEATURE_COLUMNS}
    windows = (
        (0, 5, "RET_BLOCK_0_5"),
        (5, 20, "RET_BLOCK_5_20"),
        (20, 60, "RET_BLOCK_20_60"),
        (60, 120, "RET_BLOCK_60_120"),
        (120, 240, "RET_BLOCK_120_240"),
    )
    for start, end, name in windows:
        if len(values) >= end:
            left = len(values) - end
            right = len(values) - start if start else len(values)
            out[name] = float(np.sum(values[left:right]))
    if len(values) >= 20:
        out["RET_BLOCK_0_20"] = float(np.sum(values[-20:]))
    if len(values) >= 60:
        out["RET_BLOCK_0_60"] = float(np.sum(values[-60:]))
        out["SIGMA_60"] = float(np.sqrt(np.sum(np.square(values[-60:]))))
    return out


def build_matched_baseline_features(components: pd.DataFrame) -> pd.DataFrame:
    """Build Stage-2 own-return and risk-control features on raw target returns.

    Stage 4's ten-feature pool contains five non-overlapping past-return
    blocks, cross-security beta/residual blocks, sigma_60 and PIT liquidity
    rank. For standalone index/BTC targets, the LOO constituent benchmark and
    cross-sectional PIT liquidity rank are not defined. The matched baseline
    therefore uses only the closest applicable own-return blocks and sigma_60.
    Raw target returns are independent of C9 FACTOR/RESIDUAL estimates.
    """
    required = {
        "target_id", "decision_date", "interval_start_date",
        "interval_end_date", "target_return",
    }
    missing = sorted(required - set(components.columns))
    if missing:
        raise ValueError(f"Missing baseline input columns: {missing}")

    rows: list[dict] = []
    for target, frame in components.groupby("target_id", sort=True):
        frame = frame.copy()
        frame["_end"] = pd.to_datetime(frame["interval_end_date"])
        frame["_start"] = pd.to_datetime(frame["interval_start_date"])
        frame = frame.sort_values(
            ["_end", "_start", "decision_date"]
        ).reset_index(drop=True)
        history: list[float] = []
        for row in frame.to_dict("records"):
            raw = pd.to_numeric(pd.Series([row["target_return"]]), errors="coerce").iloc[0]
            value = float(raw) if pd.notna(raw) else float("nan")
            if not np.isfinite(value):
                history = []
                vals = {name: float("nan") for name in BASELINE_FEATURE_COLUMNS}
                reason = "TARGET_RETURN_NOT_FINITE"
            else:
                history.append(value)
                vals = _baseline_values(history)
                reason = "OK" if len(history) >= 120 else "INSUFFICIENT_LOOKBACK"
            for stream in ("FACTOR", "RESIDUAL"):
                rows.append({
                    "target_id": target,
                    "stream": stream,
                    "decision_date": row["decision_date"],
                    "interval_start_date": row["interval_start_date"],
                    "interval_end_date": row["interval_end_date"],
                    "baseline_history_n": len(history),
                    "baseline_status": "OK" if reason == "OK" else "MISSING",
                    "baseline_reason_code": reason,
                    **vals,
                })
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("Matched baseline feature construction produced no rows.")
    return result.sort_values(
        ["target_id", "stream", "interval_end_date", "decision_date"]
    ).reset_index(drop=True)


def fit_predict_probability(
    train_x: np.ndarray,
    train_y: np.ndarray,
    test_x: np.ndarray,
) -> tuple[np.ndarray, bool, str]:
    """Fit fixed LR with train-only RobustScaler and return P(y=1)."""
    x_train = np.asarray(train_x, dtype=np.float64)
    y_train = np.asarray(train_y, dtype=np.int64)
    x_test = np.asarray(test_x, dtype=np.float64)
    if x_train.ndim != 2 or x_test.ndim != 2:
        raise ValueError("Model inputs must be two-dimensional.")
    if x_train.shape[1] != x_test.shape[1]:
        raise ValueError("Train/test feature counts differ.")
    if len(x_train) < MIN_TRAIN_OBSERVATIONS:
        raise ValueError("Training support is below the frozen minimum.")
    if not np.isfinite(x_train).all() or not np.isfinite(x_test).all():
        raise ValueError("Model inputs contain non-finite values.")
    if set(np.unique(y_train)) != {0, 1}:
        raise ValueError("Training fold must contain both label classes.")

    scaler = RobustScaler(with_centering=True, with_scaling=True, quantile_range=(25.0, 75.0))
    x_train_scaled = scaler.fit_transform(x_train)
    x_test_scaled = scaler.transform(x_test)
    model = LogisticRegression(**MODEL_PARAMS)
    warning_messages: list[str] = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(x_train_scaled, y_train)
    warning_messages.extend(str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning))
    converged = not warning_messages and int(np.max(model.n_iter_)) < MODEL_PARAMS["max_iter"]
    probabilities = model.predict_proba(x_test_scaled)[:, list(model.classes_).index(1)]
    probabilities = np.clip(probabilities, 1e-15, 1.0 - 1e-15)
    return probabilities, bool(converged), " | ".join(warning_messages)
