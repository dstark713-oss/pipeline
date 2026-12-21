from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .coordinates import BLOCKS, _series_anchor
from .data import PanelInputs

PAIR_BLOCKS = {
    "US_EQUITIES": ("SP500_INDEX", "NASDAQ100_INDEX"),
    "CRYPTO": ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
}
BLOCK_ORDER = tuple(BLOCKS)
TARGET_ORDER = tuple(dict.fromkeys(iid for members in BLOCKS.values() for iid in members))
FEATURE_COLUMNS = tuple(
    name
    for block in BLOCK_ORDER
    for name in (f"{block}__risk_adjusted_drift_20", f"{block}__volatility_level_63")
) + tuple(
    f"{pair}__{kind}_divergence"
    for pair in PAIR_BLOCKS
    for kind in ("risk_adjusted_drift_20", "volatility_level_63")
) + ("common_vol_expansion", "system_downside_share")


@dataclass(frozen=True)
class M1BScaler:
    log_rv63_medians: dict[str, float]
    feature_medians: dict[str, float]
    feature_iqrs: dict[str, float]
    valid: dict[str, bool]


def _rolling_metrics(
    changes: np.ndarray, segments: np.ndarray, end_index: int
) -> tuple[float, float, float, float]:
    """Return drift20, log(RV63), RV20/RV63, and downside share; segment-safe."""
    start = end_index - 62
    if start < 1 or end_index >= len(changes):
        return (np.nan,) * 4
    window = changes[start : end_index + 1]
    segment_window = segments[start - 1 : end_index + 1]
    if len(window) != 63 or not np.isfinite(window).all():
        return (np.nan,) * 4
    if len(segment_window) != 64 or not np.all(segment_window == segment_window[0]):
        return (np.nan,) * 4

    squared = float(np.dot(window, window))
    if not np.isfinite(squared) or squared <= 0.0:
        return (np.nan,) * 4
    rv63 = float(np.sqrt(squared))
    last20 = window[-20:]
    rv20_squared = float(np.dot(last20, last20))
    drift20 = float(np.sum(last20) / rv63)
    log_rv63 = float(np.log(rv63))
    expansion = float(np.sqrt((rv20_squared / 20.0) / (squared / 63.0)))
    downside = float(np.dot(window[window < 0.0], window[window < 0.0]) / squared)
    return drift20, log_rv63, expansion, downside


def build_m1b_raw_features(inputs: PanelInputs) -> pd.DataFrame:
    """Build raw PIT metrics. No macro markers, scaling, or full-sample fitting."""
    rows: list[dict] = []
    for raw_day in inputs.decision_dates:
        decision_date = str(raw_day)
        row: dict[str, object] = {"decision_date": decision_date}
        for iid in TARGET_ORDER:
            index, _, freshness, _ = _series_anchor(inputs, iid, decision_date)
            if index is None:
                metrics = (np.nan,) * 4
            else:
                series = inputs.series[iid]
                metrics = _rolling_metrics(series.changes, series.segments, index)
            drift, log_rv, expansion, downside = metrics
            row[f"__drift20__{iid}"] = drift
            row[f"__log_rv63__{iid}"] = log_rv
            row[f"__rv_expansion__{iid}"] = expansion
            row[f"__downside_share__{iid}"] = downside
            row[f"__freshness__{iid}"] = freshness

        rows.append(row)

    frame = pd.DataFrame(rows)
    if frame["decision_date"].duplicated().any() or not frame["decision_date"].is_monotonic_increasing:
        raise RuntimeError("Canonical decision dates must be unique and strictly increasing")
    return frame


