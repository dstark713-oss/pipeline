from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

TABLE = "adjusted_daily_bars"
BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = pd.Timestamp("2022-02-28")
SUSPENSION_END = pd.Timestamp("2022-03-23")
DATA_START = "2004-01-01"
WINDOWS = (20, 60, 120, 240)
HORIZONS = (5, 20, 60)
PERIODS = (
    ("2005_2012", "2005-01-01", "2012-12-31"),
    ("2013_2019", "2013-01-01", "2019-12-31"),
    ("2020_2026", "2020-01-01", "2026-12-31"),
)


def readonly_connection(path: Path) -> sqlite3.Connection:
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.execute("PRAGMA query_only = ON")
    return connection


def load_inputs(db_path: Path, membership_path: Path):
    if not db_path.exists():
        raise FileNotFoundError(f"Adjusted MOEX database not found: {db_path}")
    if not membership_path.exists():
        raise FileNotFoundError(f"PIT membership not found: {membership_path}")

    membership = pd.read_parquet(
        membership_path, columns=["tradedate", "secid", "value_60d"]
    )
    membership["tradedate"] = pd.to_datetime(membership["tradedate"], errors="coerce")
    membership["secid"] = membership["secid"].astype(str).str.upper()
    membership["value_60d"] = pd.to_numeric(membership["value_60d"], errors="coerce")
    membership = membership.dropna(subset=["tradedate", "secid"])
    membership = membership.loc[~membership["secid"].isin(EXCLUDED_TICKERS)]
    membership = membership.sort_values(["tradedate", "secid"]).reset_index(drop=True)
    if membership.empty or membership.duplicated(["tradedate", "secid"]).any():
        raise ValueError("PIT membership is empty or has duplicate date/SECID rows.")

    tickers = sorted(membership["secid"].unique().tolist())
    with readonly_connection(db_path) as connection:
        columns = {
            row[1].lower(): row[1]
            for row in connection.execute(f'PRAGMA table_info("{TABLE}")')
        }
        required = {
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        }
        missing = required - set(columns)
        if missing:
            raise RuntimeError(f"Missing columns in {TABLE}: {sorted(missing)}")

        marks_boards = ",".join("?" for _ in BOARDS)
        marks_tickers = ",".join("?" for _ in tickers)
        marks_excluded = ",".join("?" for _ in EXCLUDED_TICKERS)
        fields = [
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        ]
        select_sql = ", ".join(f'"{columns[c]}" AS "{c}"' for c in fields)
        bars = pd.read_sql_query(
            f"""SELECT {select_sql} FROM "{TABLE}"
                WHERE tradedate >= ? AND boardid IN ({marks_boards})
                  AND secid IN ({marks_tickers}) AND secid NOT IN ({marks_excluded})
                ORDER BY tradedate, secid, boardid""",
            connection,
            params=[DATA_START, *BOARDS, *tickers, *EXCLUDED_TICKERS],
        )
        calendar_frame = pd.read_sql_query(
            f"""SELECT DISTINCT tradedate FROM "{TABLE}"
                WHERE tradedate >= ? AND boardid IN ({marks_boards})
                ORDER BY tradedate""",
            connection, params=[DATA_START, *BOARDS],
        )

    if bars.empty or calendar_frame.empty:
        raise RuntimeError("Adjusted database returned no bars or calendar dates.")
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["boardid"] = bars["boardid"].astype(str).str.upper()
    bars["tradedate"] = pd.to_datetime(bars["tradedate"], errors="coerce")
    price_fields = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_fields:
        bars[column] = pd.to_numeric(bars[column], errors="coerce")
    bars = bars.dropna(subset=["secid", "boardid", "tradedate"]).copy()
    if bars.duplicated(["secid", "tradedate", "boardid"]).any():
        raise RuntimeError("Duplicate SECID/date/board rows; refusing silent aggregation.")

    bars = bars.loc[
        ~bars["tradedate"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[
        (calendar < SUSPENSION_START) | (calendar > SUSPENSION_END)
    ]

    bars["_valid_ohlc"] = bars[price_fields].notna().all(axis=1).astype("int8")
    bars["_priority"] = bars["boardid"].map(BOARD_PRIORITY).fillna(999)
    bars = bars.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_priority", "boardid"],
        ascending=[True, True, False, True, True], kind="mergesort",
    )
    selected = bars.drop_duplicates(["secid", "tradedate"], keep="first")
    close = selected.pivot(
        index="tradedate", columns="secid", values="adjusted_close"
    ).reindex(index=calendar, columns=tickers).sort_index()
    present = (
        selected.assign(_present=True)
        .pivot(index="tradedate", columns="secid", values="_present")
        .reindex(index=calendar, columns=tickers)
        .fillna(False)
        .astype(bool)
    )
    close = close.where(close > 0)

    absent_membership_dates = pd.DatetimeIndex(
        membership["tradedate"].unique()
    ).difference(calendar)
    if len(absent_membership_dates):
        raise RuntimeError("PIT membership dates are absent from the source calendar.")

    meta = {
        "membership_rows": int(len(membership)),
        "membership_dates": int(membership["tradedate"].nunique()),
        "membership_tickers": int(membership["secid"].nunique()),
        "calendar_sessions": int(len(calendar)),
        "calendar_start": str(calendar.min().date()),
        "calendar_end": str(calendar.max().date()),
        "selected_price_rows": int(len(selected)),
        "board_policy": "TQBR preferred; EQBR fallback; complete adjusted OHLC preferred",
        "excluded_tickers": list(EXCLUDED_TICKERS),
        "suspension_excluded": [str(SUSPENSION_START.date()), str(SUSPENSION_END.date())],
    }
    return membership, close, present, calendar, meta


def future_rolling_sum(returns: pd.DataFrame, horizon: int) -> pd.DataFrame:
    return (
        returns.shift(-1).iloc[::-1]
        .rolling(window=horizon, min_periods=horizon)
        .sum()
        .iloc[::-1]
    )


def future_rolling_count(values: pd.DataFrame, horizon: int) -> pd.DataFrame:
    return (
        values.shift(-1).iloc[::-1]
        .rolling(window=horizon, min_periods=horizon)
        .sum()
        .iloc[::-1]
    )


def assign_quintiles(scores: np.ndarray, secids: np.ndarray) -> np.ndarray:
    order = np.lexsort((secids.astype(str), scores))
    labels = np.empty(len(scores), dtype=np.int8)
    labels[order] = np.minimum(np.arange(len(scores)) * 5 // len(scores) + 1, 5)
    return labels


def period_name(date: pd.Timestamp) -> str:
    for name, start, end in PERIODS:
        if pd.Timestamp(start) <= date <= pd.Timestamp(end):
            return name
    return "outside_defined_periods"
