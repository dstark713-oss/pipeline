from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .availability import assess_freshness
from .data import (
    CRYPTO_IDS, MACRO_IDS, TARGET_IDS, VENDOR_CONTINUOUS_IDS,
    InstrumentSeries, PanelInputs,
)

WINDOWS = (1, 5, 20, 60)
MACRO_WINDOWS = (5, 20)
BLOCKS = {
    "US_EQUITIES": ("SP500_INDEX", "NASDAQ100_INDEX"),
    "IMOEX": ("IMOEX",),
    "CRYPTO": ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
    "CNY_RUB": ("CNYRUB_TOM",),
    "RGBI": ("RGBI",),
    "BRENT": ("BRENT_FUT_YAHOO",),
    "GOLD": ("GOLD_FUT_YAHOO",),
    "COPPER": ("COPPER_FUT_YAHOO",),
}
MACRO_FEATURES = tuple(
    [f"{iid}__h{window}" for iid in MACRO_IDS for window in MACRO_WINDOWS]
    + ["US10Y_US5Y_SLOPE__level", "US10Y_US5Y_SLOPE__h5", "US10Y_US5Y_SLOPE__h20"]
)


@dataclass(frozen=True)
class RobustScaler:
    medians: dict[str, float]
    iqrs: dict[str, float]
    valid: dict[str, bool]


def _window_change_status(
    series: InstrumentSeries, end_index: int, window: int
) -> tuple[float, str]:
    """Sum trailing observed changes and retain an explicit exclusion reason."""
    start = end_index - window + 1
    if start < 1 or end_index >= len(series.changes):
        return np.nan, "INSUFFICIENT_HISTORY"
    values = series.changes[start : end_index + 1]
    if len(values) != window:
        return np.nan, "INSUFFICIENT_HISTORY"
    if not np.all(series.segments[start - 1 : end_index + 1] == series.segments[start - 1]):
        return np.nan, "CONTINUITY_BREAK"
    if not np.isfinite(values).all():
        return np.nan, "INVALID_OR_MISSING_CHANGE"
    return float(np.sum(values)), "OK"


def _window_change(series: InstrumentSeries, end_index: int, window: int) -> float:
    return _window_change_status(series, end_index, window)[0]


def _series_anchor(
    inputs: PanelInputs, instrument_id: str, decision_date: str
) -> tuple[int | None, dict, str, int | None]:
    feature = inputs.feature_rows[(decision_date, instrument_id)]
    source_date = feature.get("source_observation_date")
    freshness, age = assess_freshness(
        instrument_id, decision_date, source_date, inputs.calendar_states
    )
    if freshness not in {"FRESH", "CALENDAR_CLOSED"}:
        return None, feature, freshness, age
    series = inputs.series[instrument_id]
    index = int(np.searchsorted(series.dates, np.datetime64(source_date), side="left"))
    if index >= len(series.dates) or str(series.dates[index]) != str(source_date):
        raise RuntimeError(
            f"PIT anchor date not found in processed series: {instrument_id} {source_date}"
        )
    panel_close = feature.get("feature_close")
    if panel_close is None or not np.isclose(
        float(panel_close), float(series.closes[index]), rtol=1e-10, atol=1e-12
    ):
        raise RuntimeError(
            f"Canonical PIT close differs from processed source: {instrument_id} "
            f"{decision_date} ({panel_close} != {series.closes[index]})"
        )
    return index, feature, freshness, age


