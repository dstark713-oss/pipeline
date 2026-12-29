from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BOARDS, BOARD_PRIORITY, SUSPENSION_END, SUSPENSION_START

HOLD_SESSIONS = 20
TOP_N = 10
PANEL_N = 50
OOS_FOLDS = ("wf1", "wf2", "wf3", "wf4")
COST_BPS = (0, 5, 10, 25, 50)
DELISTING_GRACE_SESSIONS = 60
STRATEGIES = ("ridge_top10", "frozen_rs_top10", "pit_top50_equal")


def _require_columns(frame: pd.DataFrame, columns: set[str], label: str) -> None:
    missing = columns - set(frame.columns)
    if missing:
        raise ValueError(f"{label} missing required columns: {sorted(missing)}")


def _top_weights(frame: pd.DataFrame, score_column: str, top_n: int = TOP_N) -> dict[str, float]:
    work = frame[["secid", score_column]].copy()
    work["secid"] = work["secid"].astype(str).str.upper()
    work[score_column] = pd.to_numeric(work[score_column], errors="coerce")
    work = work.replace([np.inf, -np.inf], np.nan).dropna(subset=[score_column])
    if work["secid"].duplicated().any():
        raise ValueError("Duplicate SECID within a formation-date signal.")
    if len(work) < top_n:
        raise ValueError(f"Signal cohort has {len(work)} valid names; at least {top_n} required.")
    selected = work.sort_values(
        [score_column, "secid"], ascending=[False, True], kind="mergesort"
    ).head(top_n)
    return {row.secid: 1.0 / top_n for row in selected.itertuples(index=False)}