def _build_unscaled_m1b_features(
    frame: pd.DataFrame, log_rv63_medians: dict[str, float],
    log_rv63_valid: dict[str, bool],
) -> pd.DataFrame:
    out = pd.DataFrame(index=frame.index)
    centered_vol: dict[str, np.ndarray] = {}
    drift: dict[str, np.ndarray] = {}
    expansion: dict[str, np.ndarray] = {}
    downside: dict[str, np.ndarray] = {}

    for iid in TARGET_ORDER:
        drift[iid] = frame[f"__drift20__{iid}"].to_numpy(dtype=float)
        raw_vol = frame[f"__log_rv63__{iid}"].to_numpy(dtype=float)
        centered_vol[iid] = (
            raw_vol - log_rv63_medians[iid]
            if log_rv63_valid.get(iid, False) else np.full(len(frame), np.nan)
        )
        expansion[iid] = frame[f"__rv_expansion__{iid}"].to_numpy(dtype=float)
        downside[iid] = frame[f"__downside_share__{iid}"].to_numpy(dtype=float)

    block_drift: dict[str, np.ndarray] = {}
    block_vol: dict[str, np.ndarray] = {}
    block_expansion: dict[str, np.ndarray] = {}
    block_downside: dict[str, np.ndarray] = {}

    for block, members in BLOCKS.items():
        block_drift[block] = np.mean(np.column_stack([drift[i] for i in members]), axis=1)
        block_vol[block] = np.mean(np.column_stack([centered_vol[i] for i in members]), axis=1)
        block_expansion[block] = np.mean(np.column_stack([expansion[i] for i in members]), axis=1)
        block_downside[block] = np.mean(np.column_stack([downside[i] for i in members]), axis=1)
        out[f"{block}__risk_adjusted_drift_20"] = block_drift[block]
        out[f"{block}__volatility_level_63"] = block_vol[block]

    for pair, members in PAIR_BLOCKS.items():
        first, second = members
        out[f"{pair}__risk_adjusted_drift_20_divergence"] = drift[first] - drift[second]
        out[f"{pair}__volatility_level_63_divergence"] = centered_vol[first] - centered_vol[second]

    out["common_vol_expansion"] = np.median(
        np.column_stack([block_expansion[b] for b in BLOCK_ORDER]), axis=1
    )
    out["system_downside_share"] = np.median(
        np.column_stack([block_downside[b] for b in BLOCK_ORDER]), axis=1
    )
    return out.loc[:, FEATURE_COLUMNS]


def fit_m1b_scaler(train_frame: pd.DataFrame) -> M1BScaler:
    """Fit log-RV references and robust feature scaling on train rows only."""
    log_medians: dict[str, float] = {}
    log_valid: dict[str, bool] = {}
    for iid in TARGET_ORDER:
        values = train_frame[f"__log_rv63__{iid}"].to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        log_medians[iid] = float(np.median(values)) if len(values) else np.nan
        log_valid[iid] = bool(len(values) and np.isfinite(log_medians[iid]))

    unscaled = _build_unscaled_m1b_features(train_frame, log_medians, log_valid)
    feature_medians: dict[str, float] = {}
    feature_iqrs: dict[str, float] = {}
    feature_valid: dict[str, bool] = {}
    for name in FEATURE_COLUMNS:
        values = unscaled[name].to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        if not len(values):
            feature_medians[name], feature_iqrs[name], feature_valid[name] = np.nan, np.nan, False
            continue
        q25, median, q75 = np.quantile(values, [0.25, 0.50, 0.75])
        iqr = float(q75 - q25)
        feature_medians[name], feature_iqrs[name] = float(median), iqr
        feature_valid[name] = bool(np.isfinite(iqr) and iqr > 0.0)
    return M1BScaler(log_medians, feature_medians, feature_iqrs, feature_valid)


def transform_m1b_features(frame: pd.DataFrame, scaler: M1BScaler) -> pd.DataFrame:
    """Create the fixed 22-column M1-B vector using frozen train-only references."""
    out = _build_unscaled_m1b_features(
        frame, scaler.log_rv63_medians,
        {iid: bool(np.isfinite(value)) for iid, value in scaler.log_rv63_medians.items()},
    )
    scaled = pd.DataFrame(index=frame.index)
    for name in FEATURE_COLUMNS:
        if scaler.valid.get(name, False):
            scaled[name] = (
                out[name].to_numpy(dtype=float) - scaler.feature_medians[name]
            ) / scaler.feature_iqrs[name]
        else:
            scaled[name] = np.nan
    values = scaled.to_numpy(dtype=float)
    scaled["complete_model_input"] = np.isfinite(values).all(axis=1)
    return scaled