def _slope_coordinates(
    inputs: PanelInputs, decision_date: str
) -> tuple[float, float, float, str]:
    ten_idx, _, ten_fresh, _ = _series_anchor(inputs, "US10Y", decision_date)
    five_idx, _, five_fresh, _ = _series_anchor(inputs, "US5Y", decision_date)
    if ten_idx is None or five_idx is None:
        return np.nan, np.nan, np.nan, "FRESHNESS_UNVERIFIED"
    ten = inputs.series["US10Y"]
    five = inputs.series["US5Y"]
    common_dates, ten_positions, five_positions = np.intersect1d(
        ten.dates, five.dates, assume_unique=True, return_indices=True
    )
    if not len(common_dates):
        return np.nan, np.nan, np.nan, "NO_COMMON_SLOPE_HISTORY"

    # Use the latest paired observation no later than either PIT anchor.
    # The full source arrays may extend beyond this decision date.
    ten_anchor_date = ten.dates[ten_idx]
    five_anchor_date = five.dates[five_idx]
    pit_cutoff = min(ten_anchor_date, five_anchor_date)
    eligible = common_dates <= pit_cutoff
    if not eligible.any():
        return np.nan, np.nan, np.nan, "NO_COMMON_PIT_SLOPE_HISTORY"
    end = int(np.flatnonzero(eligible)[-1])
    common_date = str(common_dates[end])
    ten_freshness, _ = assess_freshness(
        "US10Y", decision_date, common_date, inputs.calendar_states
    )
    five_freshness, _ = assess_freshness(
        "US5Y", decision_date, common_date, inputs.calendar_states
    )
    if ten_freshness not in {"FRESH", "CALENDAR_CLOSED"} or five_freshness not in {
        "FRESH", "CALENDAR_CLOSED"
    }:
        return np.nan, np.nan, np.nan, "SLOPE_PIT_FRESHNESS_UNVERIFIED"

    ten_positions = ten_positions[: end + 1]
    five_positions = five_positions[: end + 1]
    common_dates = common_dates[: end + 1]
    slope = (ten.closes[ten_positions] - five.closes[five_positions]) * 10.0
    ten_seg = ten.segments[ten_positions]
    five_seg = five.segments[five_positions]
    end = len(slope) - 1
    level = float(slope[end])
    changes = []
    for window in (5, 20):
        start = end - window
        if start < 0:
            changes.append(np.nan)
            continue
        same_ten = np.all(ten_seg[start : end + 1] == ten_seg[start])
        same_five = np.all(five_seg[start : end + 1] == five_seg[start])
        if not (same_ten and same_five):
            changes.append(np.nan)
        else:
            changes.append(float(slope[end] - slope[start]))
    return level, changes[0], changes[1], "OK"


def build_raw_coordinate_panel(inputs: PanelInputs) -> pd.DataFrame:
    """Build raw PIT coordinates; train-only scaling is deliberately not fit here."""
    rows: list[dict] = []
    for raw_day in inputs.decision_dates:
        decision_date = str(raw_day)
        row: dict[str, object] = {"decision_date": decision_date}
        for iid in TARGET_IDS + MACRO_IDS:
            index, feature, freshness, age = _series_anchor(inputs, iid, decision_date)
            row[f"{iid}__freshness"] = freshness
            row[f"{iid}__age_days"] = age
            row[f"{iid}__source_observation_date"] = feature.get("source_observation_date")
            row[f"{iid}__source_candle_time"] = None
            row[f"{iid}__continuity_segment"] = None
            row[f"{iid}__pit_eligibility"] = feature.get("pit_eligibility")
            row[f"{iid}__vendor_assumption"] = iid in VENDOR_CONTINUOUS_IDS
            if index is None:
                for window in WINDOWS:
                    row[f"{iid}__h{window}"] = np.nan
                    row[f"{iid}__h{window}__status"] = freshness
                continue
            series = inputs.series[iid]
            row[f"{iid}__source_candle_time"] = str(series.source_times[index])
            row[f"{iid}__continuity_segment"] = int(series.segments[index])
            for window in WINDOWS:
                value, status = _window_change_status(series, index, window)
                row[f"{iid}__h{window}"] = value
                row[f"{iid}__h{window}__status"] = status

            if iid in CRYPTO_IDS:
                weekend_status = feature.get("crypto_weekend_status")
                weekend_value = feature.get("crypto_weekend_return")
                if weekend_status == "OK" and weekend_value is not None:
                    value = float(weekend_value)
                    row[f"{iid}__weekend_log_return"] = (
                        float(np.log1p(value)) if value > -1.0 else np.nan
                    )
                else:
                    row[f"{iid}__weekend_log_return"] = np.nan

        slope_level, slope5, slope20, slope_status = _slope_coordinates(inputs, decision_date)
        row["US10Y_US5Y_SLOPE__level"] = slope_level
        row["US10Y_US5Y_SLOPE__h5"] = slope5
        row["US10Y_US5Y_SLOPE__h20"] = slope20
        row["US10Y_US5Y_SLOPE__status"] = slope_status
        rows.append(row)

    frame = pd.DataFrame(rows)
    if frame["decision_date"].duplicated().any() or not frame["decision_date"].is_monotonic_increasing:
        raise RuntimeError("Canonical decision dates must be unique and strictly increasing")
    return frame


