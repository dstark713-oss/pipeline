from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from .data import HORIZONS, SOURCE_MAP, TARGET_IDS, InstrumentSeries

OWN_LAGS = (1, 2, 3, 5, 10, 20, 40, 60, 120, 240)
SHORT_LAGS = (1, 2, 3, 5, 10, 20)
ROLL_WINDOWS = (63, 126, 252)
CROSS_WINDOWS = (1, 2, 3, 5, 10, 20)
MATCHING_SOURCE = {
    "IMOEX": "SP500_INDEX", "RGBI": "CNYRUB_TOM",
    "CNYRUB_TOM": "BRENT_FUT_YAHOO", "SP500_INDEX": "VIX",
    "NASDAQ100_INDEX": "SP500_INDEX", "BTCUSDT_SPOT": "ETHUSDT_SPOT",
    "ETHUSDT_SPOT": "BTCUSDT_SPOT", "BRENT_FUT_YAHOO": "COPPER_FUT_YAHOO",
    "GOLD_FUT_YAHOO": "DXY", "COPPER_FUT_YAHOO": "BRENT_FUT_YAHOO",
}


def _lag(values: np.ndarray, lag: int) -> np.ndarray:
    out = np.full(len(values), np.nan, dtype=float)
    if lag < len(values):
        out[lag:] = values[1 : len(values) - lag + 1]
    return out


def _rolling(
    values: np.ndarray, segments: np.ndarray, window: int, statistic: Callable,
    extra_segments: np.ndarray | None = None,
) -> np.ndarray:
    """Vectorized segment-safe trailing statistic; values are close-indexed returns."""
    out = np.full(len(values), np.nan, dtype=float)
    if len(values) <= window:
        return out
    raw = values[1:]
    windows = sliding_window_view(raw, window)
    seg_windows = sliding_window_view(segments, window + 1)
    valid = np.isfinite(windows).all(axis=1) & np.all(
        seg_windows == seg_windows[:, :1], axis=1
    )
    if extra_segments is not None:
        extra_windows = sliding_window_view(extra_segments[1:], window)
        valid &= np.all(extra_windows == extra_windows[:, :1], axis=1)
    if valid.any():
        computed = statistic(windows[valid])
        end_indices = np.arange(window, len(values))[valid]
        out[end_indices] = np.asarray(computed, dtype=float)
    return out


def _mean(w: np.ndarray) -> np.ndarray:
    return np.mean(w, axis=1)


def _sum(w: np.ndarray) -> np.ndarray:
    return np.sum(w, axis=1)


def _std(w: np.ndarray) -> np.ndarray:
    return np.std(w, axis=1, ddof=1)


