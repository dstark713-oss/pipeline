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

# Stage-4 EDA-derived pool: H4-A own-series momentum_20 and
# linreg_slope_60; H3-B HAR-RV scales 1/5/22. Selection is fixed
# before OOS and matches the C9 feature count in every cell.
MATCHED_BASELINE_BY_CELL = {
    ("NASDAQ100_INDEX", "FACTOR", 5): ("MOMENTUM_20", "SLOPE_60", "LOG_RV22"),
    ("NASDAQ100_INDEX", "FACTOR", 20): ("MOMENTUM_20", "SLOPE_60", "LOG_RV22"),
    ("NASDAQ100_INDEX", "RESIDUAL", 5): ("MOMENTUM_20", "LOG_RV22"),
    ("NASDAQ100_INDEX", "RESIDUAL", 20): ("MOMENTUM_20", "LOG_RV22"),
    ("BTCUSDT_SPOT", "FACTOR", 5): ("MOMENTUM_20", "LOG_RV22"),
    ("BTCUSDT_SPOT", "FACTOR", 20): ("SLOPE_60", "LOG_RV22"),
    ("BTCUSDT_SPOT", "RESIDUAL", 5): ("SLOPE_60", "LOG_RV5", "LOG_RV22"),
    ("BTCUSDT_SPOT", "RESIDUAL", 20): ("SLOPE_60", "LOG_RV5", "LOG_RV22"),
}
BASELINE_FEATURE_COLUMNS = (
    "MOMENTUM_20", "SLOPE_60", "LOG_RV1", "LOG_RV5", "LOG_RV22",
)


def _log_rv(values: np.ndarray, window: int) -> float:
    x = np.asarray(values[-window:], dtype=np.float64)
    if len(x) != window:
        return float("nan")
    rv = float(np.mean(x * x))
    return float(np.log(rv)) if np.isfinite(rv) and rv > 0 else float("nan")


def _baseline_values(history: list[float]) -> dict[str, float]:
    values = np.asarray(history, dtype=np.float64)
    out = {name: float("nan") for name in BASELINE_FEATURE_COLUMNS}
    if len(values) >= 20:
        out["MOMENTUM_20"] = float(np.sum(values[-20:]))
    for window, name in ((1, "LOG_RV1"), (5, "LOG_RV5"), (22, "LOG_RV22")):
        if len(values) >= window:
            out[name] = _log_rv(values, window)
    if len(values) >= 59:
        # H4-A defines slope over 60 usable closes, i.e. 59 close-to-close returns.
        path = np.concatenate(([0.0], np.cumsum(values[-59:])))
        out["SLOPE_60"] = float(
            np.polyfit(np.arange(60, dtype=np.float64), path, 1)[0]
        )
    return out


def build_matched_baseline_features(components: pd.DataFrame) -> pd.DataFrame:
    """Build Stage-4 own-series features on raw target returns.

    H4-A families: 20-observation momentum and 60-close log-price slope.
    H3-B family: HAR-RV(1, 5, 22) scale coordinates, represented as log mean
    squared returns. The target return history is independent of the C9
    factor/residual estimates. Invalid raw target returns reset history.
    Rows are duplicated by stream only to pair with the stream-specific labels.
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
                reason = "OK" if len(history) >= 60 else "INSUFFICIENT_LOOKBACK"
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
