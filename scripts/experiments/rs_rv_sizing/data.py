from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BOARDS, EXCLUDED_TICKERS, SUSPENSION_END, SUSPENSION_START, DELISTING_GRACE_SESSIONS


def load_membership(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"PIT TOP50 membership not found: {path}")
    frame = pd.read_parquet(path, columns=["tradedate", "secid", "value_60d"])
    frame["tradedate"] = pd.to_datetime(frame["tradedate"], errors="coerce")
    frame["secid"] = frame["secid"].astype(str).str.upper()
    frame = frame.dropna(subset=["tradedate", "secid"])
    frame = frame.loc[~frame["secid"].isin(EXCLUDED_TICKERS)]
    frame = frame.sort_values(["tradedate", "secid"]).reset_index(drop=True)
    if frame.empty or frame.duplicated(["tradedate", "secid"]).any():
        raise ValueError("PIT membership is empty or contains duplicate SECID/date rows.")
    return frame


def load_adjusted_prices(
    database: Path, tickers: list[str], end_date: pd.Timestamp
) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    if not database.exists():
        raise FileNotFoundError(f"Adjusted-price database not found: {database}")
    if not tickers:
        raise ValueError("No PIT TOP50 tickers supplied.")

    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        columns = {row[1].lower(): row[1] for row in conn.execute('PRAGMA table_info("adjusted_daily_bars")')}
        required = {"secid", "tradedate", "boardid", "adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"}
        missing = required - set(columns)
        if missing:
            raise RuntimeError(f"adjusted_daily_bars missing columns: {sorted(missing)}")
        board_marks = ",".join("?" for _ in BOARDS)
        ticker_marks = ",".join("?" for _ in tickers)
        excluded_marks = ",".join("?" for _ in EXCLUDED_TICKERS)
        fields = ["secid", "tradedate", "boardid", "adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
        select = ", ".join(f'"{columns[name]}" AS "{name}"' for name in fields)
        bars = pd.read_sql_query(
            f'SELECT {select} FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND tradedate <= ? AND boardid IN ({board_marks}) '
            f'AND secid IN ({ticker_marks}) AND secid NOT IN ({excluded_marks}) '
            "ORDER BY tradedate, secid, boardid",
            conn,
            params=["2004-01-01", pd.Timestamp(end_date).strftime("%Y-%m-%d"), *BOARDS, *tickers, *EXCLUDED_TICKERS],
        )
        calendar_frame = pd.read_sql_query(
            f'SELECT DISTINCT tradedate FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND tradedate <= ? AND boardid IN ({board_marks}) ORDER BY tradedate',
            conn,
            params=["2004-01-01", pd.Timestamp(end_date).strftime("%Y-%m-%d"), *BOARDS],
        )

    if bars.empty or calendar_frame.empty:
        raise ValueError("No adjusted prices or source-calendar sessions were found.")
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["boardid"] = bars["boardid"].astype(str).str.upper()
    bars["tradedate"] = pd.to_datetime(bars["tradedate"], errors="coerce")
    price_columns = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_columns:
        bars[column] = pd.to_numeric(bars[column], errors="coerce")
    bars = bars.dropna(subset=["secid", "boardid", "tradedate"])
    if bars.duplicated(["secid", "tradedate", "boardid"]).any():
        raise ValueError("Duplicate SECID/date/board rows in adjusted_daily_bars.")

    bars = bars.loc[~bars["tradedate"].between(SUSPENSION_START, SUSPENSION_END)].copy()
    bars["_valid_ohlc"] = bars[price_columns].notna().all(axis=1)
    bars["_board_priority"] = bars["boardid"].map({"TQBR": 0, "EQBR": 1}).fillna(999)
    bars = bars.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_board_priority", "boardid"],
        ascending=[True, True, False, True, True], kind="mergesort",
    )
    chosen = bars.drop_duplicates(["secid", "tradedate"], keep="first")
    close = chosen.pivot(index="tradedate", columns="secid", values="adjusted_close")
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[(calendar < pd.Timestamp(SUSPENSION_START)) | (calendar > pd.Timestamp(SUSPENSION_END))]
    close = close.reindex(index=calendar, columns=tickers).where(lambda values: values > 0)
    return close, calendar


def build_adjacent_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    previous = prices.shift(1)
    valid = prices.notna() & previous.notna() & prices.gt(0) & previous.gt(0)
    return np.log(prices / previous).where(valid)


def mark_portfolio_returns(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Use established RC-001 marking: carry pauses, then zero recovery after terminal gap."""
    observed = prices.notna() & prices.gt(0)
    marked = prices.ffill()
    terminal = pd.DataFrame(False, index=prices.index, columns=prices.columns)
    last_position = len(prices.index) - 1
    for ticker in prices.columns:
        observed_positions = np.flatnonzero(observed[ticker].to_numpy())
        if not len(observed_positions):
            continue
        terminal_start = int(observed_positions[-1]) + DELISTING_GRACE_SESSIONS
        if terminal_start <= last_position:
            marked.iloc[terminal_start:, marked.columns.get_loc(ticker)] = 0.0
            terminal.iloc[terminal_start:, terminal.columns.get_loc(ticker)] = True
    returns = marked.pct_change(fill_method=None)
    returns = returns.mask(marked.eq(0) & marked.shift(1).eq(0), 0.0)
    stale = marked.gt(0) & ~observed
    return returns, stale, terminal
