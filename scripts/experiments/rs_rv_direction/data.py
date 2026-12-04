from __future__ import annotations

from pathlib import Path
import pandas as pd

from scripts.experiments.rs_rv_sizing.data import (
    load_membership, load_adjusted_prices, build_adjacent_log_returns, mark_portfolio_returns,
)


def load_inputs(database: Path, membership_path: Path):
    membership = load_membership(membership_path)
    tickers = sorted(membership["secid"].unique().tolist())
    prices, calendar = load_adjusted_prices(database, tickers, membership["tradedate"].max())
    returns = build_adjacent_log_returns(prices)
    marked_returns, stale, terminal = mark_portfolio_returns(prices)
    return membership, prices, returns, marked_returns, stale, terminal, calendar
