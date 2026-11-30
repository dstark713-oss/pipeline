"""Non-overlapping portfolio simulations for RC-001 Part 2."""

import numpy as np
import pandas as pd


CASH_ASSET = "__CASH__"


def make_weights(signal, excluded_fraction, capital_mode):
    """Return fixed security weights after removing the highest-RV names."""
    ranked = signal.sort_values(
        ["rv_percentile", "secid"],
        ascending=[True, True],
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

    weight = invested_fraction / len(selected)
    return pd.Series(weight, index=selected["secid"], dtype=float)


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
):
    """
    Signal after close t; fixed weights earn close-to-close returns t+1..t+H.
    Recompute the cross-section only at the next rebalance date.

    A missing return for any held security invalidates that portfolio day.
    It is never silently filled or redistributed ex post.
    """
    dates = returns.index
    signals_by_date = {
        date: group for date, group in signal_table.groupby("date", sort=True)
    }
    start_positions = range(0, len(dates) - horizon, horizon)
    daily_records = []
    turnover_values = []
    previous_weights = None

    for start in start_positions:
        signal_date = dates[start]
        signal = signals_by_date.get(signal_date)
        if signal is None or signal.empty:
            for offset in range(1, horizon + 1):
                daily_records.append(
                    {
                        "date": dates[start + offset],
                        "signal_date": signal_date,
                        "portfolio_return": np.nan,
                        "valid": False,
                        "n_holdings": 0,
                        "invested_weight": 0.0,
                        "cash_weight": 1.0,
                    }
                )
            continue

        if capital_mode == "baseline":
            weights = pd.Series(
                1.0 / len(signal),
                index=signal["secid"],
                dtype=float,
            )
        else:
            weights = make_weights(
                signal,
                excluded_fraction,
                capital_mode,
            )

        if previous_weights is None:
            turnover = float(weights.abs().sum())
        else:
            turnover = calculate_turnover(previous_weights, weights)

        turnover_values.append(turnover)
        previous_weights = weights

        for offset in range(1, horizon + 1):
            position = start + offset
            date = dates[position]
            log_returns = returns.loc[date, weights.index]
            complete = log_returns.notna().all()

            if not complete:
                portfolio_return = np.nan
            else:
                simple_returns = np.expm1(log_returns.to_numpy(dtype=float))
                portfolio_return = float(
                    np.dot(weights.to_numpy(), simple_returns)
                )
                cash_weight = max(0.0, 1.0 - float(weights.sum()))
                portfolio_return += cash_weight * cash_daily_return

            daily_records.append(
                {
                    "date": date,
                    "signal_date": signal_date,
                    "portfolio_return": portfolio_return,
                    "valid": bool(complete),
                    "n_holdings": len(weights),
                    "invested_weight": float(weights.sum()),
                    "cash_weight": max(0.0, 1.0 - float(weights.sum())),
                }
            )

    daily = pd.DataFrame(daily_records)
    if daily.empty:
        turnover_summary = {
            "rebalance_count": 0,
            "mean_turnover": np.nan,
            "total_turnover": np.nan,
        }
    else:
        turnover_summary = {
            "rebalance_count": len(turnover_values),
            "mean_turnover": float(np.mean(turnover_values)),
            "total_turnover": float(np.sum(turnover_values)),
        }

    return daily, turnover_summary
