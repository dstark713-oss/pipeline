from pathlib import Path
import pandas as pd
from scripts.experiments.rs_rv_sizing.data import load_membership, load_adjusted_prices, build_adjacent_log_returns

def load_inputs(database: Path, membership_path: Path):
    """Reuse established read-only source loader and price-selection policy."""
    membership = load_membership(membership_path)
    tickers = sorted(membership["secid"].unique().tolist())
    # Include forward endpoints for the longest H=60 target when source data exist.
    query_end = membership["tradedate"].max() + pd.Timedelta(days=180)
    prices, calendar = load_adjusted_prices(database, tickers, query_end)
    returns = build_adjacent_log_returns(prices)
    return membership, prices, returns, calendar
