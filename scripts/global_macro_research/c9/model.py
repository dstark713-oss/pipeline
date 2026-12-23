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


def build_matched_baseline_features(
    components: pd.DataFrame,
    target_series: pd.DataFrame,
) -> pd.DataFrame:
    """Build Stage-2 own-return/risk features from the full PIT target series.

    Components supply only the exact C9 origin schedule and stream labels.
    Feature history comes from the original target series, including eligible
    target-only intervals (e.g. BTC weekends) excluded from the factor-common
    C9 sequence. At each origin, only target intervals with end_date strictly
    before decision_date are eligible. Invalid interval adjacency starts a
    new history segment; windows are never bridged across such a break.
    """
    origin_required = {
        "target_id", "decision_date", "interval_start_date", "interval_end_date",
    }
    series_required = {
        "target_id", "interval_start_date", "interval_end_date",
        "available_decision_date", "target_return",
    }
    missing_origins = sorted(origin_required - set(components.columns))
    missing_series = sorted(series_required - set(target_series.columns))
    if missing_origins or missing_series:
        raise ValueError(
            f"Missing baseline origin columns: {missing_origins}; "
            f"missing target-series columns: {missing_series}"
        )

    rows: list[dict] = []
    for target in sorted(components["target_id"].unique()):
        raw_series = target_series.loc[target_series["target_id"].eq(target)].copy()
        if raw_series.empty:
            raise ValueError(f"No full target return history for {target}.")
        raw_series["_start"] = pd.to_datetime(raw_series["interval_start_date"])
        raw_series["_end"] = pd.to_datetime(raw_series["interval_end_date"])
        raw_series["_return"] = pd.to_numeric(
            raw_series["target_return"], errors="coerce"
        )
        raw_series = raw_series.sort_values(
            ["_end", "_start"]
        ).reset_index(drop=True)
        if raw_series.duplicated(["_start", "_end"]).any() or raw_series.duplicated("_end").any():
            raise ValueError(f"Duplicate full target intervals for {target}.")
        returns = raw_series["_return"].to_numpy(dtype=np.float64)
        if not np.isfinite(returns).all():
            raise ValueError(f"Non-finite full target returns for {target}.")
        starts = raw_series["_start"].to_numpy(dtype="datetime64[ns]")
        ends = raw_series["_end"].to_numpy(dtype="datetime64[ns]")
        available_dates = pd.to_datetime(
            raw_series["available_decision_date"]
        ).to_numpy(dtype="datetime64[ns]")
        if (
            np.isnat(starts).any()
            or np.isnat(ends).any()
            or np.isnat(available_dates).any()
            or np.any(starts >= ends)
            or np.any(available_dates <= ends)
        ):
            raise ValueError(f"Invalid target interval/PIT availability chronology for {target}.")
        origins = components.loc[components["target_id"].eq(target)].copy()
        origins = origins.sort_values(
            ["interval_end_date", "interval_start_date", "decision_date"]
        )
        for row in origins.to_dict("records"):
            decision = np.datetime64(pd.Timestamp(row["decision_date"]))
            origin_end = np.datetime64(pd.Timestamp(row["interval_end_date"]))
            if not origin_end < decision:
                raise ValueError(f"Origin interval is not complete at decision date for {target}.")
            eligible = (ends < decision) & (available_dates <= decision)
            eligible_indices = np.flatnonzero(eligible)
            if len(eligible_indices):
                last = int(eligible_indices[-1])
                first = last
                while (
                    first > 0
                    and last - first < 239
                    and eligible[first - 1]
                    and starts[first] == ends[first - 1]
                ):
                    first -= 1
                history = returns[first:last + 1].tolist()
            else:
                history = []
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
