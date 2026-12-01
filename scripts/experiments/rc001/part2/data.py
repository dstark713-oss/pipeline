"""Load full adjusted prices, mark stale quotes, and infer terminal delistings."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DELISTING_GRACE_SESSIONS, FORMATION_WINDOW

APPROVED_BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = pd.Timestamp("2022-02-28")
SUSPENSION_END = pd.Timestamp("2022-03-23")
SOURCE_WARMUP_START = "2004-01-01"


def _read_pit_membership(panel_path: Path) -> tuple[pd.DataFrame, pd.Timestamp]:
    panel = pd.read_parquet(panel_path, columns=["tradedate", "secid", "bar_available"])
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()
    panel["bar_available"] = pd.to_numeric(panel["bar_available"], errors="coerce")
    panel = panel.dropna(subset=["tradedate", "secid"]).copy()

    if panel.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate security/date rows in PIT membership panel.")

    membership = panel.loc[panel["bar_available"].eq(1), ["tradedate", "secid"]]
    membership = membership.drop_duplicates()
    if membership.empty:
        raise ValueError("PIT panel contains no rows with bar_available=1.")
    return membership, pd.Timestamp(panel["tradedate"].min())


def _load_full_adjusted_prices(
    database_path: Path,
    end_date: pd.Timestamp,
) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    if not database_path.exists():
        raise FileNotFoundError(f"Adjusted source database not found: {database_path}")

    query = """
        SELECT secid, tradedate, boardid,
               adjusted_open, adjusted_high, adjusted_low, adjusted_close
        FROM adjusted_daily_bars
        WHERE tradedate >= ? AND tradedate <= ?
          AND boardid IN (?, ?)
          AND secid NOT IN (?, ?, ?)
        ORDER BY tradedate, secid, boardid
    """
    params = [
        SOURCE_WARMUP_START, end_date.strftime("%Y-%m-%d"),
        *APPROVED_BOARDS, *EXCLUDED_TICKERS,
    ]
    with sqlite3.connect(database_path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        source = pd.read_sql_query(query, conn, params=params)

    if source.empty:
        raise ValueError("No adjusted_daily_bars rows found for the requested period.")

    source["secid"] = source["secid"].astype(str).str.upper()
    source["boardid"] = source["boardid"].astype(str).str.upper()
    source["tradedate"] = pd.to_datetime(source["tradedate"], errors="coerce")
    price_columns = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_columns:
        source[column] = pd.to_numeric(source[column], errors="coerce")
    source = source.dropna(subset=["secid", "tradedate", "boardid"]).copy()
    source = source.loc[
        ~source["tradedate"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()

    if source.duplicated(["secid", "tradedate", "boardid"]).any():
        raise ValueError("Duplicate SECID/date/board rows in adjusted_daily_bars.")

    source["_valid_ohlc"] = source[price_columns].notna().all(axis=1)
    source["_board_priority"] = source["boardid"].map(BOARD_PRIORITY)
    source = source.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_board_priority", "boardid"],
        ascending=[True, True, False, True, True],
        kind="mergesort",
    )
    source = source.drop_duplicates(["secid", "tradedate"], keep="first")
    source["price_available"] = (
        source["adjusted_close"].notna() & source["adjusted_close"].gt(0)
    )

    prices = source.pivot(index="tradedate", columns="secid", values="adjusted_close")
    available = source.pivot(
        index="tradedate", columns="secid", values="price_available"
    ).fillna(False).astype(bool)

    calendar_query = """
        SELECT DISTINCT tradedate
        FROM adjusted_daily_bars
        WHERE tradedate >= ? AND tradedate <= ? AND boardid IN (?, ?)
        ORDER BY tradedate
    """
    with sqlite3.connect(database_path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        calendar_frame = pd.read_sql_query(
            calendar_query, conn,
            params=[SOURCE_WARMUP_START, end_date.strftime("%Y-%m-%d"), *APPROVED_BOARDS],
        )
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[
        (calendar < SUSPENSION_START) | (calendar > SUSPENSION_END)
    ]

    prices = prices.reindex(calendar)
    available = available.reindex(index=calendar, columns=prices.columns).fillna(False)
    prices = prices.where(available)
    return prices, calendar


def mark_prices_and_returns(
    prices: pd.DataFrame,
    delisting_grace_sessions: int = DELISTING_GRACE_SESSIONS,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Carry last close across pauses; infer terminal zero recovery after a long final gap.

    A security is treated as delisted only if its last valid observation is
    followed by at least the configured number of market sessions without any
    later valid observation before sample end. The zero is booked on the
    grace-period boundary. A later resumption means the earlier gap was a pause.
    """
    if delisting_grace_sessions < 1:
        raise ValueError("delisting_grace_sessions must be positive.")

    observed = prices.notna() & prices.gt(0)
    marked = prices.where(observed).ffill()
    delisted = pd.DataFrame(False, index=prices.index, columns=prices.columns)

    final_position = len(prices.index) - 1
    for ticker in prices.columns:
        positions = np.flatnonzero(observed[ticker].to_numpy())
        if positions.size == 0:
            continue
        last_observed = int(positions[-1])
        terminal_position = last_observed + delisting_grace_sessions
        if terminal_position <= final_position:
            column_position = marked.columns.get_loc(ticker)
            marked.iloc[terminal_position:, column_position] = 0.0
            delisted.iloc[terminal_position:, column_position] = True

    stale = marked.gt(0) & ~observed
    simple_returns = marked.pct_change(fill_method=None)
    already_zero = marked.eq(0) & marked.shift(1).eq(0)
    simple_returns = simple_returns.mask(already_zero, 0.0)
    return marked, simple_returns, stale, delisted