def prepare_oos_signals(
    predictions: pd.DataFrame,
    features: pd.DataFrame,
    panel: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    top_n: int = TOP_N,
) -> tuple[dict[pd.Timestamp, dict[str, float]], dict[pd.Timestamp, dict[str, float]],
           dict[pd.Timestamp, dict[str, float]], dict]:
    """Build Ridge, matched frozen-RS and broad PIT signals without using target_value."""
    _require_columns(
        predictions,
        {"formation_date", "secid", "horizon", "target", "fold_id", "algorithm", "prediction"},
        "Stage 4 predictions",
    )
    _require_columns(features, {"formation_date", "secid", "reference_rs_240_60_rank"}, "Stage 2 features")
    _require_columns(panel, {"tradedate", "secid"}, "PIT panel")

    if top_n <= 0 or top_n > PANEL_N:
        raise ValueError(f"top_n must be between 1 and {PANEL_N}.")
    pred = predictions.copy()
    pred["formation_date"] = pd.to_datetime(pred["formation_date"], errors="coerce")
    if pred["formation_date"].isna().any() or pred["secid"].isna().any():
        raise ValueError("Stage 4 predictions contain missing formation dates or SECIDs.")
    pred["secid"] = pred["secid"].astype(str).str.upper()
    if pred["secid"].str.len().eq(0).any():
        raise ValueError("Stage 4 predictions contain empty SECIDs.")
    pred["fold_id"] = pred["fold_id"].astype(str)
    pred["algorithm"] = pred["algorithm"].astype(str)
    pred["target"] = pred["target"].astype(str)
    pred["horizon"] = pd.to_numeric(pred["horizon"], errors="coerce")
    pred["prediction"] = pd.to_numeric(pred["prediction"], errors="coerce")
    pred = pred.loc[
        pred["target"].eq("B")
        & pred["horizon"].eq(HOLD_SESSIONS)
        & pred["algorithm"].eq("ridge")
        & pred["fold_id"].isin(OOS_FOLDS)
    ].copy()
    if pred.empty:
        raise ValueError("No Target B / Ridge / H20 predictions in wf1-wf4.")
    if pred.duplicated(["formation_date", "secid"]).any():
        raise ValueError("Duplicate OOS prediction formation_date/SECID keys.")
    if set(pred["fold_id"].unique()) != set(OOS_FOLDS):
        raise ValueError(
            f"Expected all OOS folds {OOS_FOLDS}, got {sorted(pred['fold_id'].unique())}."
        )
    if not np.isfinite(pred["prediction"].to_numpy(float)).all():
        raise ValueError("OOS Ridge predictions contain non-finite values.")

    feat = features[["formation_date", "secid", "reference_rs_240_60_rank"]].copy()
    feat["formation_date"] = pd.to_datetime(feat["formation_date"], errors="coerce")
    if feat["formation_date"].isna().any() or feat["secid"].isna().any():
        raise ValueError("Stage 2 features contain missing formation dates or SECIDs.")
    feat["secid"] = feat["secid"].astype(str).str.upper()
    if feat.duplicated(["formation_date", "secid"]).any():
        raise ValueError("Duplicate Stage 2 feature formation_date/SECID keys.")
    matched = pred.merge(
        feat, on=["formation_date", "secid"], how="left", validate="one_to_one"
    )
    if matched["reference_rs_240_60_rank"].isna().any():
        raise ValueError("Some OOS prediction rows lack their matched frozen RS score.")

    pit = panel[["tradedate", "secid"]].copy()
    pit["tradedate"] = pd.to_datetime(pit["tradedate"], errors="coerce")
    if pit["tradedate"].isna().any() or pit["secid"].isna().any():
        raise ValueError("PIT panel contains missing dates or SECIDs.")
    pit["secid"] = pit["secid"].astype(str).str.upper()
    if pit.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate PIT panel tradedate/SECID keys.")
    if not set(pred["secid"]).issubset(set(pit["secid"])):
        raise ValueError("OOS prediction contains a security absent from the PIT panel.")

    pit_groups = {
        pd.Timestamp(date): group[["secid"]].copy()
        for date, group in pit.groupby("tradedate", sort=True)
    }

    ridge_signals: dict[pd.Timestamp, dict[str, float]] = {}
    rs_signals: dict[pd.Timestamp, dict[str, float]] = {}
    broad_signals: dict[pd.Timestamp, dict[str, float]] = {}
    for date, group in matched.groupby("formation_date", sort=True):
        date = pd.Timestamp(date)
        ridge_signals[date] = _top_weights(group, "prediction", top_n=top_n)
        rs_signals[date] = _top_weights(group, "reference_rs_240_60_rank", top_n=top_n)
        cohort = pit_groups.get(date)
        if cohort is None or len(cohort) < top_n or len(cohort) > PANEL_N:
            actual = 0 if cohort is None else len(cohort)
            raise ValueError(
                f"Expected 10-{PANEL_N} PIT members on {date.date()}, got {actual}."
            )
        broad_names = cohort["secid"].astype(str).tolist()
        broad_signals[date] = {name: 1.0 / len(broad_names) for name in broad_names}

    missing_dates = sorted(set(ridge_signals) - set(calendar))
    if missing_dates:
        raise ValueError(f"Prediction dates absent from source calendar: {missing_dates[:5]}")
    positions = {pd.Timestamp(date): i for i, date in enumerate(calendar)}
    right_censored = [
        date for date in ridge_signals
        if positions[date] + HOLD_SESSIONS + 1 >= len(calendar)
    ]
    for date in right_censored:
        ridge_signals.pop(date, None)
        rs_signals.pop(date, None)
        broad_signals.pop(date, None)
    if not ridge_signals:
        raise ValueError("No OOS signal dates have a complete 20-session holding and exit path.")

    metadata = {
        "prediction_rows_after_filter": int(len(pred)),
        "signal_dates_before_right_censor_filter": int(matched["formation_date"].nunique()),
        "signal_dates_used": int(len(ridge_signals)),
        "right_censored_signal_dates_excluded": int(len(right_censored)),
        "fold_ids": sorted(pred["fold_id"].unique().tolist()),
        "prediction_date_start": str(min(ridge_signals).date()),
        "prediction_date_end": str(max(ridge_signals).date()),
        "final_lockbox_included": False,
        "selection": f"Top {top_n} predicted future percentile; deterministic SECID tie-break",
        "top_n": int(top_n),
        "target_value_used_for_selection": False,
    }
    return ridge_signals, rs_signals, broad_signals, metadata


