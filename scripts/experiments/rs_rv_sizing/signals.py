from __future__ import annotations

import math
import numpy as np
import pandas as pd

from .config import FORMATION_WINDOW, RV_WINDOW, TOP_N


def build_rebalance_signals(
    membership: pd.DataFrame,
    adjacent_returns: pd.DataFrame,
    calendar: pd.DatetimeIndex,
) -> pd.DataFrame:
    """Recreate frozen RS TOP10 and assign RV60 quintiles from full PIT TOP50."""
    formation = adjacent_returns.rolling(FORMATION_WINDOW, min_periods=FORMATION_WINDOW).sum()
    rv60 = np.sqrt(adjacent_returns.pow(2).rolling(RV_WINDOW, min_periods=RV_WINDOW).sum())
    column_positions = {ticker: position for position, ticker in enumerate(adjacent_returns.columns)}
    cohorts = {date: group["secid"].to_numpy(str) for date, group in membership.groupby("tradedate", sort=True)}
    records: list[dict] = []

    for date, tickers in cohorts.items():
        if date not in calendar:
            continue
        row_position = calendar.get_loc(date)
        available = [ticker for ticker in tickers if ticker in column_positions]
        if not available:
            continue
        scores = formation.iloc[row_position][available]
        scores = scores[np.isfinite(scores.to_numpy(float))]
        if len(scores) < TOP_N:
            continue
        # Ranking by raw formation return is identical to ranking by return minus cohort median.
        ranked = sorted(scores.index.astype(str), key=lambda ticker: (-float(scores.loc[ticker]), ticker))
        selected = ranked[:TOP_N]

        cohort_rv = rv60.iloc[row_position][available]
        cohort_rv = cohort_rv[np.isfinite(cohort_rv.to_numpy(float)) & cohort_rv.gt(0)]
        if len(cohort_rv) < 5:
            quintiles: dict[str, int | None] = {}
        else:
            # Rank by RV then SECID, split the full signal-valid PIT cohort into five balanced buckets.
            ordered = sorted(cohort_rv.index.astype(str), key=lambda ticker: (float(cohort_rv.loc[ticker]), ticker))
            quintiles = {
                ticker: min(5, math.ceil((rank + 1) * 5 / len(ordered)))
                for rank, ticker in enumerate(ordered)
            }
        for rank, ticker in enumerate(selected, start=1):
            rv_value = float(rv60.at[date, ticker]) if ticker in rv60.columns and pd.notna(rv60.at[date, ticker]) else np.nan
            records.append({
                "date": date,
                "secid": ticker,
                "rs_rank": rank,
                "formation_return_240": float(scores.loc[ticker]),
                "rv60": rv_value,
                "rv_quintile": quintiles.get(ticker),
                "missing_rv": ticker not in quintiles,
                "pit_cohort_size": int(len(tickers)),
                "rv_cohort_size": int(len(cohort_rv)),
            })
    return pd.DataFrame.from_records(records)


def fixed_rebalance_dates(signals: pd.DataFrame, calendar: pd.DatetimeIndex, interval: int) -> list[pd.Timestamp]:
    if signals.empty:
        raise ValueError("No valid RS TOP10 formation dates were found.")
    first_date = signals["date"].min()
    first_position = calendar.get_loc(first_date)
    return [calendar[position] for position in range(first_position, len(calendar), interval)]
