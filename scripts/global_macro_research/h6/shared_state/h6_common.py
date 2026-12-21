from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

from .data import TARGET_IDS


@dataclass(frozen=True)
class ExpandingFold:
    fold_id: str
    train_indices: np.ndarray
    test_indices: np.ndarray
    train_cutoff: str
    test_start: str
    test_end: str


def monthly_expanding_folds(decision_dates: Iterable[str]) -> list[ExpandingFold]:
    """Calendar-month expanding folds; behavior matches the closed M1 helper."""
    dates = pd.to_datetime(pd.Series(list(decision_dates)), errors="raise")
    if dates.empty:
        return []
    if dates.isna().any():
        raise ValueError("Decision dates contain NaT")
    normalized = dates.dt.normalize()
    if normalized.duplicated().any() or not normalized.is_monotonic_increasing:
        raise ValueError("Decision dates must be unique and strictly increasing")
    month_keys = normalized.dt.to_period("M")
    folds = []
    for period in month_keys.drop_duplicates():
        test_mask = month_keys == period
        test_indices = np.flatnonzero(test_mask.to_numpy())
        train_indices = np.flatnonzero((month_keys < period).to_numpy())
        if not len(train_indices) or not len(test_indices):
            continue
        train_dates, test_dates = normalized.iloc[train_indices], normalized.iloc[test_indices]
        folds.append(ExpandingFold(
            fold_id=str(period), train_indices=train_indices, test_indices=test_indices,
            train_cutoff=train_dates.max().date().isoformat(),
            test_start=test_dates.min().date().isoformat(),
            test_end=test_dates.max().date().isoformat(),
        ))
    return folds


def target_return(series, decision_date: str, horizon: int, source_time_ns: np.ndarray):
    """Existing H6 target contract: next H source observations strictly after 00:05 UTC."""
    decision = pd.Timestamp(f"{decision_date[:10]}T00:05:00Z")
    start = int(np.searchsorted(source_time_ns, decision.value, side="right"))
    stop = start + int(horizon)
    if start <= 0 or stop > len(series.changes):
        return np.nan, None
    selected = np.arange(start, stop, dtype=int)
    changes = np.asarray(series.changes, dtype=float)[selected]
    segments = np.asarray(series.segments)[selected[0] - 1:selected[-1] + 1]
    if (len(changes) != horizon or len(segments) != horizon + 1
            or not np.isfinite(changes).all() or not np.all(segments == segments[0])):
        return np.nan, None
    return float(np.sum(changes)), str(series.dates[selected[-1]])


def source_anchor_timestamps(inputs, decision_dates: np.ndarray) -> dict[str, np.ndarray]:
    anchors = {}
    decision_ns = pd.DatetimeIndex(pd.to_datetime(
        [f"{str(value)[:10]}T00:05:00Z" for value in decision_dates],
        utc=True, errors="raise")).as_unit("ns").asi8
    for iid in TARGET_IDS:
        source_times = pd.DatetimeIndex(pd.to_datetime(
            inputs.series[iid].source_times, utc=True, errors="coerce")).as_unit("ns")
        if source_times.isna().any() or not source_times.is_monotonic_increasing or source_times.has_duplicates:
            raise ValueError(f"Invalid source timestamp sequence for {iid}")
        positions = np.searchsorted(source_times.asi8, decision_ns, side="left") - 1
        values = np.full(len(decision_ns), None, dtype=object)
        valid = positions >= 0
        values[valid] = source_times[positions[valid]].astype(str)
        anchors[iid] = values
    return anchors


def select_profile_training_observations(frame: pd.DataFrame, instrument_id: str,
                                         horizon: int, first_oos_date: str) -> pd.DataFrame:
    """Target-end purge and latest-snapshot deduplication by instrument source close."""
    target_key = f"{instrument_id}__H{horizon}"
    end_key, anchor_key = f"{target_key}__end_date", f"{instrument_id}__source_anchor"
    required = {"decision_date", target_key, end_key, anchor_key}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Profile training frame is missing columns: {sorted(missing)}")
    selected = frame.copy()
    selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
    selected["decision_date"] = pd.to_datetime(selected["decision_date"], errors="raise")
    selected[end_key] = pd.to_datetime(selected[end_key], errors="coerce")
    selected = selected[
        selected[target_key].notna() & selected[end_key].notna()
        & (selected[end_key] < pd.Timestamp(first_oos_date))
        & selected[anchor_key].notna()
    ].copy()
    return selected.sort_values("decision_date").drop_duplicates(
        subset=[anchor_key], keep="last").reset_index(drop=True)


def build_future_targets(inputs) -> pd.DataFrame:
    rows = []
    source_times = {}
    for iid in TARGET_IDS:
        parsed = pd.DatetimeIndex(pd.to_datetime(
            inputs.series[iid].source_times, utc=True, errors="coerce")).as_unit("ns")
        if parsed.isna().any() or not parsed.is_monotonic_increasing or parsed.has_duplicates:
            raise ValueError(f"Invalid source timestamp sequence for {iid}")
        source_times[iid] = parsed.asi8
    for raw_date in inputs.decision_dates:
        date = str(raw_date)
        row = {"decision_date": date}
        for iid in TARGET_IDS:
            for horizon in (5, 20):
                value, end_date = target_return(inputs.series[iid], date, horizon, source_times[iid])
                key = f"{iid}__H{horizon}"
                row[key], row[f"{key}__end_date"] = value, end_date
        rows.append(row)
    return pd.DataFrame(rows)
