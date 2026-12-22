from __future__ import annotations

import numpy as np
import pandas as pd

from .coordinates import _series_anchor
from .data import TARGET_IDS, PanelInputs

TAIL_WINDOW = 63
PERSISTENCE_WINDOW = 126
ACF_LAGS = (1, 2, 3, 4, 5)
MIN_VALID_LAG_PAIRS = 100
DESCRIPTOR_VERSION = "eda_states_descriptors_v1"


def linear_q90_abs(values: np.ndarray) -> float:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) != TAIL_WINDOW or not np.isfinite(x).all():
        raise ValueError("Q90 requires exactly 63 finite observations")
    return float(np.quantile(np.abs(x), 0.90, method="linear"))


def biased_abs_return_acf_mean(values: np.ndarray) -> float:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) != PERSISTENCE_WINDOW or not np.isfinite(x).all():
        raise ValueError("ACF persistence requires exactly 126 finite observations")
    x = np.abs(x)
    centered = x - float(np.mean(x))
    denominator = float(np.dot(centered, centered))
    if not np.isfinite(denominator) or denominator <= 0.0:
        return float("nan")
    acf = []
    for lag in ACF_LAGS:
        pairs = len(x) - lag
        if pairs < MIN_VALID_LAG_PAIRS:
            return float("nan")
        value = float(np.dot(centered[lag:], centered[:-lag]) / denominator)
        if not np.isfinite(value):
            return float("nan")
        acf.append(value)
    return float(np.mean(acf))


def _trailing_returns(series, end_index: int, window: int) -> tuple[np.ndarray | None, str]:
    start = end_index - window + 1
    if start < 1 or end_index >= len(series.changes):
        return None, "INSUFFICIENT_HISTORY"
    values = np.asarray(series.changes[start:end_index + 1], dtype=float)
    if len(values) != window:
        return None, "INSUFFICIENT_HISTORY"
    segments = np.asarray(series.segments[start - 1:end_index + 1])
    if len(segments) != window + 1 or not np.all(segments == segments[0]):
        return None, "CONTINUITY_BREAK"
    if not np.isfinite(values).all():
        return None, "INVALID_OR_MISSING_CHANGE"
    return values, "OK"


def build_eda_state_descriptors(inputs: PanelInputs, progress_callback=None) -> pd.DataFrame:
    """Build the immutable canonical-grid raw descriptor panel with PIT provenance."""
    rows = []
    total = len(inputs.decision_dates)
    report_every = max(1, total // 100)
    for position, raw_day in enumerate(inputs.decision_dates, start=1):
        decision_date = str(raw_day)
        row = {"decision_date": decision_date}
        for iid in TARGET_IDS:
            index, feature, freshness, age = _series_anchor(inputs, iid, decision_date)
            row[f"{iid}__freshness"] = freshness
            row[f"{iid}__age_days"] = age
            row[f"{iid}__source_observation_date"] = feature.get("source_observation_date")
            row[f"{iid}__pit_eligibility"] = feature.get("pit_eligibility")
            row[f"{iid}__source_anchor"] = None
            row[f"{iid}__continuity_segment"] = None
            row[f"{iid}__tail_scale_63"] = np.nan
            row[f"{iid}__tail_status"] = freshness if index is None else "UNAVAILABLE"
            row[f"{iid}__abs_return_persistence_126"] = np.nan
            row[f"{iid}__persistence_status"] = freshness if index is None else "UNAVAILABLE"
            if index is None:
                continue
            series = inputs.series[iid]
            row[f"{iid}__source_anchor"] = str(series.source_times[index])
            row[f"{iid}__continuity_segment"] = int(series.segments[index])
            tail, tail_status = _trailing_returns(series, index, TAIL_WINDOW)
            if tail is not None:
                row[f"{iid}__tail_scale_63"] = linear_q90_abs(tail)
            row[f"{iid}__tail_status"] = tail_status
            persistence, persistence_status = _trailing_returns(series, index, PERSISTENCE_WINDOW)
            if persistence is not None:
                value = biased_abs_return_acf_mean(persistence)
                if np.isfinite(value):
                    row[f"{iid}__abs_return_persistence_126"] = value
                    persistence_status = "OK"
                else:
                    persistence_status = "ZERO_OR_NONFINITE_ACF_DENOMINATOR"
            row[f"{iid}__persistence_status"] = persistence_status
            row[f"{iid}__descriptor_available"] = bool(
                np.isfinite(row[f"{iid}__tail_scale_63"])
                and np.isfinite(row[f"{iid}__abs_return_persistence_126"])
            )
        rows.append(row)
        if progress_callback is not None and (position == 1 or position % report_every == 0 or position == total):
            progress_callback(position, total)
    frame = pd.DataFrame(rows)
    if frame["decision_date"].duplicated().any() or not frame["decision_date"].is_monotonic_increasing:
        raise RuntimeError("Canonical decision grid must be unique and increasing")
    frame.attrs["descriptor_version"] = DESCRIPTOR_VERSION
    return frame
