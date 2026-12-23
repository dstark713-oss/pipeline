from __future__ import annotations

import numpy as np
import pandas as pd

from .config import TARGET_IDS

FEATURE_VERSION = "C9_FEATURE_FREEZE_2026-12-23_V1"
STREAM_COLUMNS = {"FACTOR": "factor_component", "RESIDUAL": "residual_component"}
FEATURE_COLUMNS = (
    "MOM5", "MOM20", "MOM60", "TREND60", "RV_RATIO20_60",
    "BPV_RATIO20_120", "ROBUST_TREND60", "DOWNSIDE_L1_60",
)
FEATURES_BY_CELL = {
    ("NASDAQ100_INDEX", "FACTOR", 5): ("MOM5", "TREND60", "RV_RATIO20_60"),
    ("NASDAQ100_INDEX", "FACTOR", 20): ("MOM5", "TREND60", "RV_RATIO20_60"),
    ("NASDAQ100_INDEX", "RESIDUAL", 5): ("MOM20", "RV_RATIO20_60"),
    ("NASDAQ100_INDEX", "RESIDUAL", 20): ("MOM20", "RV_RATIO20_60"),
    ("BTCUSDT_SPOT", "FACTOR", 5): ("MOM20", "RV_RATIO20_60"),
    ("BTCUSDT_SPOT", "FACTOR", 20): ("MOM60", "RV_RATIO20_60"),
    ("BTCUSDT_SPOT", "RESIDUAL", 5): (
        "BPV_RATIO20_120", "ROBUST_TREND60", "DOWNSIDE_L1_60",
    ),
    ("BTCUSDT_SPOT", "RESIDUAL", 20): (
        "BPV_RATIO20_120", "ROBUST_TREND60", "DOWNSIDE_L1_60",
    ),
}


def _rv(values: np.ndarray, window: int) -> float:
    return float(np.mean(np.square(values[-window:])))


def _bpv(values: np.ndarray, window: int) -> float:
    x = np.asarray(values[-window:], dtype=np.float64)
    if len(x) != window or window < 2:
        return float("nan")
    return float((np.pi / 2.0) * (window / (window - 1.0))
                 * np.sum(np.abs(x[1:]) * np.abs(x[:-1])))


def _trend(values: np.ndarray, noise_variance: float, robust: bool = False) -> float:
    x = np.asarray(values[-60:], dtype=np.float64)
    if len(x) != 60 or not np.isfinite(noise_variance) or noise_variance <= 0:
        return float("nan")
    path = np.cumsum(x)
    slope = float(np.polyfit(np.arange(60, dtype=np.float64), path, 1)[0])
    endpoint_displacement = 59.0 * slope
    return float(endpoint_displacement / np.sqrt(noise_variance * 60.0))


def _calculate(values: np.ndarray, target: str, stream: str) -> dict[str, float]:
    out = {name: float("nan") for name in FEATURE_COLUMNS}
    if len(values) < 120:
        return out
    allowed = set(
        FEATURES_BY_CELL[(target, stream, 5)]
        + FEATURES_BY_CELL[(target, stream, 20)]
    )
    rv20, rv60, rv120 = _rv(values, 20), _rv(values, 60), _rv(values, 120)
    if rv20 > 0 and rv60 > 0:
        out["RV_RATIO20_60"] = float(np.log(rv20 / rv60))
    if rv120 > 0:
        for window, name in ((5, "MOM5"), (20, "MOM20"), (60, "MOM60")):
            if name in allowed:
                out[name] = float(np.sum(values[-window:]) / np.sqrt(rv120 * window))
        if "TREND60" in allowed:
            out["TREND60"] = _trend(values, rv120)
    if "BPV_RATIO20_120" in allowed:
        bpv20, bpv120 = _bpv(values, 20), _bpv(values, 120)
        if bpv20 > 0 and bpv120 > 0:
            out["BPV_RATIO20_120"] = float(np.log((bpv20 / 20.0) / (bpv120 / 120.0)))
        if bpv120 > 0:
            out["ROBUST_TREND60"] = _trend(values, bpv120 / 120.0, robust=True)
        downside_denominator = float(np.sum(np.abs(values[-60:])))
        if downside_denominator > 0:
            tail = values[-60:]
            out["DOWNSIDE_L1_60"] = float(
                np.sum(np.abs(tail) * (tail < 0)) / downside_denominator
            )
    return out


def build_feature_matrix(components: pd.DataFrame) -> pd.DataFrame:
    """Build only the owner-frozen C9 component feature vectors.

    Each origin includes its latest completed component interval. Any non-OK
    row or interval discontinuity resets the rolling history; windows are never
    shortened or bridged.
    """
    required = {
        "target_id", "decision_date", "interval_start_date", "interval_end_date",
        "status", *STREAM_COLUMNS.values(),
    }
    missing = sorted(required - set(components.columns))
    if missing:
        raise ValueError(f"Missing component columns: {missing}")
    rows: list[dict] = []
    for target in TARGET_IDS:
        target_frame = components.loc[components["target_id"].eq(target)].copy()
        if target_frame.empty:
            raise ValueError(f"No component rows for {target}.")
        target_frame["_end"] = pd.to_datetime(target_frame["interval_end_date"])
        target_frame["_start"] = pd.to_datetime(target_frame["interval_start_date"])
        target_frame = target_frame.sort_values(
            ["_end", "_start", "decision_date"]
        ).reset_index(drop=True)
        for stream, column in STREAM_COLUMNS.items():
            history: list[float] = []
            previous_end = None
            for row in target_frame.to_dict("records"):
                start = pd.Timestamp(row["interval_start_date"])
                end = pd.Timestamp(row["interval_end_date"])
                status = row["status"]
                value = float(row[column]) if pd.notna(row[column]) else float("nan")
                continuity_break = previous_end is not None and start != previous_end
                if status != "OK" or not np.isfinite(value):
                    history = []
                    previous_end = None
                    values = {name: float("nan") for name in FEATURE_COLUMNS}
                    reason = "COMPONENT_NOT_OK_OR_NONFINITE"
                else:
                    if continuity_break:
                        history = []
                    history.append(value)
                    values = _calculate(np.asarray(history, dtype=np.float64), target, stream)
                    previous_end = end
                    if continuity_break:
                        reason = "WARMUP_AFTER_CONTINUITY_BREAK"
                    elif len(history) < 120:
                        reason = "INSUFFICIENT_LOOKBACK"
                    else:
                        cell_features = set(
                            FEATURES_BY_CELL[(target, stream, 5)]
                            + FEATURES_BY_CELL[(target, stream, 20)]
                        )
                        reason = (
                            "OK" if all(np.isfinite(values[name]) for name in cell_features)
                            else "UNSUPPORTED_DENOMINATOR_OR_ESTIMATOR"
                        )
                item = {
                    "target_id": target, "stream": stream,
                    "decision_date": row["decision_date"],
                    "interval_start_date": row["interval_start_date"],
                    "interval_end_date": row["interval_end_date"],
                    "component_status": status,
                    "feature_history_n": len(history),
                    "feature_status": "OK" if reason == "OK" else "MISSING",
                    "feature_reason_code": reason,
                    **values,
                }
                rows.append(item)
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("Frozen feature construction produced no rows.")
    return result.sort_values(
        ["target_id", "stream", "interval_end_date", "decision_date"]
    ).reset_index(drop=True)
