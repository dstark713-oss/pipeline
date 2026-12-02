"""Read-only loading and source-contract handling for DM-002 Part 1."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BOARDS, BOARD_PRIORITY, EXCLUDED_TICKERS, SOURCE_START, SUSPENSION_END, SUSPENSION_START, TABLE


def _readonly_connection(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    connection.execute("PRAGMA query_only = ON")
    return connection


def load_membership(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"PIT TOP50 membership not found: {path}")
    frame = pd.read_parquet(path, columns=["tradedate", "secid"])
    frame["tradedate"] = pd.to_datetime(frame["tradedate"], errors="coerce")
    frame["secid"] = frame["secid"].astype(str).str.upper()
    frame = frame.dropna(subset=["tradedate", "secid"]).copy()
    frame = frame.loc[~frame["secid"].isin(EXCLUDED_TICKERS)]
    frame = frame.sort_values(["tradedate", "secid"]).reset_index(drop=True)
    if frame.empty:
        raise ValueError("PIT TOP50 membership is empty.")
    if frame.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate (tradedate, secid) membership rows.")
    return frame


def load_source_matrices(database_path: Path, membership: pd.DataFrame):
    """Load full price/activity history for the union of PIT constituents."""
    if not database_path.exists():
        raise FileNotFoundError(f"Adjusted MOEX database not found: {database_path}")
    tickers = sorted(membership["secid"].unique().tolist())
    ticker_marks = ",".join("?" for _ in tickers)
    board_marks = ",".join("?" for _ in BOARDS)
    excluded_marks = ",".join("?" for _ in EXCLUDED_TICKERS)
    query = f"""
        SELECT secid, tradedate, boardid, adjusted_open, adjusted_high,
               adjusted_low, adjusted_close, value
        FROM "{TABLE}"
        WHERE tradedate >= ? AND boardid IN ({board_marks})
          AND secid IN ({ticker_marks}) AND secid NOT IN ({excluded_marks})
        ORDER BY tradedate, secid, boardid
    """
    params = [SOURCE_START, *BOARDS, *tickers, *EXCLUDED_TICKERS]
    calendar_query = f"""
        SELECT DISTINCT tradedate FROM "{TABLE}"
        WHERE tradedate >= ? AND boardid IN ({board_marks}) ORDER BY tradedate
    """
    with _readonly_connection(database_path) as connection:
        columns = {row[1].lower() for row in connection.execute(f'PRAGMA table_info("{TABLE}")')}
        required = {"secid", "tradedate", "boardid", "adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close", "value"}
        missing = required - columns
        if missing:
            raise RuntimeError(f"Missing columns in {TABLE}: {sorted(missing)}")
        source = pd.read_sql_query(query, connection, params=params)
        calendar_frame = pd.read_sql_query(calendar_query, connection, params=[SOURCE_START, *BOARDS])
    if source.empty or calendar_frame.empty:
        raise RuntimeError("Adjusted database returned no source rows or calendar dates.")

    source["secid"] = source["secid"].astype(str).str.upper()
    source["boardid"] = source["boardid"].astype(str).str.upper()
    source["tradedate"] = pd.to_datetime(source["tradedate"], errors="coerce")
    numeric = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close", "value"]
    for column in numeric:
        source[column] = pd.to_numeric(source[column], errors="coerce")
    source = source.dropna(subset=["secid", "boardid", "tradedate"]).copy()
    source = source.loc[~source["tradedate"].between(SUSPENSION_START, SUSPENSION_END)].copy()
    if source.duplicated(["secid", "tradedate", "boardid"]).any():
        raise RuntimeError("Duplicate SECID/date/board source rows; refusing aggregation.")
    if source["value"].isna().any():
        raise RuntimeError("NULL VALUE in source activity rows.")
    if (source["value"] < 0).any():
        raise RuntimeError("Negative VALUE in source activity rows.")

    activity = source.groupby(["tradedate", "secid"], as_index=False).agg(
        value=("value", "sum")
    )
    value = activity.pivot(index="tradedate", columns="secid", values="value").reindex(columns=tickers)
    # Missing rows after first observation mean zero recorded activity, as in the TOP50 builder.
    for ticker in tickers:
        first_observation = value[ticker].first_valid_index()
        if first_observation is not None:
            value.loc[first_observation:, ticker] = value.loc[first_observation:, ticker].fillna(0.0)

    prices = source.copy()
    price_fields = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    prices["_valid_ohlc"] = prices[price_fields].notna().all(axis=1).astype("int8")
    prices["_board_priority"] = prices["boardid"].map(BOARD_PRIORITY).fillna(999)
    prices = prices.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_board_priority", "boardid"],
        ascending=[True, True, False, True, True], kind="mergesort",
    ).drop_duplicates(["secid", "tradedate"], keep="first")
    close = prices.pivot(index="tradedate", columns="secid", values="adjusted_close")
    close = close.reindex(columns=tickers).where(lambda frame: frame > 0)

    calendar = pd.DatetimeIndex(pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()).sort_values()
    calendar = calendar[(calendar < pd.Timestamp(SUSPENSION_START)) | (calendar > pd.Timestamp(SUSPENSION_END))]
    value = value.reindex(index=calendar, columns=tickers).sort_index()
    # Reindexing introduces calendar rows; preserve the builder rule on the full calendar.
    for ticker in tickers:
        first_observation = value[ticker].first_valid_index()
        if first_observation is not None:
            value.loc[first_observation:, ticker] = value.loc[first_observation:, ticker].fillna(0.0)
    close = close.reindex(index=calendar, columns=tickers).sort_index()
    metadata = {
        "database_path": str(database_path), "source_table": TABLE,
        "pit_tickers": len(tickers), "source_rows": int(len(source)),
        "calendar_sessions": int(len(calendar)),
        "calendar_start": str(calendar.min().date()), "calendar_end": str(calendar.max().date()),
        "activity_board_policy": "sum VALUE across TQBR/EQBR",
        "price_board_policy": "complete adjusted OHLC preferred; then TQBR; then EQBR",
        "missing_activity_policy": "zero after first source observation; unknown before first observation",
    }
    return close, value, calendar, metadata


def build_log_returns(close: pd.DataFrame) -> pd.DataFrame:
    previous = close.shift(1)
    valid = close.notna() & previous.notna() & close.gt(0) & previous.gt(0)
    result = np.log(close / previous).where(valid)
    return result.replace([np.inf, -np.inf], np.nan)


def build_future_returns(returns: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """At t, sum exactly adjacent returns t+1 through t+H."""
    if horizon < 1:
        raise ValueError("horizon must be positive")
    return returns.shift(-1).rolling(window=horizon, min_periods=horizon).sum().shift(-(horizon - 1))