def load_panel(
    panel_path: Path,
    source_database_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return simple returns, raw availability, PIT membership, RV, stale and delisted flags."""
    membership, panel_start = _read_pit_membership(panel_path)
    prices, _ = _load_full_adjusted_prices(
        source_database_path, membership["tradedate"].max()
    )

    # RV keeps the strict adjacent-observation rule; only portfolio marking carries prices.
    valid_pair = (
        prices.gt(0) & prices.shift(1).gt(0)
        & prices.notna() & prices.shift(1).notna()
    )
    adjacent_log_returns = np.log(prices / prices.shift(1)).where(valid_pair)
    past_rv = np.sqrt(
        adjacent_log_returns.pow(2).rolling(
            FORMATION_WINDOW, min_periods=FORMATION_WINDOW
        ).sum()
    )

    _, simple_returns, stale, delisted = mark_prices_and_returns(prices)
    available = prices.notna()
    simulation_mask = simple_returns.index >= panel_start
    return (
        simple_returns.loc[simulation_mask],
        available.loc[simulation_mask],
        membership,
        past_rv.loc[simulation_mask],
        stale.loc[simulation_mask],
        delisted.loc[simulation_mask],
    )


def build_signal_table(
    returns: pd.DataFrame,
    available: pd.DataFrame,
    membership: pd.DataFrame,
    past_rv: pd.DataFrame,
) -> pd.DataFrame:
    """Restrict the formation cross-section to PIT members with current prices and RV."""
    membership_by_date = {
        date: group["secid"].tolist()
        for date, group in membership.groupby("tradedate", sort=True)
    }
    records = []
    for date, tickers in membership_by_date.items():
        if date not in returns.index:
            continue
        eligible = [
            ticker for ticker in tickers
            if ticker in past_rv.columns
            and bool(available.at[date, ticker])
            and pd.notna(past_rv.at[date, ticker])
            and past_rv.at[date, ticker] > 0
        ]
        if len(eligible) < 10:
            continue
        values = past_rv.loc[date, eligible]
        ranks = values.rank(method="average", pct=True)
        for ticker in eligible:
            records.append({
                "date": date,
                "secid": ticker,
                "past_rv": float(values.loc[ticker]),
                "rv_percentile": float(ranks.loc[ticker]),
            })
    return pd.DataFrame.from_records(
        records, columns=["date", "secid", "past_rv", "rv_percentile"]
    )


def build_delisting_event_table(
    available: pd.DataFrame,
    delisted: pd.DataFrame,
) -> pd.DataFrame:
    """Return one auditable row per inferred terminal disappearance."""
    records = []
    for ticker in delisted.columns:
        event_dates = delisted.index[delisted[ticker]]
        if event_dates.empty:
            continue
        event_date = event_dates[0]
        prior_observations = available.index[
            available[ticker] & (available.index < event_date)
        ]
        if len(prior_observations) == 0:
            continue
        last_valid_date = prior_observations[-1]
        records.append({
            "secid": ticker,
            "last_valid_date": last_valid_date,
            "inferred_delisting_date": event_date,
            "grace_market_sessions": DELISTING_GRACE_SESSIONS,
            "recovery_value": 0.0,
        })
    return pd.DataFrame.from_records(
        records,
        columns=[
            "secid", "last_valid_date", "inferred_delisting_date",
            "grace_market_sessions", "recovery_value",
        ],
    )