def load_execution_open_prices(
    database: Path, tickers: list[str]
) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    """Load adjusted opens and source calendar read-only using the established board policy."""
    if not database.exists():
        raise FileNotFoundError(f"Adjusted-price SQLite database not found: {database}")
    tickers = sorted({str(t).upper() for t in tickers})
    if not tickers:
        raise ValueError("No securities supplied for execution-price loading.")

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
            raise RuntimeError(f"adjusted_daily_bars missing columns: {sorted(missing)}")
        ticker_marks = ",".join("?" for _ in tickers)
        board_marks = ",".join("?" for _ in BOARDS)
        selected = [
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        ]
        select_sql = ", ".join(f'"{columns[name]}" AS "{name}"' for name in selected)
        bars = pd.read_sql_query(
            f'SELECT {select_sql} FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND boardid IN ({board_marks}) '
            f'AND secid IN ({ticker_marks}) ORDER BY tradedate, secid, boardid',
            conn, params=["2004-01-01", *BOARDS, *tickers],
        )
        calendar_frame = pd.read_sql_query(
            f'SELECT DISTINCT tradedate FROM "adjusted_daily_bars" '
            f'WHERE tradedate >= ? AND boardid IN ({board_marks}) ORDER BY tradedate',
            conn, params=["2004-01-01", *BOARDS],
        )
    if bars.empty or calendar_frame.empty:
        raise ValueError("No adjusted execution bars or source-calendar sessions found.")

    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["boardid"] = bars["boardid"].astype(str).str.upper()
    bars["tradedate"] = pd.to_datetime(bars["tradedate"], errors="coerce")
    price_columns = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_columns:
        bars[column] = pd.to_numeric(bars[column], errors="coerce")
    bars = bars.dropna(subset=["secid", "boardid", "tradedate"])
    if bars.duplicated(["secid", "tradedate", "boardid"]).any():
        raise ValueError("Duplicate SECID/date/board rows in adjusted execution source.")
    bars = bars.loc[~bars["tradedate"].between(SUSPENSION_START, SUSPENSION_END)].copy()
    bars["_valid_ohlc"] = bars[price_columns].notna().all(axis=1)
    bars["_board_priority"] = bars["boardid"].map(BOARD_PRIORITY).fillna(999)
    bars = bars.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_board_priority", "boardid"],
        ascending=[True, True, False, True, True], kind="mergesort",
    )
    chosen = bars.drop_duplicates(["secid", "tradedate"], keep="first")
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[
        (calendar < pd.Timestamp(SUSPENSION_START))
        | (calendar > pd.Timestamp(SUSPENSION_END))
    ]
    opens = chosen.pivot(index="tradedate", columns="secid", values="adjusted_open")
    opens = opens.reindex(index=calendar, columns=tickers).where(lambda frame: frame > 0)
    return opens, calendar


def build_vintage_events(
    calendar: pd.DatetimeIndex,
    signals: dict[pd.Timestamp, dict[str, float]],
    hold_sessions: int = HOLD_SESSIONS,
) -> tuple[dict[int, dict[pd.Timestamp, dict[str, float]]], dict[int, list[pd.Timestamp]]]:
    """Map a close-date signal to next-open entry and H-session-later open exit."""
    if hold_sessions <= 0:
        raise ValueError("hold_sessions must be positive.")
    positions = {pd.Timestamp(date): i for i, date in enumerate(calendar)}
    entries: dict[int, dict[pd.Timestamp, dict[str, float]]] = {}
    exits: dict[int, list[pd.Timestamp]] = {}
    for signal_date, weights in signals.items():
        signal_date = pd.Timestamp(signal_date)
        if signal_date not in positions:
            raise ValueError(f"Signal date {signal_date.date()} is absent from calendar.")
        signal_position = positions[signal_date]
        entry_position = signal_position + 1
        exit_position = entry_position + hold_sessions
        if exit_position >= len(calendar):
            raise ValueError(f"Signal {signal_date.date()} lacks a complete holding/exit path.")
        entries.setdefault(entry_position, {})[signal_date] = weights
        exits.setdefault(exit_position, []).append(signal_date)
    return entries, exits

