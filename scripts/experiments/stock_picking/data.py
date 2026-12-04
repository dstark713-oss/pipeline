from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .config import BOARDS, BOARD_PRIORITY, SUSPENSION_END, SUSPENSION_START


PANEL_COLUMNS = {
    "tradedate", "secid", "rank", "universe_size",
    "adjusted_close", "bar_available",
}


def load_panel(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Existing PIT TOP50 panel not found: {path}")
    panel = pd.read_parquet(path)
    missing = PANEL_COLUMNS - set(panel.columns)
    if missing:
        raise ValueError(f"PIT panel is missing required columns: {sorted(missing)}")
    panel = panel.copy()
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()
    panel["adjusted_close"] = pd.to_numeric(panel["adjusted_close"], errors="coerce")
    panel["bar_available"] = pd.to_numeric(panel["bar_available"], errors="coerce")
    panel = panel.dropna(subset=["tradedate", "secid"])
    panel = panel.sort_values(["tradedate", "rank", "secid"]).reset_index(drop=True)
    if panel.empty or panel.duplicated(["tradedate", "secid"]).any():
        raise ValueError("PIT panel is empty or contains duplicate date/security rows.")
    return panel


def load_price_history(
    database: Path,
    tickers: list[str],
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    """Read only the required securities from the existing adjusted DB; never writes."""
    if not database.exists():
        raise FileNotFoundError(f"Existing adjusted database not found: {database}")
    tickers = sorted({str(t).upper() for t in tickers})
    if not tickers:
        raise ValueError("No securities supplied for targeted price lookup.")

    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        columns = {
            row[1].lower(): row[1]
            for row in conn.execute('PRAGMA table_info("adjusted_daily_bars")')
        }
        required = {
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        }
        missing = required - set(columns)
        if missing:
            raise RuntimeError(f"adjusted_daily_bars is missing columns: {sorted(missing)}")

        ticker_marks = ",".join("?" for _ in tickers)
        board_marks = ",".join("?" for _ in BOARDS)
        selected = [
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        ]
        select_sql = ", ".join(f'"{columns[name]}" AS "{name}"' for name in selected)
        start = pd.Timestamp(start_date).strftime("%Y-%m-%d")
        end = pd.Timestamp(end_date).strftime("%Y-%m-%d")

        bars = pd.read_sql_query(
            f'SELECT {select_sql} FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND tradedate <= ? '
            f'AND boardid IN ({board_marks}) AND secid IN ({ticker_marks}) '
            'ORDER BY tradedate, secid, boardid',
            conn,
            params=[start, end, *BOARDS, *tickers],
        )
        calendar_frame = pd.read_sql_query(
            f'SELECT DISTINCT tradedate FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND tradedate <= ? AND boardid IN ({board_marks}) '
            'ORDER BY tradedate',
            conn,
            params=[start, end, *BOARDS],
        )

    if calendar_frame.empty:
        raise ValueError("No source-calendar sessions found in requested date range.")
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["boardid"] = bars["boardid"].astype(str).str.upper()
    bars["tradedate"] = pd.to_datetime(bars["tradedate"], errors="coerce")
    price_cols = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_cols:
        bars[column] = pd.to_numeric(bars[column], errors="coerce")
    bars = bars.dropna(subset=["secid", "boardid", "tradedate"])
    if bars.duplicated(["secid", "tradedate", "boardid"]).any():
        raise ValueError("Duplicate security/date/board observations in adjusted DB.")

    bars = bars.loc[
        ~bars["tradedate"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()
    bars["_valid_ohlc"] = bars[price_cols].notna().all(axis=1)
    bars["_priority"] = bars["boardid"].map(BOARD_PRIORITY).fillna(999)
    bars = bars.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_priority", "boardid"],
        ascending=[True, True, False, True, True],
        kind="mergesort",
    )
    chosen = bars.drop_duplicates(["secid", "tradedate"], keep="first")
    close = chosen.pivot(index="tradedate", columns="secid", values="adjusted_close")
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[
        (calendar < pd.Timestamp(SUSPENSION_START))
        | (calendar > pd.Timestamp(SUSPENSION_END))
    ]
    close = close.reindex(index=calendar, columns=tickers)
    close = close.where(close > 0)
    return close, calendar


def validate_adjusted_database(path: Path) -> set[str]:
    """Check the existing SQLite source schema without loading price history."""
    if not path.exists():
        raise FileNotFoundError(f"Existing adjusted database not found: {path}")
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        columns = {
            row[1].lower()
            for row in conn.execute('PRAGMA table_info("adjusted_daily_bars")')
        }
    required = {
        "secid", "tradedate", "boardid", "adjusted_open",
        "adjusted_high", "adjusted_low", "adjusted_close",
    }
    missing = required - columns
    if missing:
        raise RuntimeError(f"adjusted_daily_bars is missing columns: {sorted(missing)}")
    return columns
