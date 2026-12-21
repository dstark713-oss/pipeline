from __future__ import annotations

"""
Build the Futures Psycho spot-proxy research panel.

Inputs are existing local SQLite datasets, opened strictly read-only:
- data/processed/moex_daily_adjusted.sqlite
- data/gm_dataset/global_macro_processed.sqlite

Output:
- data/futures_psycho/spot_proxy_panel.parquet
- data/futures_psycho/spot_proxy_panel_metadata.json

No database is created or modified. No source refresh, broad audit, forward-fill,
synthetic price, or futures-price reconstruction is performed.
"""

import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
STOCK_DB_DEFAULT = ROOT / "data" / "processed" / "moex_daily_adjusted.sqlite"
MACRO_DB_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
OUTPUT_DEFAULT = ROOT / "data" / "futures_psycho" / "spot_proxy_panel.parquet"
METADATA_DEFAULT = ROOT / "data" / "futures_psycho" / "spot_proxy_panel_metadata.json"

STOCK_BOARDS = ("TQBR", "EQBR")
STOCK_BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
STOCK_EXCLUDED_TICKERS = {"GAZC", "GAZS", "GAZT"}
STOCK_SUSPENSION_START = "2022-02-28"
STOCK_SUSPENSION_END = "2022-03-23"

# These are the ten tradable research series already defined by Global Macro.
# Context markers and volume-only futures proxies are intentionally excluded.
MACRO_ASSETS = {
    "IMOEX": ("IMOEX", "INDEX", "index_proxy"),
    "BTCUSDT_SPOT": ("BTC", "CRYPTO", "spot"),
    "ETHUSDT_SPOT": ("ETH", "CRYPTO", "spot"),
    "NASDAQ100_INDEX": ("NASDAQ100", "INDEX", "index_proxy"),
    "SP500_INDEX": ("SP500", "INDEX", "index_proxy"),
    "COPPER_FUT_YAHOO": ("COPPER", "COMMODITY", "vendor_continuous_proxy"),
    "BRENT_FUT_YAHOO": ("BRENT", "COMMODITY", "vendor_continuous_proxy"),
    "GOLD_FUT_YAHOO": ("GOLD", "COMMODITY", "vendor_continuous_proxy"),
    "RGBI": ("RGBI", "BONDS", "index_proxy"),
    "CNYRUB_TOM": ("CNYRUB", "FX", "spot_fx_proxy"),
}
EXPECTED_MACRO_PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"
PIPELINE_VERSION = "futures-psycho-spot-proxy-v1"


