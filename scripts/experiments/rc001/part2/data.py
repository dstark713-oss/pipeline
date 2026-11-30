"""Load PIT TOP50 prices and construct adjacent-session returns and past RV."""

import numpy as np
import pandas as pd


def load_panel(path):
    data = pd.read_parquet(
        path,
        columns=["tradedate", "secid", "adjusted_close", "bar_available"],
    )
    data["tradedate"] = pd.to_datetime(data["tradedate"], errors="coerce")
    data["secid"] = data["secid"].astype(str).str.upper()
    data["adjusted_close"] = pd.to_numeric(
        data["adjusted_close"], errors="coerce"
    )
    data["bar_available"] = pd.to_numeric(
        data["bar_available"], errors="coerce"
    )
    data = data.dropna(subset=["tradedate", "secid"])
    data = data.sort_values(["tradedate", "secid"])

    if data.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate security/date rows in the input panel.")

    dates = pd.DatetimeIndex(sorted(data["tradedate"].unique()))
    prices = data.pivot(
        index="tradedate", columns="secid", values="adjusted_close"
    ).reindex(dates)
    available = data.pivot(
        index="tradedate", columns="secid", values="bar_available"
    ).reindex(dates).fillna(0).eq(1)

    valid_pair = (
        available
        & available.shift(1, fill_value=False)
        & prices.gt(0)
        & prices.shift(1).gt(0)
    )
    returns = np.log(prices / prices.shift(1)).where(valid_pair)
    returns = returns.iloc[1:]
    available = available.reindex(returns.index)

    return returns, available


def build_signal_table(returns, available, formation_window):
    """Past RV ends at t; all ranks are cross-sectional and PIT at t."""
    squared = returns.pow(2)
    past_rv = np.sqrt(squared.rolling(formation_window).sum())

    records = []
    for date in returns.index:
        valid = (
            available.loc[date]
            & past_rv.loc[date].notna()
            & past_rv.loc[date].gt(0)
        )
        values = past_rv.loc[date, valid]
        if len(values) < 10:
            continue

        # Average ranks avoid arbitrary ticker-order tie breaking.
        ranks = values.rank(method="average", pct=True)
        for ticker, rv in values.items():
            records.append(
                {
                    "date": date,
                    "secid": ticker,
                    "past_rv": float(rv),
                    "rv_percentile": float(ranks.loc[ticker]),
                }
            )

    return pd.DataFrame.from_records(records)