def fit_robust_scaler(train_frame: pd.DataFrame) -> RobustScaler:
    """Fit median/IQR only on supplied training rows; zero IQR is invalid."""
    feature_names = [
        f"{iid}__h{window}" for iid in TARGET_IDS for window in WINDOWS
    ] + list(MACRO_FEATURES)
    medians: dict[str, float] = {}
    iqrs: dict[str, float] = {}
    valid: dict[str, bool] = {}
    for name in feature_names:
        values = train_frame[name].to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        if not len(values):
            medians[name], iqrs[name], valid[name] = np.nan, np.nan, False
            continue
        q25, median, q75 = np.quantile(values, [0.25, 0.50, 0.75])
        iqr = float(q75 - q25)
        medians[name], iqrs[name] = float(median), iqr
        valid[name] = bool(np.isfinite(iqr) and iqr > 0.0)
    return RobustScaler(medians, iqrs, valid)


def transform_block_coordinates(
    frame: pd.DataFrame, scaler: RobustScaler
) -> pd.DataFrame:
    """Apply frozen train-only scaling and create equal-weight block coordinates."""
    out = pd.DataFrame(index=frame.index)
    for iid in TARGET_IDS:
        for window in WINDOWS:
            name = f"{iid}__h{window}"
            z_name = f"z__{name}"
            if scaler.valid.get(name, False):
                out[z_name] = (
                    frame[name].to_numpy(dtype=float) - scaler.medians[name]
                ) / scaler.iqrs[name]
            else:
                out[z_name] = np.nan

    for name in MACRO_FEATURES:
        z_name = f"z__{name}"
        if scaler.valid.get(name, False):
            out[z_name] = (
                frame[name].to_numpy(dtype=float) - scaler.medians[name]
            ) / scaler.iqrs[name]
        else:
            out[z_name] = np.nan

    for window in WINDOWS:
        block_columns = []
        for block_name, members in BLOCKS.items():
            z_values = np.column_stack([
                out[f"z__{iid}__h{window}"].to_numpy(dtype=float)
                for iid in members
            ])
            if len(members) == 1:
                block_values = z_values[:, 0]
            else:
                block_values = np.mean(z_values, axis=1)
                signed = z_values[:, 0] - z_values[:, 1]
                out[f"pair__{block_name}__signed_spread__h{window}"] = signed
                out[f"pair__{block_name}__absolute_spread__h{window}"] = np.abs(signed)
            out[f"block__{block_name}__h{window}"] = block_values
            block_columns.append(f"block__{block_name}__h{window}")

        blocks = out[block_columns].to_numpy(dtype=float)
        complete = np.isfinite(blocks).all(axis=1)
        median = np.full(len(out), np.nan)
        positive_share = np.full(len(out), np.nan)
        dispersion = np.full(len(out), np.nan)
        if complete.any():
            valid_blocks = blocks[complete]
            median[complete] = np.median(valid_blocks, axis=1)
            positive_share[complete] = np.mean(valid_blocks > 0.0, axis=1)
            q75, q25 = np.quantile(valid_blocks, [0.75, 0.25], axis=1)
            dispersion[complete] = q75 - q25
        out[f"cross_block_median__h{window}"] = median
        out[f"cross_block_positive_share__h{window}"] = positive_share
        out[f"cross_block_iqr__h{window}"] = dispersion

    block_and_pair_columns = [
        column for column in out.columns
        if column.startswith(("block__", "pair__", "cross_block_"))
    ]
    macro_z_columns = [f"z__{name}" for name in MACRO_FEATURES]
    out["complete_model_input"] = (
        np.isfinite(out[block_and_pair_columns + macro_z_columns].to_numpy(dtype=float)).all(axis=1)
    )
    return out
