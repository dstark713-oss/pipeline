"""Non-overlapping portfolio simulations for RC-001 Part 2."""

import numpy as np
import pandas as pd


CASH_ASSET = "__CASH__"


def make_weights(signal, excluded_fraction, capital_mode):
    """Return fixed security weights after removing the highest-RV names."""
    ranked = signal.sort_values(
        ["rv_percentile", "secid"], ascending=[True, True]
    )
    count = len(ranked)
    excluded_count = int(np.ceil(count * excluded_fraction))
    selected = ranked.iloc[: count - excluded_count]
    if selected.empty:
        raise ValueError("Filter leaves no securities in the portfolio.")

    if capital_mode == "cash":
        invested_fraction = len(selected) / count
    elif capital_mode == "redistribute":
        invested_fraction = 1.0
    else:
        raise ValueError(f"Unknown capital mode: {capital_mode}")

    return pd.Series(
        invested_fraction / len(selected), index=selected["secid"], dtype=float
    )


def calculate_turnover(previous, current):
    """One-way turnover includes changes in the cash allocation."""
    previous_full = previous.copy()
    current_full = current.copy()
    previous_full.loc[CASH_ASSET] = max(0.0, 1.0 - previous.sum())
    current_full.loc[CASH_ASSET] = max(0.0, 1.0 - current.sum())
    union = previous_full.index.union(current_full.index)
    changes = (
        current_full.reindex(union, fill_value=0)
        - previous_full.reindex(union, fill_value=0)
    )
    return float(changes.abs().sum() / 2)


def simulate_one_path(
    returns,
    signal_table,
    horizon,
    excluded_fraction=None,
    capital_mode="baseline",
    cash_daily_return=0.0,
    available=None,
    delisted=None,
):
    """Hold weights through each interval; input returns already include price marking."""
    dates = returns.index
    signals_by_date = {
        date: group for date, group in signal_table.groupby("date", sort=True)
    }
    start_positions = range(0, len(dates) - horizon, horizon)
    daily_records = []
    turnover_values = []
    previous_weights = None
    empty_weights = pd.Series(dtype=float)

    for start in start_positions:
        signal_date = dates[start]
        signal = signals_by_date.get(signal_date)

        if signal is not None and not signal.empty:
            if capital_mode == "baseline":
                weights = pd.Series(
                    1.0 / len(signal), index=signal["secid"], dtype=float
                )
            else:
                weights = make_weights(signal, excluded_fraction, capital_mode)

            turnover = (
                float(weights.abs().sum())
                if previous_weights is None
                else calculate_turnover(previous_weights, weights)
            )
            turnover_values.append(turnover)
            previous_weights = weights.copy()
        else:
            # Missing a new signal is not a liquidation event.
            weights = (
                previous_weights.copy()
                if previous_weights is not None
                else empty_weights.copy()
            )

        invested_weight = float(weights.sum())
        cash_weight = max(0.0, 1.0 - invested_weight)

        for offset in range(1, horizon + 1):
            date = dates[start + offset]
            security_returns = returns.loc[date, weights.index]
            complete = bool(security_returns.notna().all())
            if complete:
                portfolio_return = float(
                    np.dot(weights.to_numpy(), security_returns.to_numpy(dtype=float))
                )
                portfolio_return += cash_weight * cash_daily_return
            else:
                portfolio_return = np.nan

            stale_count = 0
            stale_weight = 0.0
            delisted_count = 0
            delisted_weight = 0.0
            if available is not None and len(weights):
                stale_names = ~available.loc[date, weights.index]
                stale_count = int(stale_names.sum())
                stale_weight = float(weights.loc[stale_names].sum())
            if delisted is not None and len(weights):
                delisted_names = delisted.loc[date, weights.index]
                delisted_count = int(delisted_names.sum())
                delisted_weight = float(weights.loc[delisted_names].sum())

            daily_records.append({
                "date": date,
                "signal_date": signal_date,
                "portfolio_return": portfolio_return,
                "valid": complete,
                "n_holdings": len(weights),
                "invested_weight": invested_weight,
                "cash_weight": cash_weight,
                "stale_holdings": stale_count,
                "stale_weight": stale_weight,
                "delisted_holdings": delisted_count,
                "delisted_weight": delisted_weight,
            })

    daily = pd.DataFrame(daily_records)
    turnover_summary = {
        "rebalance_count": len(turnover_values),
        "mean_turnover": float(np.mean(turnover_values)) if turnover_values else np.nan,
        "total_turnover": float(np.sum(turnover_values)) if turnover_values else np.nan,
    }
    return daily, turnover_summary