def log(message: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def readonly_connection(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required existing source database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def file_fingerprint(path: Path) -> dict:
    stat = path.stat()
    return {
        "path": str(path.resolve()),
        "size_bytes": int(stat.st_size),
        "mtime_ns": int(stat.st_mtime_ns),
    }


def _require_columns(conn: sqlite3.Connection, table: str, required: set[str]) -> None:
    columns = {
        str(row["name"]).lower()
        for row in conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    }
    if not columns:
        raise RuntimeError(f"Expected existing table is missing: {table}")
    missing = required - columns
    if missing:
        raise RuntimeError(f"{table} is missing required columns: {sorted(missing)}")


def _atomic_parquet(frame: pd.DataFrame, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.stem + ".tmp" + destination.suffix)
    frame.to_parquet(temporary, index=False, compression="zstd")
    temporary.replace(destination)


def _atomic_json(payload: dict, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    temporary.replace(destination)


def load_stock_proxy(path: Path) -> pd.DataFrame:
    """Read all available TQBR/EQBR adjusted stock closes using stock-panel rules."""
    log(f"Reading adjusted MOEX stock prices (read-only): {path}")
    with readonly_connection(path) as conn:
        _require_columns(
            conn,
            "adjusted_daily_bars",
            {
                "secid", "tradedate", "boardid", "adjusted_close",
                "adjusted_volume", "value",
            },
        )
        board_marks = ",".join("?" for _ in STOCK_BOARDS)
        excluded_marks = ",".join("?" for _ in STOCK_EXCLUDED_TICKERS)
        rows = pd.read_sql_query(
            f"""
            SELECT secid, tradedate, boardid, adjusted_close,
                   adjusted_volume, value
            FROM adjusted_daily_bars
            WHERE boardid IN ({board_marks})
              AND secid NOT IN ({excluded_marks})
            ORDER BY tradedate, secid, boardid
            """,
            conn,
            params=[*STOCK_BOARDS, *sorted(STOCK_EXCLUDED_TICKERS)],
        )
        calendar_frame = pd.read_sql_query(
            f"""
            SELECT DISTINCT tradedate
            FROM adjusted_daily_bars
            WHERE boardid IN ({board_marks})
            ORDER BY tradedate
            """,
            conn,
            params=list(STOCK_BOARDS),
        )

    if rows.empty or calendar_frame.empty:
        raise RuntimeError("Adjusted MOEX database returned no stock observations/calendar.")

    rows["secid"] = rows["secid"].astype(str).str.upper()
    rows["boardid"] = rows["boardid"].astype(str).str.upper()
    rows["tradedate"] = pd.to_datetime(rows["tradedate"], errors="coerce")
    for col in ("adjusted_close", "adjusted_volume", "value"):
        rows[col] = pd.to_numeric(rows[col], errors="coerce")
    rows = rows.dropna(subset=["secid", "boardid", "tradedate"]).copy()

    if rows.duplicated(["secid", "tradedate", "boardid"]).any():
        raise RuntimeError("Duplicate SECID/TRADEDATE/BOARDID rows; refusing silent aggregation.")

    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    suspension = calendar.to_series().between(
        pd.Timestamp(STOCK_SUSPENSION_START), pd.Timestamp(STOCK_SUSPENSION_END)
    ).to_numpy()
    calendar = calendar[~suspension]

    rows = rows.loc[
        ~rows["tradedate"].between(STOCK_SUSPENSION_START, STOCK_SUSPENSION_END)
    ].copy()

    rows["_valid_price"] = (
        rows["adjusted_close"].notna() & rows["adjusted_close"].gt(0)
    )
    rows["_priority"] = rows["boardid"].map(STOCK_BOARD_PRIORITY).fillna(999)
    rows = rows.sort_values(
        ["secid", "tradedate", "_valid_price", "_priority", "boardid"],
        ascending=[True, True, False, True, True],
        kind="mergesort",
    )
    chosen = rows.drop_duplicates(["secid", "tradedate"], keep="first").copy()
    chosen = chosen.sort_values(["secid", "tradedate"], kind="mergesort")

    # Activity is additive across approved boards, while OHLC is not.
    # This mirrors the existing TOP50 panel builder's board aggregation.
    activity = (
        rows.groupby(["secid", "tradedate"], as_index=False)
        .agg(
            volume=("adjusted_volume", "sum"),
            turnover=("value", "sum"),
        )
    )
    chosen = chosen.merge(
        activity,
        on=["secid", "tradedate"],
        how="left",
        validate="one_to_one",
    )

    calendar_positions = {date: i for i, date in enumerate(calendar)}
    records = []
    for ticker, group in chosen.groupby("secid", sort=True):
        previous_close = None
        previous_position = None
        segment = 0
        for row in group.itertuples(index=False):
            date = pd.Timestamp(row.tradedate)
            position = calendar_positions.get(date)
            close = float(row.adjusted_close) if pd.notna(row.adjusted_close) and row.adjusted_close > 0 else np.nan
            log_return = np.nan
            interval_days = np.nan

            if position is None:
                continue
            if previous_position is not None:
                interval_days = int((date - previous_date).days)
                if position == previous_position + 1 and np.isfinite(close) and np.isfinite(previous_close):
                    log_return = float(np.log(close / previous_close))
                elif position > previous_position + 1:
                    segment += 1

            records.append({
                "observation_date": date,
                "instrument_id": f"MOEX_STOCK:{ticker}",
                "asset_label": ticker,
                "asset_class": "EQUITY",
                "proxy_type": "adjusted_spot_proxy",
                "source": "moex_daily_adjusted.sqlite:adjusted_daily_bars",
                "source_symbol": ticker,
                "close": close,
                "volume": float(row.volume) if pd.notna(row.volume) else np.nan,
                "turnover": float(row.turnover) if pd.notna(row.turnover) else np.nan,
                "log_return_1": log_return,
                "simple_return_1": float(np.expm1(log_return)) if np.isfinite(log_return) else np.nan,
                "return_interval_days": interval_days,
                "continuity_segment": int(segment),
            })

            if np.isfinite(close):
                previous_close = close
                previous_position = position
                previous_date = date
            else:
                previous_close = None
                previous_position = None
                previous_date = date
                segment += 1

    frame = pd.DataFrame.from_records(records)
    if frame.empty:
        raise RuntimeError("No usable adjusted stock-price rows after board selection.")
    return frame


def load_macro_proxy(path: Path) -> tuple[pd.DataFrame, dict]:
    """Reuse the already processed Global Macro observations and continuity rules."""
    log(f"Reading processed Global Macro observations (read-only): {path}")
    with readonly_connection(path) as conn:
        metadata = dict(conn.execute("SELECT key, value FROM metadata").fetchall())
        if metadata.get("processing_version") != EXPECTED_MACRO_PROCESSING_VERSION:
            raise RuntimeError(
                "Global Macro processed database version mismatch: "
                f"expected {EXPECTED_MACRO_PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        _require_columns(
            conn,
            "observations",
            {
                "instrument_id", "observation_date", "close", "volume", "turnover",
                "status", "continuity_segment",
            },
        )
        ids = tuple(MACRO_ASSETS)
        marks = ",".join("?" for _ in ids)
        rows = pd.read_sql_query(
            f"""
            SELECT instrument_id, observation_date, close, volume, turnover,
                   status, continuity_segment
            FROM observations
            WHERE instrument_id IN ({marks})
            ORDER BY instrument_id, observation_date, source_candle_time
            """,
            conn,
            params=list(ids),
        )

    if rows.empty:
        raise RuntimeError("No selected tradable Global Macro series found.")
    rows["observation_date"] = pd.to_datetime(rows["observation_date"], errors="coerce")
    rows["close"] = pd.to_numeric(rows["close"], errors="coerce")
    rows["volume"] = pd.to_numeric(rows["volume"], errors="coerce")
    rows["turnover"] = pd.to_numeric(rows["turnover"], errors="coerce")
    rows["continuity_segment"] = pd.to_numeric(rows["continuity_segment"], errors="coerce")
    rows = rows.loc[
        rows["status"].eq("USABLE")
        & rows["close"].notna()
        & rows["close"].gt(0)
    ].copy()

    records = []
    for instrument_id, group in rows.groupby("instrument_id", sort=True):
        if instrument_id not in MACRO_ASSETS:
            continue
        label, asset_class, proxy_type = MACRO_ASSETS[instrument_id]
        group = group.sort_values("observation_date", kind="mergesort")
        if group["observation_date"].duplicated().any():
            raise RuntimeError(f"Multiple usable daily closes for {instrument_id} on one date.")
        previous_close = None
        previous_segment = None
        previous_date = None
        for row in group.itertuples(index=False):
            close = float(row.close)
            segment = int(row.continuity_segment)
            log_return = np.nan
            interval_days = np.nan
            if previous_close is not None and previous_segment == segment:
                log_return = float(np.log(close / previous_close))
                interval_days = int((row.observation_date - previous_date).days)
            records.append({
                "observation_date": pd.Timestamp(row.observation_date),
                "instrument_id": instrument_id,
                "asset_label": label,
                "asset_class": asset_class,
                "proxy_type": proxy_type,
                "source": "global_macro_processed.sqlite:observations",
                "source_symbol": instrument_id,
                "close": close,
                "volume": float(row.volume) if pd.notna(row.volume) else np.nan,
                "turnover": float(row.turnover) if pd.notna(row.turnover) else np.nan,
                "log_return_1": log_return,
                "simple_return_1": float(np.expm1(log_return)) if np.isfinite(log_return) else np.nan,
                "return_interval_days": interval_days,
                "continuity_segment": segment,
            })
            previous_close = close
            previous_segment = segment
            previous_date = pd.Timestamp(row.observation_date)

    frame = pd.DataFrame.from_records(records)
    if frame.empty:
        raise RuntimeError("Selected Global Macro series have no usable closes.")
    return frame, metadata


def build(stock_db: Path, macro_db: Path, output: Path, metadata_path: Path) -> dict:
    stock = load_stock_proxy(stock_db)
    macro, macro_metadata = load_macro_proxy(macro_db)
    panel = pd.concat([stock, macro], ignore_index=True)

    panel["observation_date"] = pd.to_datetime(panel["observation_date"], errors="coerce")
    panel["close"] = pd.to_numeric(panel["close"], errors="coerce")
    panel = panel.sort_values(
        ["instrument_id", "observation_date"], kind="mergesort"
    ).reset_index(drop=True)

    if panel.duplicated(["instrument_id", "observation_date"]).any():
        duplicate = panel.loc[
            panel.duplicated(["instrument_id", "observation_date"], keep=False),
            ["instrument_id", "observation_date"],
        ].head(10)
        raise RuntimeError(
            "Duplicate instrument/date rows in combined panel:\n"
            + duplicate.to_string(index=False)
        )

    # Keep only observed closes. No forward-fill, synthetic prices, or interpolation.
    panel = panel.loc[panel["close"].notna() & panel["close"].gt(0)].copy()
    panel["observation_date"] = panel["observation_date"].dt.normalize()

    output.parent.mkdir(parents=True, exist_ok=True)
    _atomic_parquet(panel, output)

    summary = (
        panel.groupby(["asset_class", "proxy_type"], dropna=False)
        .agg(
            instruments=("instrument_id", "nunique"),
            observations=("instrument_id", "size"),
            first_date=("observation_date", "min"),
            last_date=("observation_date", "max"),
        )
        .reset_index()
    )
    instrument_summary = (
        panel.groupby(["instrument_id", "asset_label", "asset_class", "proxy_type"], dropna=False)
        .agg(
            observations=("observation_date", "size"),
            first_date=("observation_date", "min"),
            last_date=("observation_date", "max"),
        )
        .reset_index()
    )

    payload = {
        "pipeline_version": PIPELINE_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "output_path": str(output.resolve()),
        "rows": int(len(panel)),
        "instruments": int(panel["instrument_id"].nunique()),
        "date_min": str(panel["observation_date"].min().date()),
        "date_max": str(panel["observation_date"].max().date()),
        "stock_source": file_fingerprint(stock_db),
        "macro_source": file_fingerprint(macro_db),
        "macro_processing_version": macro_metadata.get("processing_version"),
        "rules": {
            "stocks": (
                "All observed SECIDs in the existing adjusted MOEX database, TQBR/EQBR only; "
                "TQBR price priority with EQBR fallback; GAZC/GAZS/GAZT excluded; "
                "2022-02-28 through 2022-03-23 excluded, matching the existing stock panel."
            ),
            "global_macro": (
                "Reuses the existing processed Global Macro observations, USABLE rows only, "
                "and stored continuity_segment; includes the ten existing tradable research "
                "series, excludes context markers and volume-only CNYRUBF/IMOEXF."
            ),
            "returns": (
                "One-observation log/simple returns only within an unbroken continuity segment. "
                "For MOEX stocks, return is emitted only when the prior approved-board market "
                "calendar session also has a usable close for that ticker."
            ),
            "missing_data": "No forward-fill, interpolation, synthetic bars, or invented prices.",
            "price_interpretation": (
                "This is a spot/underlying proxy panel, not futures history or executable futures PnL. "
                "BRENT_FUT_YAHOO, GOLD_FUT_YAHOO and COPPER_FUT_YAHOO are vendor continuous-futures "
                "proxies, not verified spot prices. Adjusted MOEX prices do not reinvest cash dividends."
            ),
            "universe": (
                "Historical observed stock securities are retained with their actual first/last "
                "observation dates; no current-constituent filter or future membership is applied."
            ),
        },
        "class_summary": summary.to_dict(orient="records"),
        "instrument_summary": instrument_summary.to_dict(orient="records"),
    }
    _atomic_json(payload, metadata_path)

    log(f"Parquet written: {output}")
    log(f"Rows: {len(panel):,} | instruments: {panel['instrument_id'].nunique():,}")
    log(f"Date range: {panel['observation_date'].min().date()} .. {panel['observation_date'].max().date()}")
    log(f"Metadata: {metadata_path}")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build the Futures Psycho spot-proxy panel from existing local SQLite sources."
    )
    parser.add_argument("--stock-db", type=Path, default=STOCK_DB_DEFAULT)
    parser.add_argument("--macro-db", type=Path, default=MACRO_DB_DEFAULT)
    parser.add_argument("--output", type=Path, default=OUTPUT_DEFAULT)
    parser.add_argument("--metadata", type=Path, default=METADATA_DEFAULT)
    args = parser.parse_args()

    build(args.stock_db, args.macro_db, args.output, args.metadata)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
