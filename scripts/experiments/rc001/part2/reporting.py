"""Run the predeclared RC-001 Part 2 grid and write compact outputs."""

import pandas as pd

from .config import CASH_DAILY_RETURN, EXCLUDED_TOP_FRACTIONS, FORMATION_WINDOW, HOLDING_HORIZONS
from .metrics import calculate_metrics
from .portfolio import simulate_one_path


def run_grid(returns, signal_table, available=None, delisted=None):
    summaries = []
    daily_outputs = []

    for horizon in HOLDING_HORIZONS:
        variants = [("baseline", None, "baseline")]
        for excluded in EXCLUDED_TOP_FRACTIONS:
            variants.extend([
                ("cash", excluded, "cash"),
                ("redistribute", excluded, "redistribute"),
            ])

        for capital_mode, excluded, label in variants:
            daily, turnover = simulate_one_path(
                returns=returns,
                signal_table=signal_table,
                horizon=horizon,
                excluded_fraction=excluded,
                capital_mode=capital_mode,
                cash_daily_return=CASH_DAILY_RETURN,
                available=available,
                delisted=delisted,
            )
            metrics = calculate_metrics(daily, turnover)
            summaries.append({
                "formation_window": FORMATION_WINDOW,
                "holding_horizon": horizon,
                "excluded_top_fraction": excluded,
                "capital_mode": label,
                **metrics,
            })
            if not daily.empty:
                daily_outputs.append(daily.assign(
                    holding_horizon=horizon,
                    excluded_top_fraction=excluded,
                    capital_mode=label,
                ))

    summary = pd.DataFrame(summaries)
    daily = (
        pd.concat(daily_outputs, ignore_index=True)
        if daily_outputs else pd.DataFrame()
    )
    return summary, daily
