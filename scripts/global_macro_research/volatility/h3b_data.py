from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .data import ASSET_IDS, HORIZONS, InstrumentSeries, load_decision_dates, load_processed

EPSILON = 1e-12
HAR_WINDOWS = (1, 5, 22)
ACCEPTED_TARGET_STATUSES = {"OK", "VENDOR_CONTINUOUS_ASSUMPTION"}


def _rv(returns: np.ndarray, end: int, window: int) -> float:
    start = end - window + 1
    if start < 1:
        return np.nan
    values = returns[start : end + 1]
    if len(values) != window or not np.isfinite(values).all():
        return np.nan
    return float(np.dot(values, values))


def build_h3b_panel(
    series: dict[str, InstrumentSeries], decision_dates: np.ndarray
) -> pd.DataFrame:
    """Build PIT HAR inputs and cumulative future-RV targets from close paths."""
    records: list[dict] = []
    for iid in ASSET_IDS:
        s = series[iid]
        for decision_date in decision_dates:
            prior = int(np.searchsorted(s.dates, decision_date, side="left") - 1)
            future = int(np.searchsorted(s.dates, decision_date, side="left"))
            row = {
                "decision_date": pd.Timestamp(decision_date),
                "instrument_id": iid,
                "feature_status": "OK",
                "source_close_date": pd.NaT,
            }
            # HAR predictors plus horizon-matched RV used only for PIT state diagnostics.
            for window in sorted(set(HAR_WINDOWS) | {20}):
                row[f"rv_past_{window}"] = np.nan
            for horizon in HORIZONS:
                row[f"rv_future_{horizon}"] = np.nan
                row[f"target_status_h{horizon}"] = "NO_PRIOR_ANCHOR"
                row[f"target_start_close_date_h{horizon}"] = pd.NaT
                row[f"target_end_close_date_h{horizon}"] = pd.NaT

            if prior < 0:
                row["feature_status"] = "NO_PRIOR_CLOSE"
                records.append(row)
                continue

            row["source_close_date"] = pd.Timestamp(s.dates[prior])
            for window in sorted(set(HAR_WINDOWS) | {20}):
                row[f"rv_past_{window}"] = _rv(s.returns, prior, window)
            if not all(np.isfinite(row[f"rv_past_{w}"]) for w in HAR_WINDOWS):
                row["feature_status"] = "INSUFFICIENT_OR_BROKEN_22_RETURN_HISTORY"

            for horizon in HORIZONS:
                end = future + horizon - 1
                if future >= len(s.dates) or end >= len(s.dates):
                    row[f"target_status_h{horizon}"] = "NO_FUTURE_HORIZON"
                    continue
                future_returns = s.returns[future : future + horizon]
                if len(future_returns) != horizon or not np.isfinite(future_returns).all():
                    row[f"target_status_h{horizon}"] = "CONTINUITY_BREAK_OR_INVALID_RETURN"
                    continue
                if s.segments[prior] != s.segments[end]:
                    row[f"target_status_h{horizon}"] = "CONTINUITY_BREAK"
                    continue
                row[f"rv_future_{horizon}"] = float(np.dot(future_returns, future_returns))
                row[f"target_status_h{horizon}"] = (
                    "VENDOR_CONTINUOUS_ASSUMPTION"
                    if iid in {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}
                    else "OK"
                )
                row[f"target_start_close_date_h{horizon}"] = pd.Timestamp(s.dates[prior])
                row[f"target_end_close_date_h{horizon}"] = pd.Timestamp(s.dates[end])
            records.append(row)

    panel = pd.DataFrame.from_records(records)
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    for horizon in HORIZONS:
        for column in (f"target_start_close_date_h{horizon}", f"target_end_close_date_h{horizon}"):
            panel[column] = pd.to_datetime(panel[column])
    panel = panel.sort_values(["instrument_id", "decision_date"])
    panel = panel.drop_duplicates(
        subset=["instrument_id", "source_close_date"], keep="first"
    ).reset_index(drop=True)
    return panel


def load_h3b_inputs(
    input_db: Path, decision_panel_db: Path
) -> tuple[dict, dict[str, InstrumentSeries], np.ndarray, pd.DataFrame]:
    metadata, series, _ = load_processed(input_db)
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    panel = build_h3b_panel(series, decision_dates)
    return metadata, series, decision_dates, panel
