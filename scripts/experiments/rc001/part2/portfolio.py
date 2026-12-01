"""Non-overlapping buy-and-hold portfolio simulations for RC-001 Part 2."""

import numpy as np
import pandas as pd


CASH_ASSET = "__CASH__"


def make_weights(signal, excluded_fraction, capital_mode):
    """Return target security weights after removing the highest-RV names."""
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


def _current_weights(position_values, cash_value, nav):
    if nav <= 0:
        return pd.Series(dtype=float)
    return position_values / nav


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
    """Rebalance at interval starts and hold security quantities between rebalances.

    Position market values drift with each security's return. A missing signal
    preserves the existing positions; before the first signal, capital stays cash.
    """
    dates = returns.index
    signals_by_date = {
        date: group for date, group in signal_table.groupby("date", sort=True)
    }
    start_positions = range(0, len(dates) - horizon, horizon)
    daily_records = []
    turnover_values = []

    position_values = pd.Series(dtype=float)
    cash_value = 1.0
    nav = 1.0

    for start in start_positions:
        signal_date = dates[start]
        signal = signals_by_date.get(signal_date)

        if signal is not None and not signal.empty:
            if capital_mode == "baseline":
                target_weights = pd.Series(
                    1.0 / len(signal), index=signal["secid"], dtype=float
                )
            else:
                target_weights = make_weights(
                    signal, excluded_fraction, capital_mode
                )

            current_weights = _current_weights(position_values, cash_value, nav)
            turnover = (
                calculate_turnover(current_weights, target_weights)
                if nav > 0 else 0.0
            )
            turnover_values.append(turnover)

            # Rebalance using current NAV, then keep quantities fixed until next rebalance.
            position_values = target_weights * nav
            cash_weight = max(0.0, 1.0 - float(target_weights.sum()))
            cash_value = cash_weight * nav

        for offset in range(1, horizon + 1):
            date = dates[start + offset]
            previous_nav = nav
            if previous_nav > 0:
                exposure_weights = position_values / previous_nav
                cash_weight = cash_value / previous_nav
            else:
                exposure_weights = pd.Series(dtype=float)
                cash_weight = 0.0

            security_returns = returns.loc[date, position_values.index]
            complete = bool(security_returns.notna().all())

            if complete:
                if len(position_values):
                    position_values = position_values * (
                        1.0 + security_returns.astype(float)
                    )
                cash_value *= 1.0 + cash_daily_return
                nav = float(position_values.sum() + cash_value)
                portfolio_return = (
                    nav / previous_nav - 1.0 if previous_nav > 0 else 0.0
                )
            else:
                portfolio_return = np.nan

            stale_count = 0
            stale_weight = 0.0
            delisted_count = 0
            delisted_weight = 0.0
            if available is not None and len(exposure_weights):
                stale_names = ~available.loc[date, exposure_weights.index]
                stale_count = int(stale_names.sum())
                stale_weight = float(exposure_weights.loc[stale_names].sum())
            if delisted is not None and len(exposure_weights):
                delisted_names = delisted.loc[date, exposure_weights.index]
                delisted_count = int(delisted_names.sum())
                delisted_weight = float(exposure_weights.loc[delisted_names].sum())

            daily_records.append({
                "date": date,
                "signal_date": signal_date,
                "portfolio_return": portfolio_return,
                "valid": complete,
                "n_holdings": int((position_values > 0).sum()),
                "invested_weight": float(exposure_weights.sum()),
                "cash_weight": float(cash_weight),
                "stale_holdings": stale_count,
                "stale_weight": stale_weight,
                "delisted_holdings": delisted_count,
                "delisted_weight": delisted_weight,
                "ending_nav": nav,
            })

    daily = pd.DataFrame(daily_records)
    turnover_summary = {
        "rebalance_count": len(turnover_values),
        "mean_turnover": float(np.mean(turnover_values)) if turnover_values else np.nan,
        "total_turnover": float(np.sum(turnover_values)) if turnover_values else np.nan,
    }
    return daily, turnover_summary