def _skew(w: np.ndarray) -> np.ndarray:
    centered = w - np.mean(w, axis=1, keepdims=True)
    sd = np.std(w, axis=1, ddof=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.mean(centered ** 3, axis=1) / (sd ** 3)
    result[sd <= 1e-12] = np.nan
    return result


def _excess_kurtosis(w: np.ndarray) -> np.ndarray:
    centered = w - np.mean(w, axis=1, keepdims=True)
    variance = np.mean(centered ** 2, axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.mean(centered ** 4, axis=1) / (variance ** 2) - 3.0
    result[variance <= 1e-24] = np.nan
    return result


def _down_up_ratio(w: np.ndarray) -> np.ndarray:
    down = np.mean(np.minimum(w, 0.0) ** 2, axis=1)
    up = np.mean(np.maximum(w, 0.0) ** 2, axis=1)
    out = np.full(len(w), np.nan, dtype=float)
    valid = np.isfinite(up) & (up > 0.0)
    out[valid] = down[valid] / up[valid]
    return out


def _exact_interval_alignment(
    target: InstrumentSeries, source: InstrumentSeries
) -> tuple[np.ndarray, np.ndarray]:
    lookup: dict[tuple[str, str], tuple[float, int]] = {}
    for j in range(1, len(source.dates)):
        value = source.returns[j]
        if np.isfinite(value):
            lookup[(str(source.dates[j - 1]), str(source.dates[j]))] = (
                float(value), int(source.segments[j])
            )
    aligned = np.full(len(target.dates), np.nan, dtype=float)
    aligned_segments = np.full(len(target.dates), -1, dtype=int)
    for j in range(1, len(target.dates)):
        if not np.isfinite(target.returns[j]):
            continue
        key = (str(target.dates[j - 1]), str(target.dates[j]))
        match = lookup.get(key)
        if match is not None:
            aligned[j], aligned_segments[j] = match
    return aligned, aligned_segments


def _tail_flags(returns: np.ndarray, segments: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized PIT flags: each return is compared with its preceding 252 returns."""
    n = len(returns)
    lower = np.full(n, np.nan, dtype=float)
    upper = np.full(n, np.nan, dtype=float)
    if n <= 253:
        return lower, upper
    prior_windows = sliding_window_view(returns[1:-1], 252)
    current = returns[253:]
    segment_windows = sliding_window_view(segments[1:], 253)
    valid = (
        np.isfinite(prior_windows).all(axis=1)
        & np.isfinite(current)
        & np.all(segment_windows == segment_windows[:, :1], axis=1)
    )
    if valid.any():
        q05, q95 = np.quantile(prior_windows[valid], [0.05, 0.95], axis=1)
        positions = 253 + np.flatnonzero(valid)
        lower[positions] = (current[valid] < q05).astype(float)
        upper[positions] = (current[valid] > q95).astype(float)
    return lower, upper


def _weekend_return(series: InstrumentSeries) -> np.ndarray:
    out = np.full(len(series.dates), np.nan, dtype=float)
    weekdays = np.asarray([pd.Timestamp(d).weekday() for d in series.dates], dtype=int)
    date_to_idx = {str(d): i for i, d in enumerate(series.dates)}
    for j, day in enumerate(series.dates):
        if weekdays[j] != 6:
            continue
        friday = (pd.Timestamp(day) - pd.Timedelta(days=2)).date().isoformat()
        i = date_to_idx.get(friday)
        if i is None or series.segments[i] != series.segments[j]:
            continue
        if series.closes[i] > 0 and series.closes[j] > 0:
            out[j] = np.log(series.closes[j] / series.closes[i])
    return out


def _exact_weekend_alignment(
    target: InstrumentSeries, source: InstrumentSeries
) -> np.ndarray:
    """Align Friday-to-Sunday returns only on identical weekend intervals."""
    source_weekend = _weekend_return(source)
    source_lookup: dict[tuple[str, str], float] = {}
    for j, day in enumerate(source.dates):
        if not np.isfinite(source_weekend[j]):
            continue
        friday = (pd.Timestamp(day) - pd.Timedelta(days=2)).date().isoformat()
        source_lookup[(friday, str(day))] = float(source_weekend[j])

    target_weekend = _weekend_return(target)
    aligned = np.full(len(target.dates), np.nan, dtype=float)
    for j, day in enumerate(target.dates):
        if not np.isfinite(target_weekend[j]):
            continue
        friday = (pd.Timestamp(day) - pd.Timedelta(days=2)).date().isoformat()
        value = source_lookup.get((friday, str(day)))
        if value is not None:
            aligned[j] = value
    return aligned


def precompute_features(
    target_id: str, series: dict[str, InstrumentSeries]
) -> dict[str, np.ndarray]:
    target = series[target_id]
    r = target.returns
    seg = target.segments
    n = len(r)
    features: dict[str, np.ndarray] = {}

    for lag in OWN_LAGS:
        features[f"own_return_lag_{lag}"] = _lag(r, lag)
        # A one-observation cumulative return is exactly the lag-1 return.
        if lag > 1:
            features[f"own_cum_return_{lag}"] = _rolling(r, seg, lag, _sum)
    for lag in SHORT_LAGS:
        features[f"own_abs_return_lag_{lag}"] = _lag(np.abs(r), lag)
        features[f"own_squared_return_lag_{lag}"] = _lag(r ** 2, lag)
    for window in ROLL_WINDOWS:
        features[f"own_std_{window}"] = _rolling(r, seg, window, _std)
        features[f"own_mean_abs_{window}"] = _rolling(np.abs(r), seg, window, _mean)
        features[f"own_mean_squared_{window}"] = _rolling(r ** 2, seg, window, _mean)

    rv63, rv126, rv252 = (
        features["own_std_63"], features["own_std_126"], features["own_std_252"]
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_63_126 = rv63 / rv126
        ratio_63_252 = rv63 / rv252
    ratio_63_126[~np.isfinite(ratio_63_126) | (rv126 <= 0)] = np.nan
    ratio_63_252[~np.isfinite(ratio_63_252) | (rv252 <= 0)] = np.nan
    features["own_std_ratio_63_126"] = ratio_63_126
    features["own_std_ratio_63_252"] = ratio_63_252

    features["l2_own_skew_252"] = _rolling(r, seg, 252, _skew)
    features["l2_own_excess_kurtosis_252"] = _rolling(r, seg, 252, _excess_kurtosis)
    features["l2_downside_upside_ratio_63"] = _rolling(r, seg, 63, _down_up_ratio)
    mean_abs_63 = features["own_mean_abs_63"]
    rms_63 = np.sqrt(features["own_mean_squared_63"])
    with np.errstate(divide="ignore", invalid="ignore"):
        mean_abs_to_rms_63 = mean_abs_63 / rms_63
    mean_abs_to_rms_63[~np.isfinite(mean_abs_to_rms_63) | (rms_63 <= 0)] = np.nan
    features["l2_mean_abs_to_rms_63"] = mean_abs_to_rms_63
    low_flags, high_flags = _tail_flags(r, seg)
    features["l2_lower_tail_frequency_63"] = _rolling(
        low_flags, seg, 63, _mean
    )
    features["l2_upper_tail_frequency_63"] = _rolling(
        high_flags, seg, 63, _mean
    )

    if target_id in {"BTCUSDT_SPOT", "ETHUSDT_SPOT"}:
        features["own_weekend_return"] = _weekend_return(target)
        weekend_source = "ETHUSDT_SPOT" if target_id == "BTCUSDT_SPOT" else "BTCUSDT_SPOT"
        features[f"ext_{weekend_source}_weekend_return"] = _exact_weekend_alignment(
            target, series[weekend_source]
        )

    for source_id in SOURCE_MAP[target_id]:
        aligned, aligned_segments = _exact_interval_alignment(target, series[source_id])
        unit = "change_bps" if source_id in {"US5Y", "US10Y", "US13W"} else "return"
        for lag in CROSS_WINDOWS:
            features[f"ext_{source_id}_{unit}_lag_{lag}"] = _lag(aligned, lag)
            if lag > 1:
                features[f"ext_{source_id}_cum_{unit}_{lag}"] = _rolling(
                    aligned, seg, lag, _sum, aligned_segments
                )

    return features


def precompute_interaction_components(
    target_id: str, series: dict[str, InstrumentSeries]
) -> dict[str, np.ndarray]:
    """Raw PIT components; the q75 threshold is fitted separately inside each train fold."""
    target = series[target_id]
    source_id = MATCHING_SOURCE[target_id]
    external, _ = _exact_interval_alignment(target, series[source_id])
    return {
        f"__l2_interaction_{source_id}_own_abs": np.abs(target.returns),
        f"__l2_interaction_{source_id}_external": external,
    }


def materialize_fold_interactions(
    train: pd.DataFrame,
    test: pd.DataFrame,
    candidate_features: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, float]]:
    """Fit q75 own-movement thresholds on training rows only, then transform both samples."""
    train = train.copy()
    test = test.copy()
    thresholds: dict[str, float] = {}
    for feature in candidate_features:
        if not feature.startswith("l2_interaction_"):
            continue
        source_id = feature[len("l2_interaction_"):]
        own_col = f"__l2_interaction_{source_id}_own_abs"
        external_col = f"__l2_interaction_{source_id}_external"
        own_train = train[own_col].to_numpy(dtype=float)
        finite_train = own_train[np.isfinite(own_train)]
        threshold = (
            float(np.quantile(finite_train, 0.75))
            if len(finite_train) else np.nan
        )
        thresholds[feature] = threshold
        for frame in (train, test):
            own = frame[own_col].to_numpy(dtype=float)
            external = frame[external_col].to_numpy(dtype=float)
            values = np.full(len(frame), np.nan, dtype=float)
            valid = np.isfinite(own) & np.isfinite(external) & np.isfinite(threshold)
            values[valid] = external[valid] * (own[valid] > threshold).astype(float)
            frame[feature] = values
    return train, test, thresholds


def _registry_entry(target_id: str, name: str) -> dict:
    layer = "L2" if name.startswith("l2_") else "L1"
    design_register_path = (
        "docs/research/global_macro_trading/designs/h6_phase2_linear_protocol.md"
        if layer == "L2"
        else "docs/research/global_macro_trading/designs/h6_eda_only_feature_pool_layer1.md"
    )
    if name.startswith(("own_return_lag_", "own_cum_return_", "own_abs_return_lag_", "own_squared_return_lag_")):
        eda_heading = "Serial dependence"
    elif name.startswith(("own_std_", "own_mean_abs_", "own_mean_squared_")):
        eda_heading = "Temporal stability"
    elif name.startswith("own_weekend_return") or name.endswith("_weekend_return"):
        eda_heading = "Universe"
    elif name.startswith("ext_"):
        eda_heading = "Cross-asset dependence; Lead/lag scan"
    elif name in {"l2_own_skew_252", "l2_own_excess_kurtosis_252", "l2_downside_upside_ratio_63", "l2_mean_abs_to_rms_63"}:
        eda_heading = "Distribution / tails"
    elif name.startswith(("l2_lower_tail_frequency_", "l2_upper_tail_frequency_")):
        eda_heading = "Distribution / tails"
    elif name.startswith("l2_interaction_"):
        eda_heading = "Volatility-state contrasts; Cross-asset dependence"
    else:
        eda_heading = "Descriptive implications for model design"
    basis_type = (
        "DIRECT_EDA_OBSERVATION_WITH_DETERMINISTIC_TRANSFORMATION"
        if name.startswith(("ext_", "own_weekend_return"))
        else "DETERMINISTIC_TRANSFORMATION_OF_EDA_OBSERVATION"
    )
    if "_ratio_" in name:
        window_or_lag = name.split("_ratio_", 1)[1]
    else:
        suffix = name.rsplit("_", 1)[-1]
        window_or_lag = suffix if suffix.isdigit() else "special_interval"
    source_id = None
    if name.startswith("ext_") and name.endswith("_weekend_return"):
        source_id = name[len("ext_"):-len("_weekend_return")]
    elif name.startswith("ext_"):
        suffix = next(
            token for token in ("_cum_change_bps_", "_cum_return_", "_change_bps_", "_return_")
            if token in name
        )
        source_id = name[len("ext_"):].split(suffix, 1)[0]
    elif name.startswith("l2_interaction_"):
        source_id = name[len("l2_interaction_"):]
    if name.startswith("own_return_lag_"):
        formula = "target log-return at lag k, using only closes before decision date"
    elif name.startswith("own_cum_return_"):
        formula = "sum of the last k target log-returns within one continuity segment"
    elif name.startswith("own_abs_return_lag_"):
        formula = "absolute target log-return at lag k"
    elif name.startswith("own_squared_return_lag_"):
        formula = "squared target log-return at lag k"
    elif name.startswith("own_std_"):
        formula = "sample standard deviation of trailing target log-returns"
    elif name.startswith("own_mean_abs_"):
        formula = "mean absolute value of trailing target log-returns"
    elif name.startswith("own_mean_squared_"):
        formula = "mean squared trailing target log-return"
    elif name.startswith("own_std_ratio_"):
        formula = "ratio of the named trailing sample standard deviations"
    elif name == "own_weekend_return":
        formula = "Friday-close to Sunday-close log-return, separate from daily returns"
    elif name.startswith("ext_") and name.endswith("_weekend_return"):
        formula = "other crypto-asset Friday-to-Sunday log-return on the exact same weekend interval"
    elif name.startswith("ext_") and ("_return_lag_" in name or "_change_bps_lag_" in name):
        formula = "source log-return or basis-point yield change on the exact matched target interval at lag k"
    elif name.startswith("ext_") and ("_cum_return_" in name or "_cum_change_bps_" in name):
        formula = "sum of source log-returns or basis-point yield changes on exact matched target intervals over k target observations"
    elif name == "l2_own_skew_252":
        formula = "population third central moment / population standard deviation cubed over 252 own returns"
    elif name == "l2_own_excess_kurtosis_252":
        formula = "population fourth central moment / population variance squared minus 3 over 252 own returns"
    elif name == "l2_downside_upside_ratio_63":
        formula = "mean squared negative return / mean squared positive return over 63 own returns; missing if denominator is zero"
    elif name == "l2_mean_abs_to_rms_63":
        formula = "mean absolute return / square root of mean squared return over the same 63 own returns"
    elif name.startswith("l2_lower_tail_frequency_63"):
        formula = "share of last 63 returns below each return's own prior-252 q05 threshold"
    elif name.startswith("l2_upper_tail_frequency_63"):
        formula = "share of last 63 returns above each return's own prior-252 q95 threshold"
    elif name.startswith("l2_interaction_"):
        formula = "exact-interval external return multiplied by indicator that latest absolute own return exceeds the outer/inner training-fold q75 threshold"
    else:
        formula = "registered EDA-derived feature"
    return {
        "feature_id": f"{target_id}:{name}",
        "instrument_id": target_id,
        "feature_name": name,
        "source_instrument_id": source_id,
        "layer": layer,
        "formula": formula,
        "design_register_path": design_register_path,
        "eda_source_path": "docs/research/global_macro_trading/reports/eda/eda_for_review.md",
        "eda_heading": eda_heading,
        "basis_type": basis_type,
        "window_or_lag": window_or_lag,
        "pit_rule": "strictly prior to decision date; no forward-fill",
        "availability_rule": "train-only feature coverage >= 80%; no imputation",
        "continuity_rule": "rolling windows remain within one continuity segment; external windows require exact interval and source/target continuity",
        "status": "ACCEPTED",
        "exclusion_reason": None,
        "provenance": "EDA_ONLY_REGISTERED",
    }


def _future_labels_vectorized(
    series: InstrumentSeries, prior_indices: np.ndarray,
    future_indices: np.ndarray, horizon: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized equivalent of the Phase 1 future-label convention."""
    n_rows = len(prior_indices)
    n_series = len(series.dates)
    values = np.full(n_rows, np.nan, dtype=float)
    end_dates = np.full(n_rows, np.datetime64("NaT"), dtype="datetime64[D]")
    statuses = np.full(n_rows, "NO_FUTURE_HORIZON", dtype=object)
    no_anchor = prior_indices < 0
    statuses[no_anchor] = "NO_ANCHOR_CLOSE"

    end_indices = future_indices + horizon - 1
    in_bounds = (~no_anchor) & (future_indices < n_series) & (end_indices < n_series)
    rows = np.flatnonzero(in_bounds)
    if len(rows):
        ends = end_indices[rows]
        end_dates[rows] = series.dates[ends]
        index_matrix = future_indices[rows, None] + np.arange(horizon)[None, :]
        return_matrix = series.returns[index_matrix]
        finite = np.isfinite(return_matrix).all(axis=1)
        statuses[rows[~finite]] = "CONTINUITY_BREAK_OR_INVALID_RETURN"
        finite_rows = rows[finite]
        if len(finite_rows):
            finite_ends = end_indices[finite_rows]
            anchor_segments = series.segments[prior_indices[finite_rows]]
            end_segments = series.segments[finite_ends]
            continuous = anchor_segments == end_segments
            valid_rows = finite_rows[continuous]
            broken_rows = finite_rows[~continuous]
            statuses[broken_rows] = "CONTINUITY_BREAK"
            if len(valid_rows):
                values[valid_rows] = np.sum(
                    series.returns[
                        future_indices[valid_rows, None] + np.arange(horizon)[None, :]
                    ],
                    axis=1,
                )
                statuses[valid_rows] = "OK"
    return values, end_dates, statuses


def build_feature_panel(
    series: dict[str, InstrumentSeries], decision_dates: np.ndarray
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Precompute features once and assemble each ticker panel with vectorized indexing."""
    frames: list[pd.DataFrame] = []
    registry: list[dict] = []
    decision_dates = np.asarray(decision_dates, dtype="datetime64[D]")

    for target_id in TARGET_IDS:
        target = series[target_id]
        feature_arrays = precompute_features(target_id, series)
        for name in sorted(feature_arrays):
            registry.append(_registry_entry(target_id, name))
        interaction_source = MATCHING_SOURCE[target_id]
        interaction_name = f"l2_interaction_{interaction_source}"
        registry.append(_registry_entry(target_id, interaction_name))
        interaction_components = precompute_interaction_components(target_id, series)

        prior_indices = np.searchsorted(target.dates, decision_dates, side="left") - 1
        future_indices = np.searchsorted(target.dates, decision_dates, side="left")
        safe_prior = np.maximum(prior_indices, 0)
        data: dict[str, object] = {
            "instrument_id": np.full(len(decision_dates), target_id, dtype=object),
            "decision_date": decision_dates,
            "source_close_date": np.where(
                prior_indices >= 0, target.dates[safe_prior], np.datetime64("NaT")
            ),
            "feature_status": np.where(
                prior_indices >= 1, "OK", "INSUFFICIENT_HISTORY"
            ),
        }
        for name, values in feature_arrays.items():
            feature_values = np.full(len(decision_dates), np.nan, dtype=float)
            valid_anchor = prior_indices >= 0
            feature_values[valid_anchor] = values[prior_indices[valid_anchor]]
            data[name] = feature_values
        for name, values in interaction_components.items():
            component_values = np.full(len(decision_dates), np.nan, dtype=float)
            valid_anchor = prior_indices >= 0
            component_values[valid_anchor] = values[prior_indices[valid_anchor]]
            data[name] = component_values

        for horizon in HORIZONS:
            labels, end_dates, statuses = _future_labels_vectorized(
                target, prior_indices, future_indices, horizon
            )
            data[f"future_return_h{horizon}"] = labels
            data[f"target_end_close_date_h{horizon}"] = end_dates
            data[f"target_status_h{horizon}"] = statuses
        frames.append(pd.DataFrame(data))

    panel = pd.concat(frames, ignore_index=True, sort=False)
    for col in ("decision_date", "source_close_date", "target_end_close_date_h5", "target_end_close_date_h20"):
        panel[col] = pd.to_datetime(panel[col])
    return panel, pd.DataFrame(registry)
