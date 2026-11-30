"""Diagnose RC-001 Part 2 missingness against the full adjusted source."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from .config import (
    DEFAULT_OUTPUT, DEFAULT_PANEL, DEFAULT_REPORTS,
    EXCLUDED_TOP_FRACTIONS, FORMATION_WINDOW, HOLDING_HORIZONS,
)
from .data import build_signal_table, load_panel
from .portfolio import make_weights, simulate_one_path

BOARDS = ("TQBR", "EQBR")
EXCLUDED = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = pd.Timestamp("2022-02-28")
SUSPENSION_END = pd.Timestamp("2022-03-23")


def load_panel_audit(path: Path) -> pd.DataFrame:
    panel = pd.read_parquet(
        path, columns=["tradedate", "secid", "adjusted_close", "bar_available"]
    )
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()
    panel["adjusted_close"] = pd.to_numeric(panel["adjusted_close"], errors="coerce")
    panel["bar_available"] = pd.to_numeric(panel["bar_available"], errors="coerce")
    panel = panel.dropna(subset=["tradedate", "secid"]).copy()
    if panel.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate security/date rows in PIT panel.")
    panel["panel_bar_valid"] = (
        panel["bar_available"].eq(1)
        & panel["adjusted_close"].gt(0)
        & panel["adjusted_close"].notna()
    )
    return panel


def load_source_prices(
    db_path: Path, tickers: set[str],
    start: pd.Timestamp, end: pd.Timestamp,
) -> pd.DataFrame:
    if not db_path.exists():
        raise FileNotFoundError(f"Full adjusted source database not found: {db_path}")
    if not tickers:
        return pd.DataFrame(columns=["tradedate", "secid", "source_close"])

    placeholders = ",".join("?" for _ in tickers)
    query = f"""
        SELECT secid, tradedate, boardid,
               adjusted_open, adjusted_high, adjusted_low, adjusted_close
        FROM adjusted_daily_bars
        WHERE secid IN ({placeholders})
          AND tradedate >= ? AND tradedate <= ?
          AND boardid IN (?, ?)
    """
    params = [
        *sorted(tickers), start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"), *BOARDS,
    ]
    with sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        source = pd.read_sql_query(query, conn, params=params)

    if source.empty:
        return pd.DataFrame(columns=["tradedate", "secid", "source_close"])

    source["secid"] = source["secid"].astype(str).str.upper()
    source["tradedate"] = pd.to_datetime(source["tradedate"], errors="coerce")
    price_cols = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for col in price_cols:
        source[col] = pd.to_numeric(source[col], errors="coerce")
    source = source.dropna(subset=["secid", "tradedate"]).copy()
    source = source.loc[
        ~source["secid"].isin(EXCLUDED)
        & ~source["tradedate"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()

    source["_valid_ohlc"] = source[price_cols].notna().all(axis=1)
    source["_priority"] = source["boardid"].map({"TQBR": 0, "EQBR": 1})
    source = source.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_priority", "boardid"],
        ascending=[True, True, False, True, True],
        kind="mergesort",
    ).drop_duplicates(["secid", "tradedate"], keep="first")

    return source[["tradedate", "secid", "adjusted_close"]].rename(
        columns={"adjusted_close": "source_close"}
    )


def signal_date_diagnostics(calendar, panel, signals):
    groups = {d: g for d, g in panel.groupby("tradedate", sort=False)}
    counts = signals.groupby("date").size().to_dict()
    rows = []
    for date in calendar:
        group = groups.get(date)
        members = 0 if group is None else len(group)
        bars = 0 if group is None else int(group["panel_bar_valid"].sum())
        n_rv = int(counts.get(date, 0))
        if members == 0:
            status = "no_panel_rows"
        elif bars == 0:
            status = "no_available_panel_bars"
        elif n_rv == 0:
            status = "insufficient_valid_rv_or_cross_section"
        else:
            status = "signal_generated"
        rows.append({
            "signal_date": date, "panel_members": members,
            "available_panel_bars": bars, "valid_rv_signal_names": n_rv,
            "signal_status": status,
        })
    return pd.DataFrame(rows)


def classify_missing_return(
    ticker, date, previous_date, panel_lookup, source_lookup,
):
    current = source_lookup.get((ticker, date))
    previous = source_lookup.get((ticker, previous_date))
    current_panel = panel_lookup.get((ticker, date))
    previous_panel = panel_lookup.get((ticker, previous_date))
    source_valid = (
        current is not None and previous is not None
        and np.isfinite(current) and np.isfinite(previous)
        and current > 0 and previous > 0
    )
    if source_valid:
        if current_panel is None or previous_panel is None:
            reason = "pit_membership_boundary_valid_source_return"
        elif not current_panel or not previous_panel:
            reason = "panel_flag_or_price_mismatch_valid_source_return"
        else:
            reason = "panel_source_inconsistency_valid_source_return"
        return reason, True
    if current is None:
        return "missing_current_source_bar", False
    if previous is None:
        return "missing_previous_source_bar", False
    return "invalid_or_nonpositive_source_close", False


def run(panel_path: Path, db_path: Path, output_dir: Path, reports_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    panel = load_panel_audit(panel_path)
    returns, available = load_panel(panel_path)
    calendar = returns.index
    signals = build_signal_table(returns, available, FORMATION_WINDOW)
    signal_dates = set(signals["date"].unique())

    signal_diag = signal_date_diagnostics(calendar, panel, signals)
    scheduled = []
    for horizon in HOLDING_HORIZONS:
        for start in range(0, len(calendar) - horizon, horizon):
            date = calendar[start]
            scheduled.append({
                "horizon": horizon, "signal_date": date,
                "signal_exists": date in signal_dates,
            })
    scheduled = pd.DataFrame(scheduled)
    signal_diag.to_csv(output_dir / "signal_date_diagnostics.csv", index=False)
    scheduled.to_csv(output_dir / "scheduled_rebalance_diagnostics.csv", index=False)

    tickers = set(signals["secid"].astype(str))
    source = load_source_prices(
        db_path, tickers, calendar.min() - pd.Timedelta(days=10), calendar.max()
    )
    source_lookup = {
        (r.secid, r.tradedate): (
            float(r.source_close) if pd.notna(r.source_close) else np.nan
        )
        for r in source.itertuples(index=False)
    }
    panel_lookup = {
        (r.secid, r.tradedate): bool(r.panel_bar_valid)
        for r in panel.itertuples(index=False)
    }

    missing_rows, reason_rows, security_rows = [], [], []
    for horizon in HOLDING_HORIZONS:
        variants = [("baseline", None, "baseline")]
        for fraction in EXCLUDED_TOP_FRACTIONS:
            variants.extend([
                ("cash", fraction, "cash"),
                ("redistribute", fraction, "redistribute"),
            ])

        for mode, fraction, label in variants:
            daily, _ = simulate_one_path(
                returns, signals, horizon, fraction, mode, cash_daily_return=0.0
            )
            daily_by_date = daily.set_index("date")
            invalid_days = 0
            reason_counts = {}

            for start in range(0, len(calendar) - horizon, horizon):
                signal_date = calendar[start]
                signal = signals.loc[signals["date"].eq(signal_date)]
                if signal.empty:
                    continue
                if mode == "baseline":
                    weights = pd.Series(
                        1.0 / len(signal), index=signal["secid"], dtype=float
                    )
                else:
                    weights = make_weights(signal, fraction, mode)

                for offset in range(1, horizon + 1):
                    date = calendar[start + offset]
                    if bool(daily_by_date.loc[date, "valid"]):
                        continue
                    invalid_days += 1
                    previous_date = calendar[start + offset - 1]
                    for ticker in weights.index:
                        if (
                            panel_lookup.get((ticker, date)) is True
                            and panel_lookup.get((ticker, previous_date)) is True
                        ):
                            continue
                        reason, source_valid = classify_missing_return(
                            ticker, date, previous_date, panel_lookup, source_lookup
                        )
                        reason_counts[reason] = reason_counts.get(reason, 0) + 1
                        missing_rows.append({
                            "horizon": horizon, "capital_mode": label,
                            "excluded_top_fraction": fraction,
                            "signal_date": signal_date, "date": date,
                            "previous_date": previous_date, "secid": ticker,
                            "current_panel_bar_valid": panel_lookup.get((ticker, date)),
                            "previous_panel_bar_valid": panel_lookup.get((ticker, previous_date)),
                            "source_return_valid": source_valid, "reason": reason,
                        })
                        security_rows.append({
                            "horizon": horizon, "capital_mode": label,
                            "excluded_top_fraction": fraction,
                            "secid": ticker, "reason": reason,
                        })

            for reason, count in reason_counts.items():
                reason_rows.append({
                    "horizon": horizon, "capital_mode": label,
                    "excluded_top_fraction": fraction,
                    "invalid_portfolio_days": invalid_days,
                    "reason": reason, "security_day_count": count,
                })
            if not reason_counts:
                reason_rows.append({
                    "horizon": horizon, "capital_mode": label,
                    "excluded_top_fraction": fraction,
                    "invalid_portfolio_days": invalid_days,
                    "reason": "no_missing_held_security_returns",
                    "security_day_count": 0,
                })

    missing = pd.DataFrame(missing_rows)
    reasons = pd.DataFrame(reason_rows)
    securities = (
        pd.DataFrame(security_rows)
        .groupby(
            ["horizon", "capital_mode", "excluded_top_fraction", "secid", "reason"]
        ).size().rename("security_day_count").reset_index()
        .sort_values("security_day_count", ascending=False)
        if security_rows else pd.DataFrame()
    )
    missing.to_csv(output_dir / "missing_held_security_returns.csv", index=False)
    reasons.to_csv(output_dir / "missingness_reason_summary.csv", index=False)
    securities.to_csv(output_dir / "missingness_by_security.csv", index=False)

    status_table = (
        signal_diag.groupby("signal_status").size()
        .rename("dates").to_frame().to_markdown()
    )
    report = [
        "# RC-001 Part 2.1: Missingness diagnostic", "",
        "Classification only. No returns are imputed and no alternative portfolio path is calculated.", "",
        "## Scheduled rebalance dates", "",
        f"- Scheduled horizon/date pairs: {len(scheduled):,}",
        f"- Signal exists: {int(scheduled['signal_exists'].sum()):,}",
        f"- No signal: {int((~scheduled['signal_exists']).sum()):,}", "",
        "## Signal-date status", "", status_table, "",
        "## Missing held-security returns", "",
        reasons.to_markdown(index=False) if not reasons.empty else "No missing held-security returns found.", "",
        "## Interpretation", "",
        "A valid adjusted-close pair in the full source but absent/invalid in the PIT panel "
        "identifies a panel-boundary or panel-flag artifact. Missing current/previous source "
        "bars remain genuine source-coverage gaps. No performance metrics are recomputed.",
    ]
    (reports_dir / "RC001_PART2_DIAGNOSTIC_REPORT.md").write_text(
        "\n".join(report) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description="Diagnose RC-001 Part 2 missingness.")
    parser.add_argument("--panel", type=Path, default=DEFAULT_PANEL)
    parser.add_argument(
        "--source-db", type=Path,
        default=DEFAULT_PANEL.parents[1] / "moex_daily_adjusted.sqlite",
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT / "diagnostics")
    parser.add_argument("--reports-dir", type=Path, default=DEFAULT_REPORTS)
    args = parser.parse_args()
    run(args.panel, args.source_db, args.output_dir, args.reports_dir)
    print(f"Diagnostic report: {args.reports_dir / 'RC001_PART2_DIAGNOSTIC_REPORT.md'}")


if __name__ == "__main__":
    main()