def mark_open_prices(
    open_prices: pd.DataFrame,
    grace_sessions: int = DELISTING_GRACE_SESSIONS,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Forward-mark temporary gaps; write off after the established terminal grace."""
    if grace_sessions <= 0:
        raise ValueError("grace_sessions must be positive.")
    valid = open_prices.notna() & open_prices.gt(0)
    marked = open_prices.where(valid).ffill()
    stale = ~valid & marked.gt(0)
    terminal = pd.DataFrame(False, index=open_prices.index, columns=open_prices.columns)
    for column in open_prices.columns:
        positions = np.flatnonzero(valid[column].to_numpy())
        if len(positions):
            terminal_start = int(positions[-1]) + grace_sessions
            if terminal_start < len(open_prices.index):
                marked.iloc[terminal_start:, marked.columns.get_loc(column)] = 0.0
                terminal.iloc[terminal_start:, terminal.columns.get_loc(column)] = True
    marked = marked.where(marked.notna(), np.nan)
    return marked, stale, terminal


def simulate_portfolio(
    open_prices: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    signals: dict[pd.Timestamp, dict[str, float]],
    cost_bps_per_side: float,
    strategy: str,
    marking_context: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None = None,
    vintage_fraction: float = 1.0,
) -> pd.DataFrame:
    """Buy-and-hold vintages; vintage_fraction scales each normal 1/H allocation."""
    if len(open_prices.index) != len(calendar):
        raise ValueError("Open-price and calendar lengths must match.")
    if not calendar.is_monotonic_increasing or calendar.has_duplicates:
        raise ValueError("Source calendar must be strictly increasing and unique.")
    if cost_bps_per_side < 0:
        raise ValueError("Transaction cost cannot be negative.")
    if not np.isfinite(vintage_fraction) or not 0.0 <= vintage_fraction <= 1.0:
        raise ValueError("vintage_fraction must be finite and between 0 and 1.")
    entries, _ = build_vintage_events(calendar, signals)
    if marking_context is None:
        marked, stale, terminal = mark_open_prices(open_prices)
    else:
        marked, stale, terminal = marking_context
        for frame in marking_context:
            if not frame.index.equals(open_prices.index) or not frame.columns.equals(open_prices.columns):
                raise ValueError("Precomputed marking context must align exactly with execution prices.")
    names = open_prices.columns.astype(str).tolist()
    positions = {name: i for i, name in enumerate(names)}
    raw_values = open_prices.to_numpy(dtype="float64")
    marked_values = marked.to_numpy(dtype="float64")
    stale_values = stale.to_numpy(dtype=bool)
    terminal_values = terminal.to_numpy(dtype=bool)
    raw_valid = np.isfinite(raw_values) & (raw_values > 0)

    # Each vintage owns fixed quantities from entry until its scheduled exit.
    vintages: dict[pd.Timestamp, dict] = {}
    cash = 1.0
    previous_nav = 1.0
    cost_rate = cost_bps_per_side / 10000.0
    rows: list[dict] = []

    for i, date in enumerate(calendar):
        mark = marked_values[i]
        terminal_today = terminal_values[i]
        terminal_held_today = 0
        for vintage in vintages.values():
            held = vintage["qty"] > 1e-12
            terminal_held_today += int((held & terminal_today).sum())
            vintage["qty"][terminal_today] = 0.0

        total_qty = np.zeros(len(names), dtype="float64")
        for vintage in vintages.values():
            total_qty += vintage["qty"]
        valid_mark = np.isfinite(mark) & (mark >= 0)
        if np.any((total_qty > 1e-12) & ~valid_mark):
            raise ValueError("Held position has no mark and is not terminal; refusing silent valuation.")
        pretrade_nav = float(cash + np.dot(total_qty[valid_mark], mark[valid_mark]))
        if not np.isfinite(pretrade_nav) or pretrade_nav < -1e-8:
            raise ValueError("Portfolio NAV is negative or non-finite.")
        if pretrade_nav <= 1e-12:
            cash = 0.0
            vintages.clear()
            rows.append({
                "date": pd.Timestamp(date), "strategy": strategy,
                "signal_entries_due": int(len(entries.get(i, {}))),
                "cost_bps_per_side": float(cost_bps_per_side),
                "nav": 0.0,
                "daily_return": -1.0 if previous_nav > 1e-12 else 0.0,
                "gross_exposure": 0.0, "cash_weight": 0.0, "stale_exposure": 0.0,
                "turnover_notional": 0.0, "transaction_cost": 0.0,
                "executed_trade_count": 0,
                "execution_blocked": bool(entries.get(i, {})),
                "locked_exit_positions": 0, "unfilled_entry_weight": 0.0,
                "cash_constrained_entry_weight": 0.0,
                "opened_vintages": 0, "closed_vintages": 0,
                "n_positions": 0, "effective_names": 0.0,
                "max_single_name_weight": 0.0,
                "terminal_positions_written_off": terminal_held_today,
                "active_vintages": 0,
            })
            previous_nav = 0.0
            continue

        turnover_notional = 0.0
        transaction_cost = 0.0
        locked_exit_positions = 0
        unfilled_entry_weight = 0.0
        executed_trade_count = 0
        cash_constrained_entry_weight = 0.0
        opened_vintages = 0
        closed_vintages = 0

        # Collect due vintage exits. Net them against new buys by SECID so
        # overlapping cohorts do not pay a fictitious sell-and-rebuy round trip.
        sell_qty_by_name = np.zeros(len(names), dtype="float64")
        for signal_date, vintage in list(vintages.items()):
            if int(vintage["exit_position"]) > i:
                continue
            qty = vintage["qty"]
            sell_mask = (qty > 1e-12) & raw_valid[i]
            sell_qty_by_name += np.where(sell_mask, qty, 0.0)
            qty[sell_mask] = 0.0
            if np.any(qty > 1e-12):
                locked_exit_positions += int((qty > 1e-12).sum())
            else:
                vintages.pop(signal_date, None)
                closed_vintages += 1

        # A close-date signal is first executable at the next source-session open.
        signal_events = entries.get(i, {})
        if len(signal_events) > 1:
            raise ValueError("More than one formation-date signal maps to a single execution session.")
        new_signal_date = None
        new_signal_weights: dict[str, float] = {}
        new_weight_vector = np.zeros(len(names), dtype="float64")
        missing_entry_weight = 0.0
        if signal_events:
            new_signal_date, new_signal_weights = next(iter(signal_events.items()))
            if new_signal_date in vintages:
                raise ValueError(f"Duplicate active vintage for {new_signal_date.date()}.")
            unknown = set(new_signal_weights) - set(positions)
            if unknown:
                raise ValueError(f"Signal contains securities without price columns: {sorted(unknown)[:5]}")
            total_weight = float(sum(new_signal_weights.values()))
            if not np.isfinite(total_weight) or total_weight <= 0 or total_weight > 1.0 + 1e-9:
                raise ValueError("Vintage weights must be positive and sum to at most 100%.")
            for secid, weight in new_signal_weights.items():
                j = positions[secid]
                if raw_valid[i, j]:
                    new_weight_vector[j] = float(weight)
                else:
                    missing_entry_weight += float(weight)

        requested_capital = (
            pretrade_nav / HOLD_SESSIONS * vintage_fraction
            if new_signal_date is not None else 0.0
        )
        sell_notional_by_name = sell_qty_by_name * np.where(raw_valid[i], raw_values[i], 0.0)

        def cash_after_candidate(capital: float) -> tuple[float, np.ndarray, np.ndarray, float]:
            buy_notional = capital * new_weight_vector
            delta_value = buy_notional - sell_notional_by_name
            candidate_cost = float(np.abs(delta_value).sum() * cost_rate)
            candidate_cash = cash - float(delta_value.sum()) - candidate_cost
            return candidate_cash, buy_notional, delta_value, candidate_cost

        capital = requested_capital
        if requested_capital > 0:
            full_cash, _, _, _ = cash_after_candidate(requested_capital)
            if full_cash < -1e-10:
                low, high = 0.0, requested_capital
                for _ in range(60):
                    middle = (low + high) / 2.0
                    candidate_cash, _, _, _ = cash_after_candidate(middle)
                    if candidate_cash >= -1e-10:
                        low = middle
                    else:
                        high = middle
                capital = low
            if capital < requested_capital:
                cash_constrained_entry_weight = (requested_capital - capital) / pretrade_nav
            unfilled_entry_weight = missing_entry_weight * capital / pretrade_nav

        cash, buy_notional, delta_value, transaction_cost = cash_after_candidate(capital)
        turnover_notional = float(np.abs(delta_value).sum())
        executed_trade_count = int((np.abs(delta_value) > 1e-12).sum())
        new_qty = np.divide(
            buy_notional, raw_values[i],
            out=np.zeros(len(names), dtype="float64"), where=raw_valid[i],
        )
        if new_signal_date is not None and np.any(new_qty > 1e-12):
            vintages[new_signal_date] = {
                "qty": new_qty,
                "exit_position": i + HOLD_SESSIONS,
            }
            opened_vintages += 1

        if cash < -1e-8:
            raise ValueError(f"Cash became negative ({cash:.8g}); leverage is not permitted.")
        cash = max(0.0, cash)
        total_qty = np.zeros(len(names), dtype="float64")
        for vintage in vintages.values():
            total_qty += vintage["qty"]
        if np.any((total_qty > 1e-12) & ~valid_mark):
            raise ValueError("Post-trade held position has no valid mark.")
        exposure_value = float(np.dot(total_qty[valid_mark], mark[valid_mark]))
        nav = float(cash + exposure_value)
        if not np.isfinite(nav) or nav <= 0:
            raise ValueError("Post-trade NAV is non-positive or non-finite.")
        daily_return = nav / previous_nav - 1.0
        weights_now = np.divide(
            total_qty * np.where(valid_mark, mark, 0.0), nav,
            out=np.zeros(len(names), dtype="float64"), where=nav > 0,
        )
        positive_weights = weights_now[weights_now > 1e-12]
        # Effective number of names must use weights normalized by invested
        # exposure. Using raw NAV weights makes the statistic explode while
        # the portfolio is partially in cash during the initial ramp or gaps.
        invested_weight = float(positive_weights.sum())
        squared_weight_sum = float(np.square(positive_weights).sum())
        effective_names = (
            invested_weight**2 / squared_weight_sum
            if len(positive_weights) and squared_weight_sum > 0 else 0.0
        )
        stale_value = float(np.dot(total_qty[stale_values[i]], mark[stale_values[i]]))
        rows.append({
            "date": pd.Timestamp(date), "strategy": strategy,
            "signal_entries_due": int(len(entries.get(i, {}))),
            "cost_bps_per_side": float(cost_bps_per_side),
            "nav": nav, "daily_return": daily_return,
            "gross_exposure": exposure_value / nav,
            "cash_weight": cash / nav,
            "stale_exposure": stale_value / nav,
            "turnover_notional": turnover_notional / pretrade_nav,
            "transaction_cost": transaction_cost,
            "executed_trade_count": executed_trade_count,
            "execution_blocked": bool(
                locked_exit_positions or unfilled_entry_weight > 0 or cash_constrained_entry_weight > 0
            ),
            "locked_exit_positions": locked_exit_positions,
            "unfilled_entry_weight": unfilled_entry_weight,
            "cash_constrained_entry_weight": cash_constrained_entry_weight,
            "opened_vintages": opened_vintages,
            "closed_vintages": closed_vintages,
            "n_positions": int(len(positive_weights)),
            "effective_names": effective_names,
            "max_single_name_weight": float(positive_weights.max()) if len(positive_weights) else 0.0,
            "terminal_positions_written_off": terminal_held_today,
            "active_vintages": int(len(vintages)),
        })
        previous_nav = nav

    return pd.DataFrame(rows)

def _max_drawdown_duration(nav: pd.Series) -> int:
    peaks = nav.cummax()
    below = nav < peaks - 1e-12
    best = current = 0
    for value in below.to_numpy(bool):
        current = current + 1 if value else 0
        best = max(best, current)
    return int(best)


def portfolio_metrics(path: pd.DataFrame) -> dict:
    if path.empty:
        raise ValueError("Cannot calculate metrics for an empty portfolio path.")
    activity = (
        path["active_vintages"].gt(0)
        | path["opened_vintages"].gt(0)
        | path["closed_vintages"].gt(0)
        | path["signal_entries_due"].gt(0)
        | path["locked_exit_positions"].gt(0)
    )
    active_positions = np.flatnonzero(activity.to_numpy(bool))
    active_end = int(active_positions[-1] + 1) if len(active_positions) else len(path)
    measured = path.iloc[:active_end].copy()
    returns = pd.to_numeric(measured["daily_return"], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    nav = pd.to_numeric(measured["nav"], errors="coerce").dropna()
    if len(returns) != len(measured) or not np.isfinite(nav.to_numpy(float)).all():
        raise ValueError("Portfolio path contains invalid daily returns or NAV.")
    wealth = nav / float(nav.iloc[0]) if float(nav.iloc[0]) != 0 else nav
    years = len(returns) / 252.0
    std = float(returns.std(ddof=1)) if len(returns) > 1 else np.nan
    downside = returns[returns < 0]
    downside_std = float(np.sqrt(np.mean(np.square(downside)))) if len(downside) else np.nan
    drawdown = wealth / wealth.cummax() - 1.0
    q05, q01 = float(returns.quantile(0.05)), float(returns.quantile(0.01))
    rolling20 = (1.0 + returns).rolling(20, min_periods=20).apply(np.prod, raw=True) - 1.0
    rolling60 = (1.0 + returns).rolling(60, min_periods=60).apply(np.prod, raw=True) - 1.0
    ending = float(path["nav"].iloc[-1] / nav.iloc[0]) if float(nav.iloc[0]) != 0 else np.nan
    cagr = ending ** (1.0 / years) - 1.0 if years > 0 and ending > 0 else np.nan
    return {
        "strategy": str(path["strategy"].iloc[0]),
        "cost_bps_per_side": float(path["cost_bps_per_side"].iloc[0]),
        "sessions": int(len(returns)),
        "post_liquidation_marking_tail_sessions": int(len(path) - active_end),
        "total_return": ending - 1.0,
        "cagr": cagr,
        "annualized_volatility": std * np.sqrt(252) if np.isfinite(std) else np.nan,
        "sharpe_rf0": float(returns.mean() / std * np.sqrt(252)) if np.isfinite(std) and std > 0 else np.nan,
        "sortino_rf0": float(returns.mean() / downside_std * np.sqrt(252)) if np.isfinite(downside_std) and downside_std > 0 else np.nan,
        "max_drawdown": float(drawdown.min()),
        "max_drawdown_duration_sessions": _max_drawdown_duration(wealth),
        "worst_session": float(returns.min()),
        "best_session": float(returns.max()),
        "worst_20_session_return": float(rolling20.min()) if rolling20.notna().any() else np.nan,
        "worst_60_session_return": float(rolling60.min()) if rolling60.notna().any() else np.nan,
        "daily_var_95": q05,
        "daily_cvar_95": float(returns[returns <= q05].mean()),
        "daily_var_99": q01,
        "daily_cvar_99": float(returns[returns <= q01].mean()),
        "mean_gross_exposure": float(measured["gross_exposure"].mean()),
        "max_gross_exposure": float(measured["gross_exposure"].max()),
        "mean_cash_weight": float(measured["cash_weight"].mean()),
        "mean_stale_exposure": float(measured["stale_exposure"].mean()),
        "max_stale_exposure": float(measured["stale_exposure"].max()),
        "annualized_turnover": float(measured["turnover_notional"].mean() * 252),
        "cumulative_turnover": float(measured["turnover_notional"].sum()),
        "total_transaction_cost_nav": float(path["transaction_cost"].sum()),
        "blocked_execution_days": int(path["execution_blocked"].sum()),
        "locked_exit_position_days": int(path["locked_exit_positions"].sum()),
        "mean_unfilled_entry_weight": float(measured["unfilled_entry_weight"].mean()),
        "mean_cash_constrained_entry_weight": float(measured["cash_constrained_entry_weight"].mean()),
        "opened_vintages": int(path["opened_vintages"].sum()),
        "closed_vintages": int(path["closed_vintages"].sum()),
        "mean_active_vintages": float(measured["active_vintages"].mean()),
        "executed_trades_days": int((path["turnover_notional"] > 1e-12).sum()),
        "executed_trade_count": int(path["executed_trade_count"].sum()),
        "mean_positions": float(measured["n_positions"].mean()),
        "mean_effective_names": float(measured["effective_names"].mean()),
        "max_single_name_weight": float(path["max_single_name_weight"].max()),
        "terminal_writeoff_events": int(path["terminal_positions_written_off"].sum()),
        "ending_nav": float(path["nav"].iloc[-1]),
        "ending_cash_weight": float(path["cash_weight"].iloc[-1]),
        "ending_gross_exposure": float(path["gross_exposure"].iloc[-1]),
        "ending_stale_exposure": float(path["stale_exposure"].iloc[-1]),
        "ending_locked_positions": int(path["locked_exit_positions"].iloc[-1]),
    }


def render_portfolio_report(
    metrics: pd.DataFrame, metadata: dict, cost_bps: tuple[int, ...] = COST_BPS
) -> str:
    def table(frame: pd.DataFrame, columns: list[str]) -> str:
        view = frame[columns].copy()
        headers = list(view.columns)
        rows = [[("" if pd.isna(value) else f"{value:.4f}" if isinstance(value, (float, np.floating)) else str(value))
                 for value in row] for row in view.itertuples(index=False, name=None)]
        widths = [max(len(str(headers[i])), *(len(row[i]) for row in rows)) for i in range(len(headers))]
        head = "| " + " | ".join(str(value).ljust(widths[i]) for i, value in enumerate(headers)) + " |"
        rule = "| " + " | ".join("-" * width for width in widths) + " |"
        body = ["| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |" for row in rows]
        return "\n".join([head, rule, *body])

    ridge = metrics.loc[metrics["strategy"].eq("ridge_top10")].sort_values("cost_bps_per_side")
    lines = [
        "# Target B + Ridge H20 — Direct Portfolio Risk Test",
        "",
        "## Scope and sample",
        f"- OOS prediction rows after filter: {metadata['prediction_rows_after_filter']:,}.",
        f"- Signal dates used: {metadata['signal_dates_used']:,}; right-censored dates excluded: {metadata['right_censored_signal_dates_excluded']:,}.",
        f"- OOS folds: {', '.join(metadata['fold_ids'])}; final_lockbox excluded.",
        f"- Signal window: {metadata['prediction_date_start']} to {metadata['prediction_date_end']}.",
        f"- Post-exit marking tail available: {metadata['post_exit_marking_sessions']} source sessions.",
        "- Target values were not used for portfolio selection; only OOS predictions determined Ridge TOP10.",
        "- Return, volatility, drawdown, exposure and VaR/CVaR figures are decimal fractions (0.10 = 10%).",
        "",
        "## Ridge TOP10 risk across transaction-cost scenarios",
        table(ridge, [
            "cost_bps_per_side", "total_return", "cagr", "annualized_volatility",
            "max_drawdown", "max_drawdown_duration_sessions", "worst_session",
            "worst_20_session_return", "worst_60_session_return",
            "daily_var_95", "daily_cvar_95", "daily_var_99", "daily_cvar_99",
            "annualized_turnover",
            "mean_gross_exposure", "mean_stale_exposure",
        ]),
        "",
        "## Matched strategy comparison",
        table(metrics, [
            "strategy", "cost_bps_per_side", "total_return", "cagr",
            "annualized_volatility", "sharpe_rf0", "sortino_rf0", "max_drawdown",
            "max_drawdown_duration_sessions", "worst_session",
            "worst_20_session_return", "worst_60_session_return",
            "daily_var_95", "daily_cvar_95", "daily_var_99", "daily_cvar_99",
            "annualized_turnover",
        ]),
        "",
        "## Additional execution and concentration diagnostics",
        table(metrics, [
            "strategy", "cost_bps_per_side", "sessions",
            "post_liquidation_marking_tail_sessions", "mean_cash_weight",
            "max_gross_exposure", "blocked_execution_days", "executed_trades_days",
            "executed_trade_count",
            "mean_positions", "mean_effective_names", "max_single_name_weight",
            "locked_exit_position_days", "mean_active_vintages",
            "mean_unfilled_entry_weight", "mean_cash_constrained_entry_weight",
            "opened_vintages", "closed_vintages", "terminal_writeoff_events",
            "ending_stale_exposure", "ending_locked_positions",
            "ending_cash_weight", "ending_gross_exposure", "ending_nav",
            "total_transaction_cost_nav",
        ]),
        "",
        "## Frozen mechanics",
        "- Daily close signal; next source-session adjusted-open execution.",
        "- Twenty overlapping buy-and-hold vintages; each new vintage receives up to 1/20 of NAV, holds fixed quantities for 20 open-to-open intervals, then exits. No intra-vintage rebalancing.",
        "- Ridge selects the ten highest Target B + Ridge H20 OOS predictions. Matched RS selects the ten highest frozen reference RS ranks from the same complete-case prediction cohort.",
        "- Broad benchmark uses the full formation-date PIT cohort (up to 50 names). Missing signal vintages remain cash.",
        "- Long-only, no leverage, no stops, no regime overlay, no optimizer.",
        f"- One-way cost scenarios: {', '.join(str(x) for x in cost_bps)} bps on every buy and sell notional.",
        "- Temporary missing opens are forward-marked but not tradable. Expired positions without an executable open remain locked and are retried; terminal positions are written off 60 source sessions after their last valid open. Unexecutable entry slices remain cash.",
        "",
        "## Limits",
        "- Adjusted prices apply corporate-action scale adjustments but do not reinvest cash dividends; reported returns are not total returns.",
        "- NAV and drawdown are marked at daily opens (open-to-open); intraday drawdowns and intraday liquidation paths are not measured.",
        "- Cost scenarios are sensitivities, not estimates of actual broker commission/spread. Market impact, order-book liquidity, taxes and capacity are not modeled.",
        "- No SBMM yield is imputed; zero cash return is a floor reference only.",
        "- This is historical OOS portfolio-path evidence on wf1-wf4, not untouched independent confirmation or a live-trading recommendation.",
        "- No model, holding-period, top-N, vintage-weight or threshold tuning is authorized by this test.",
        "",
    ]
    return "\n".join(lines)


def run_portfolio_test(
    predictions: pd.DataFrame,
    features: pd.DataFrame,
    panel: pd.DataFrame,
    open_prices: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    cost_bps: tuple[int, ...] = COST_BPS,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    if not open_prices.index.equals(calendar):
        raise ValueError("Execution-price index must match the source calendar exactly.")
    if not calendar.is_monotonic_increasing or calendar.has_duplicates:
        raise ValueError("Source calendar must be strictly increasing and unique.")
    ridge_signals, rs_signals, broad_signals, metadata = prepare_oos_signals(
        predictions, features, panel, calendar
    )
    all_signals = set(ridge_signals)
    if set(rs_signals) != all_signals or set(broad_signals) != all_signals:
        raise ValueError("Strategy signal calendars do not match.")
    first_signal = min(all_signals)
    last_signal = max(all_signals)
    start_pos = calendar.get_loc(first_signal)
    end_pos = min(
        len(calendar),
        calendar.get_loc(last_signal) + HOLD_SESSIONS + DELISTING_GRACE_SESSIONS + 2,
    )
    sim_calendar = pd.DatetimeIndex(calendar[start_pos:end_pos])
    tickers = sorted(
        set(open_prices.columns.astype(str))
        | {s for mapping in (ridge_signals, rs_signals, broad_signals)
           for weights in mapping.values() for s in weights}
    )
    sim_prices = open_prices.reindex(index=sim_calendar, columns=tickers)
    full_marking = mark_open_prices(open_prices)
    marking_context = tuple(
        frame.reindex(index=sim_calendar, columns=tickers) for frame in full_marking
    )
    results, paths = [], []
    for strategy, signals in (
        ("ridge_top10", ridge_signals),
        ("frozen_rs_top10", rs_signals),
        ("pit_top50_equal", broad_signals),
    ):
        for bps in cost_bps:
            path = simulate_portfolio(
                sim_prices, sim_calendar, signals, float(bps), strategy,
                marking_context=marking_context,
            )
            results.append(portfolio_metrics(path))
            paths.append(path)
    metrics = pd.DataFrame(results)
    daily_paths = pd.concat(paths, ignore_index=True)
    metadata.update({
        "simulation_start": str(sim_calendar.min().date()),
        "simulation_end": str(sim_calendar.max().date()),
        "holding_sessions": HOLD_SESSIONS,
        "top_n": TOP_N,
        "pit_panel_n": PANEL_N,
        "cost_bps_per_side": list(cost_bps),
        "strategy_names": list(STRATEGIES),
        "source_price": "adjusted_open",
        "signal_execution": "next source-session adjusted open",
        "cash_yield_assumption": 0.0,
        "post_exit_marking_sessions": int(
            len(sim_calendar) - (calendar.get_loc(last_signal) - start_pos + HOLD_SESSIONS + 2)
        ),
    })
    return metrics, daily_paths, metadata
