from __future__ import annotations

import numpy as np
import pandas as pd

from .portfolio_test import (
    DELISTING_GRACE_SESSIONS,
    HOLD_SESSIONS,
    mark_open_prices,
    portfolio_metrics,
    prepare_oos_signals,
    simulate_portfolio,
)

TOP_N_VALUES = (5, 10)
EXPOSURE_VALUES = (0.25, 0.50, 0.75, 1.00)
REFERENCE_COST_BPS_PER_SIDE = 10


def sensitivity_configurations() -> list[dict]:
    """Return the frozen 2 x 4 Ridge sensitivity grid."""
    return [
        {
            "top_n": top_n,
            "exposure_fraction": exposure,
            "is_baseline": top_n == 10 and exposure == 1.0,
        }
        for top_n in TOP_N_VALUES
        for exposure in EXPOSURE_VALUES
    ]


def run_ridge_sensitivity(
    predictions: pd.DataFrame,
    features: pd.DataFrame,
    panel: pd.DataFrame,
    open_prices: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    cost_bps_per_side: float = REFERENCE_COST_BPS_PER_SIDE,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Evaluate exactly eight Ridge TOP-N x exposure variants on identical OOS dates."""
    if not open_prices.index.equals(calendar):
        raise ValueError("Execution-price index must match the source calendar exactly.")
    if not calendar.is_monotonic_increasing or calendar.has_duplicates:
        raise ValueError("Source calendar must be strictly increasing and unique.")
    if not np.isfinite(cost_bps_per_side) or cost_bps_per_side < 0:
        raise ValueError("cost_bps_per_side must be finite and non-negative.")

    configurations = sensitivity_configurations()
    prepared = {}
    metadata = None
    for top_n in TOP_N_VALUES:
        ridge, _, _, current_metadata = prepare_oos_signals(
            predictions, features, panel, calendar, top_n=top_n
        )
        prepared[top_n] = ridge
        if metadata is None:
            metadata = dict(current_metadata)
        elif set(ridge) != set(prepared[TOP_N_VALUES[0]]):
            raise ValueError("TOP-N variants do not share identical signal dates.")

    all_signals = prepared[TOP_N_VALUES[0]]
    first_signal = min(all_signals)
    last_signal = max(all_signals)
    start_pos = calendar.get_loc(first_signal)
    end_pos = min(
        len(calendar),
        calendar.get_loc(last_signal) + HOLD_SESSIONS + DELISTING_GRACE_SESSIONS + 2,
    )
    sim_calendar = pd.DatetimeIndex(calendar[start_pos:end_pos])
    tickers = sorted({
        secid
        for signals in prepared.values()
        for weights in signals.values()
        for secid in weights
    })
    sim_prices = open_prices.reindex(index=sim_calendar, columns=tickers)
    full_marking = mark_open_prices(open_prices.reindex(columns=tickers))
    marking_context = tuple(
        frame.reindex(index=sim_calendar, columns=tickers) for frame in full_marking
    )

    metric_rows = []
    path_frames = []
    for config in configurations:
        top_n = config["top_n"]
        exposure = config["exposure_fraction"]
        variant = f"ridge_top{top_n}_exposure_{int(round(exposure * 100)):03d}"
        path = simulate_portfolio(
            sim_prices,
            sim_calendar,
            prepared[top_n],
            float(cost_bps_per_side),
            variant,
            marking_context=marking_context,
            vintage_fraction=exposure,
        )
        metrics = portfolio_metrics(path)
        metrics.update({
            "top_n": top_n,
            "exposure_fraction": exposure,
            "is_baseline": config["is_baseline"],
        })
        metric_rows.append(metrics)
        path["top_n"] = top_n
        path["exposure_fraction"] = exposure
        path["is_baseline"] = config["is_baseline"]
        path_frames.append(path)

    metrics_frame = pd.DataFrame(metric_rows).sort_values(
        ["top_n", "exposure_fraction"]
    ).reset_index(drop=True)
    daily_paths = pd.concat(path_frames, ignore_index=True)
    if len(metrics_frame) != 8 or int(metrics_frame["is_baseline"].sum()) != 1:
        raise AssertionError("Sensitivity grid must contain eight variants and one baseline.")

    metadata.update({
        "experiment": "Ridge TOP5 vs TOP10 x exposure fraction",
        "top_n": list(TOP_N_VALUES),
        "top_n_values": list(TOP_N_VALUES),
        "exposure_values": list(EXPOSURE_VALUES),
        "variant_count": int(len(metrics_frame)),
        "baseline": "Ridge TOP10 x 1.00",
        "cost_bps_per_side": float(cost_bps_per_side),
        "holding_sessions": HOLD_SESSIONS,
        "signal_execution": "close signal, next source-session adjusted open",
        "simulation_start": str(sim_calendar.min().date()),
        "simulation_end": str(sim_calendar.max().date()),
        "identical_signal_dates": True,
        "final_lockbox_included": False,
        "target_value_used_for_selection": False,
        "exposure_definition": (
            "Multiplier applied to the standard 1/HOLD_SESSIONS NAV allocation "
            "for each new daily vintage; unallocated capital remains cash."
        ),
    })
    return metrics_frame, daily_paths, metadata
