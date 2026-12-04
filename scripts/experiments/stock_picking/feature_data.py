from __future__ import annotations

from pathlib import Path
import pandas as pd

from .config import ADJUSTED_DB_PATH, PANEL_PATH
from .data import load_panel, load_price_history

FEATURE_LOOKBACK_CALENDAR_DAYS = 600


def load_feature_inputs(panel_path: Path = PANEL_PATH, adjusted_db_path: Path = ADJUSTED_DB_PATH):
    """Load existing PIT panel and targeted read-only adjusted-price history."""
    panel = load_panel(panel_path)
    tickers = sorted(panel["secid"].astype(str).str.upper().unique().tolist())
    start = panel["tradedate"].min() - pd.Timedelta(days=FEATURE_LOOKBACK_CALENDAR_DAYS)
    end = panel["tradedate"].max()
    close, calendar = load_price_history(adjusted_db_path, tickers, start, end)
    return panel, close, calendar
