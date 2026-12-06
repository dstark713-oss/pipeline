from __future__ import annotations

import argparse
import json
import logging
import random
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "data" / "gm_dataset" / "global_macro.sqlite"
MOEX_BASE = "https://iss.moex.com/iss"
DEFAULT_FROM = "1990-01-01"
PAGE_SIZE = 100
REQUEST_TIMEOUT = 45
MAX_RETRIES = 5
REQUEST_DELAY = 0.20
LOG = logging.getLogger("global_macro.downloads")


@dataclass(frozen=True)
class Instrument:
    instrument_id: str
    source: str
    symbol: str
    description: str
    series_role: str = "price"
    market: str | None = None
    engine: str | None = None
    board: str | None = None
    has_volume: bool = True
    notes: str | None = None


# MOEX daily candles (interval=24), not /history trade-result records.
MOEX_INSTRUMENTS = (
    Instrument(
        "CNYRUB_TOM", "moex_iss", "CNYRUB_TOM",
        "CNY/RUB TOM spot FX", engine="currency", market="selt",
        board="CETS", has_volume=False,
        notes="Spot OHLC only. ISS volume/value deliberately not used.",
    ),
    Instrument(
        "IMOEX", "moex_iss", "IMOEX",
        "MOEX Russia Index", engine="stock", market="index",
        has_volume=False,
        notes="Index OHLC only; no volume series.",
    ),
    Instrument(
        "RGBI", "moex_iss", "RGBI",
        "MOEX Government Bond Index", engine="stock", market="index",
        has_volume=False,
        notes="Index OHLC only; no volume series.",
    ),
    Instrument(
        "CNYRUBF", "moex_iss", "CNYRUBF",
        "CNY/RUB perpetual futures volume proxy", series_role="volume_proxy",
        engine="futures", market="forts", board="RFUD", has_volume=True,
        notes="Separate futures series; never splice its prices into CNYRUB_TOM.",
    ),
    Instrument(
        "IMOEXF", "moex_iss", "IMOEXF",
        "IMOEX perpetual futures volume proxy", series_role="volume_proxy",
        engine="futures", market="forts", board="RFUD", has_volume=True,
        notes="Separate futures series; never splice its prices into IMOEX.",
    ),
)

BYBIT_INSTRUMENTS = (
    Instrument("BTCUSDT_SPOT", "bybit", "BTCUSDT", "Bitcoin spot, USDT quoted",
               has_volume=True, notes="Bybit spot daily candles."),
    Instrument("ETHUSDT_SPOT", "bybit", "ETHUSDT", "Ether spot, USDT quoted",
               has_volume=True, notes="Bybit spot daily candles."),
)

# Yahoo cash indices, context markers and vendor continuous commodity-futures
# series. Quarterly-contract seams will be audited after the initial download.
YAHOO_INSTRUMENTS = (
    Instrument("SP500_INDEX", "yahoo", "^GSPC", "S&P 500 cash index", has_volume=False),
    Instrument("NASDAQ100_INDEX", "yahoo", "^NDX", "Nasdaq-100 cash index", has_volume=False),
    Instrument("BRENT_FUT_YAHOO", "yahoo", "BZ=F", "Brent crude oil futures, Yahoo vendor series",
               series_role="futures_vendor_series", has_volume=True,
               notes="Yahoo continuous futures symbol; audit quarterly-contract seams before use."),
    Instrument("GOLD_FUT_YAHOO", "yahoo", "GC=F", "COMEX gold futures, Yahoo vendor series",
               series_role="futures_vendor_series", has_volume=True,
               notes="Yahoo continuous futures symbol; audit quarterly-contract seams before use."),
    Instrument("COPPER_FUT_YAHOO", "yahoo", "HG=F", "COMEX copper futures, Yahoo vendor series",
               series_role="futures_vendor_series", has_volume=True,
               notes="Yahoo continuous futures symbol; audit quarterly-contract seams before use."),
    Instrument("US10Y", "yahoo", "^TNX", "US 10-year Treasury yield index",
               has_volume=False, notes="Yahoo ^TNX is conventionally quoted as yield multiplied by 10."),
    Instrument("US5Y", "yahoo", "^FVX", "US 5-year Treasury yield index",
               has_volume=False, notes="Yahoo ^FVX is conventionally quoted as yield multiplied by 10."),
    Instrument("US13W", "yahoo", "^IRX", "US 13-week Treasury bill yield index",
               has_volume=False, notes="Yahoo ^IRX is conventionally quoted as yield multiplied by 10."),
    Instrument("DXY", "yahoo", "DX-Y.NYB", "US Dollar Index", has_volume=False),
    Instrument("VIX", "yahoo", "^VIX", "CBOE Volatility Index", has_volume=False),
)

ALL_INSTRUMENTS = MOEX_INSTRUMENTS + BYBIT_INSTRUMENTS + YAHOO_INSTRUMENTS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download initial daily OHLC candles into the isolated global macro SQLite dataset."
    )
    parser.add_argument("--from-date", default=DEFAULT_FROM,
                        help="Inclusive first date (YYYY-MM-DD).")
    parser.add_argument("--till-date", default=date.today().isoformat(),
                        help="Inclusive last date (YYYY-MM-DD).")
    parser.add_argument("--db-path", default=str(DB_PATH),
                        help="SQLite database path; defaults to data/gm_dataset/global_macro.sqlite.")
    parser.add_argument("--source", choices=("all", "moex", "bybit", "yahoo"), default="all")
    parser.add_argument("--instrument", action="append", default=[],
                        help="Optional instrument_id filter; may be repeated.")
    parser.add_argument("--delay", type=float, default=REQUEST_DELAY)
    parser.add_argument("--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="INFO")
    return parser.parse_args()


def validate_dates(start: str, end: str) -> None:
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    if first > last:
        raise ValueError("--from-date must not be later than --till-date")


def connect_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS instruments (
            instrument_id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            source_symbol TEXT NOT NULL,
            description TEXT NOT NULL,
            series_role TEXT NOT NULL,
            market TEXT,
            engine TEXT,
            board TEXT,
            has_volume INTEGER NOT NULL,
            notes TEXT,
            first_seen_at_utc TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS candles (
            instrument_id TEXT NOT NULL REFERENCES instruments(instrument_id),
            timeframe TEXT NOT NULL,
            candle_time TEXT NOT NULL,
            candle_end TEXT,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL,
            turnover REAL,
            is_partial INTEGER NOT NULL DEFAULT 0,
            source_payload TEXT NOT NULL,
            fetched_at_utc TEXT NOT NULL,
            PRIMARY KEY (instrument_id, timeframe, candle_time)
        );

        CREATE INDEX IF NOT EXISTS idx_candles_time
        ON candles(timeframe, candle_time);

        CREATE INDEX IF NOT EXISTS idx_candles_role_time
        ON candles(instrument_id, candle_time);

        CREATE TABLE IF NOT EXISTS download_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            instrument_id TEXT NOT NULL,
            started_at_utc TEXT NOT NULL,
            finished_at_utc TEXT,
            status TEXT NOT NULL,
            rows_received INTEGER NOT NULL DEFAULT 0,
            rows_inserted INTEGER NOT NULL DEFAULT 0,
            first_candle TEXT,
            last_candle TEXT,
            error TEXT
        );
    """)
    conn.commit()
    return conn


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def register_instrument(conn: sqlite3.Connection, item: Instrument) -> None:
    conn.execute("""
        INSERT INTO instruments (
            instrument_id, source, source_symbol, description, series_role,
            market, engine, board, has_volume, notes, first_seen_at_utc
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(instrument_id) DO UPDATE SET
            source=excluded.source, source_symbol=excluded.source_symbol,
            description=excluded.description, series_role=excluded.series_role,
            market=excluded.market, engine=excluded.engine, board=excluded.board,
            has_volume=excluded.has_volume, notes=excluded.notes
    """, (item.instrument_id, item.source, item.symbol, item.description,
          item.series_role, item.market, item.engine, item.board,
          int(item.has_volume), item.notes, utc_now()))
    conn.commit()


def request_json(url: str, delay: float) -> dict[str, Any]:
    headers = {"User-Agent": "global-macro-research/1.0", "Accept": "application/json"}
    for attempt in range(MAX_RETRIES):
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                if response.status != 200:
                    raise RuntimeError(f"Unexpected HTTP status {response.status}")
                result = json.loads(response.read().decode("utf-8"))
                if not isinstance(result, dict):
                    raise ValueError("Expected JSON object response")
                time.sleep(delay)
                return result
        except urllib.error.HTTPError as exc:
            retryable = exc.code in (408, 425, 429, 500, 502, 503, 504)
            if not retryable or attempt == MAX_RETRIES - 1:
                raise
            wait = min(60.0, 2 ** attempt + random.random())
            LOG.warning("HTTP %s; retrying in %.1fs", exc.code, wait)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
            if attempt == MAX_RETRIES - 1:
                raise
            wait = min(60.0, 2 ** attempt + random.random())
            LOG.warning("Request failed; retrying in %.1fs", wait)
            time.sleep(wait)
    raise RuntimeError(f"Request failed after retries: {url}")


def moex_url(item: Instrument, start_date: str, end_date: str, offset: int) -> str:
    if item.board:
        path = (f"/engines/{item.engine}/markets/{item.market}/boards/{item.board}"
                f"/securities/{urllib.parse.quote(item.symbol, safe='')}/candles.json")
    else:
        path = (f"/engines/{item.engine}/markets/{item.market}"
                f"/securities/{urllib.parse.quote(item.symbol, safe='')}/candles.json")
    params = {
        "from": start_date, "till": end_date, "interval": "24",
        "start": str(offset), "limit": str(PAGE_SIZE),
        "iss.meta": "off", "iss.only": "candles",
        "candles.columns": "open,close,high,low,value,volume,begin,end",
    }
    return f"{MOEX_BASE}{path}?{urllib.parse.urlencode(params)}"


def iter_moex_candles(item: Instrument, start_date: str, end_date: str,
                      delay: float):
    offset = 0
    while True:
        payload = request_json(moex_url(item, start_date, end_date, offset), delay)
        block = payload.get("candles")
        if not isinstance(block, dict):
            raise ValueError(f"{item.symbol}: MOEX response has no candles block")
        columns, rows = block.get("columns"), block.get("data")
        if not isinstance(columns, list) or not isinstance(rows, list):
            raise ValueError(f"{item.symbol}: malformed candles block")
        if not rows:
            break
        for raw in rows:
            row = dict(zip(columns, raw))
            candle_time = row.get("begin")
            if not candle_time:
                continue
            # MOEX's candle volume/value are deliberately discarded for the
            # two spot/index series identified by the user as volume-less.
            volume = row.get("volume") if item.has_volume else None
            turnover = row.get("value") if item.has_volume else None
            yield {
                "candle_time": str(candle_time),
                "candle_end": row.get("end"),
                "open": row.get("open"), "high": row.get("high"),
                "low": row.get("low"), "close": row.get("close"),
                "volume": volume, "turnover": turnover,
                "source_payload": json.dumps(row, ensure_ascii=False, separators=(",", ":")),
            }
        offset += len(rows)
        if len(rows) < PAGE_SIZE:
            break


def iter_bybit_candles(item: Instrument, start_date: str, end_date: str,
                       delay: float):
    try:
        from pybit.unified_trading import HTTP
    except ImportError as exc:
        raise RuntimeError("Missing dependency 'pybit'. Install it with: pip install pybit") from exc

    client = HTTP(testnet=False)
    start_ms = int(datetime.combine(date.fromisoformat(start_date), datetime.min.time(),
                                    tzinfo=timezone.utc).timestamp() * 1000)
    # Bybit end is inclusive; include the final date's full UTC day.
    end_ms = int(datetime.combine(date.fromisoformat(end_date), datetime.max.time(),
                                  tzinfo=timezone.utc).timestamp() * 1000)
    cursor_end = end_ms
    seen: set[int] = set()
    while cursor_end >= start_ms:
        response = client.get_kline(
            category="spot", symbol=item.symbol, interval="D",
            start=start_ms, end=cursor_end, limit=1000,
        )
        if response.get("retCode") != 0:
            raise RuntimeError(f"Bybit {item.symbol}: {response.get('retMsg')}")
        rows = response.get("result", {}).get("list", [])
        if not rows:
            break
        parsed = sorted(rows, key=lambda x: int(x[0]))
        for row in parsed:
            stamp = int(row[0])
            if stamp in seen:
                continue
            seen.add(stamp)
            candle_dt = datetime.fromtimestamp(stamp / 1000, tz=timezone.utc)
            if candle_dt.date() < date.fromisoformat(start_date) or candle_dt.date() > date.fromisoformat(end_date):
                continue
            payload = {
                "startTime": row[0], "open": row[1], "high": row[2],
                "low": row[3], "close": row[4], "volume": row[5],
                "turnover": row[6],
            }
            yield {
                "candle_time": candle_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "candle_end": None, "open": row[1], "high": row[2],
                "low": row[3], "close": row[4], "volume": row[5],
                "turnover": row[6],
                "source_payload": json.dumps(payload, separators=(",", ":")),
            }
        oldest = min(int(row[0]) for row in rows)
        next_cursor_end = oldest - 1
        if next_cursor_end >= cursor_end or oldest <= start_ms or len(rows) < 1000:
            break
        cursor_end = next_cursor_end
        time.sleep(delay)


def iter_yahoo_candles(item: Instrument, start_date: str, end_date: str,
                       delay: float):
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("Missing dependency 'yfinance'. Install it with: pip install yfinance") from exc

    # yfinance end is exclusive. Request one day beyond the inclusive end date.
    exclusive_end = (date.fromisoformat(end_date)).toordinal()
    end_exclusive = date.fromordinal(exclusive_end + 1).isoformat()
    frame = yf.Ticker(item.symbol).history(
        start=start_date, end=end_exclusive, interval="1d",
        auto_adjust=False, actions=True, repair=False, keepna=True,
        prepost=True, raise_errors=True,
    )
    if frame is None or frame.empty:
        raise RuntimeError(f"Yahoo returned no daily candles for {item.symbol}")
    for index, row in frame.iterrows():
        stamp = index
        if getattr(stamp, "tzinfo", None) is not None:
            stamp = stamp.tz_convert("UTC")
        candle_time = stamp.strftime("%Y-%m-%d %H:%M:%S")
        raw = {}
        for key, value in row.items():
            try:
                raw[str(key)] = None if value != value else float(value)
            except (TypeError, ValueError):
                raw[str(key)] = str(value)
        def number(key: str):
            value = row.get(key)
            try:
                return None if value != value else float(value)
            except (TypeError, ValueError):
                return None
        yield {
            "candle_time": candle_time, "candle_end": None,
            "open": number("Open"), "high": number("High"),
            "low": number("Low"), "close": number("Close"),
            "volume": number("Volume") if item.has_volume else None, "turnover": None,
            "source_payload": json.dumps(raw, ensure_ascii=False, separators=(",", ":")),
        }
    time.sleep(delay)


def store_candles(conn: sqlite3.Connection, item: Instrument, candles) -> tuple[int, int, str | None, str | None]:
    received = inserted = 0
    dates: list[str] = []
    fetched_at = utc_now()
    for candle in candles:
        received += 1
        stamp = candle["candle_time"]
        dates.append(stamp)
        cursor = conn.execute("""
            INSERT INTO candles (
                instrument_id, timeframe, candle_time, candle_end,
                open, high, low, close, volume, turnover, is_partial,
                source_payload, fetched_at_utc
            ) VALUES (?, '1d', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(instrument_id, timeframe, candle_time) DO UPDATE SET
                candle_end=excluded.candle_end, open=excluded.open,
                high=excluded.high, low=excluded.low, close=excluded.close,
                volume=excluded.volume, turnover=excluded.turnover,
                is_partial=excluded.is_partial,
                source_payload=excluded.source_payload,
                fetched_at_utc=excluded.fetched_at_utc
        """, (item.instrument_id, stamp, candle.get("candle_end"),
              _float_or_none(candle.get("open")), _float_or_none(candle.get("high")),
              _float_or_none(candle.get("low")), _float_or_none(candle.get("close")),
              _float_or_none(candle.get("volume")), _float_or_none(candle.get("turnover")),
              int(stamp[:10] >= date.today().isoformat()),
              candle["source_payload"], fetched_at))
        inserted += max(cursor.rowcount, 0)
    # One instrument is one transaction: a failed request cannot leave a
    # misleading partially downloaded series in the database.
    conn.commit()
    return received, inserted, min(dates) if dates else None, max(dates) if dates else None


def _float_or_none(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def download_one(conn: sqlite3.Connection, item: Instrument,
                 start_date: str, end_date: str, delay: float) -> dict[str, Any]:
    register_instrument(conn, item)
    started = utc_now()
    run_id = conn.execute("""
        INSERT INTO download_runs (source, instrument_id, started_at_utc, status)
        VALUES (?, ?, ?, 'running')
    """, (item.source, item.instrument_id, started)).lastrowid
    conn.commit()
    try:
        if item.source == "moex_iss":
            iterator = iter_moex_candles(item, start_date, end_date, delay)
        elif item.source == "bybit":
            iterator = iter_bybit_candles(item, start_date, end_date, delay)
        elif item.source == "yahoo":
            iterator = iter_yahoo_candles(item, start_date, end_date, delay)
        else:
            raise ValueError(f"Unsupported source: {item.source}")
        received, inserted, first, last = store_candles(conn, item, iterator)
        status, error = ("success", None) if received else ("empty", "No candles returned")
    except Exception as exc:
        conn.rollback()
        received = inserted = 0
        first = last = None
        status, error = "error", f"{type(exc).__name__}: {exc}"
        LOG.exception("%s download failed", item.instrument_id)
    conn.execute("""
        UPDATE download_runs SET finished_at_utc=?, status=?, rows_received=?,
            rows_inserted=?, first_candle=?, last_candle=?, error=?
        WHERE run_id=?
    """, (utc_now(), status, received, inserted, first, last, error, run_id))
    conn.commit()
    return {
        "instrument_id": item.instrument_id, "source": item.source,
        "status": status, "rows_received": received, "rows_upserted": inserted,
        "first_candle": first, "last_candle": last, "error": error,
    }


def select_instruments(source: str, ids: list[str]) -> list[Instrument]:
    items = list(ALL_INSTRUMENTS)
    if source != "all":
        wanted_source = {"moex": "moex_iss", "bybit": "bybit", "yahoo": "yahoo"}[source]
        items = [item for item in items if item.source == wanted_source]
    if ids:
        unknown = set(ids) - {item.instrument_id for item in ALL_INSTRUMENTS}
        if unknown:
            raise ValueError(f"Unknown instrument_id(s): {', '.join(sorted(unknown))}")
        items = [item for item in items if item.instrument_id in set(ids)]
    return items


def write_coverage_report(conn: sqlite3.Connection, path: Path) -> None:
    rows = conn.execute("""
        SELECT i.instrument_id, i.source, i.source_symbol, i.series_role,
               i.has_volume, COUNT(c.candle_time) AS candle_count,
               MIN(c.candle_time) AS first_candle,
               MAX(c.candle_time) AS last_candle,
               SUM(CASE WHEN c.open IS NULL OR c.high IS NULL OR
                             c.low IS NULL OR c.close IS NULL THEN 1 ELSE 0 END) AS null_ohlc,
               SUM(CASE WHEN c.volume IS NOT NULL THEN 1 ELSE 0 END) AS volume_rows,
               SUM(CASE WHEN c.is_partial=1 THEN 1 ELSE 0 END) AS partial_rows,
               SUM(CASE WHEN c.high < c.low OR c.open > c.high OR
                             c.open < c.low OR c.close > c.high OR
                             c.close < c.low THEN 1 ELSE 0 END) AS invalid_ohlc
        FROM instruments i LEFT JOIN candles c
          ON c.instrument_id=i.instrument_id AND c.timeframe='1d'
        GROUP BY i.instrument_id
        ORDER BY i.source, i.instrument_id
    """).fetchall()
    report = {
        "generated_at_utc": utc_now(),
        "database": str(path),
        "timeframe": "1d",
        "instruments": [dict(row) for row in rows],
        "notes": [
            "This is a coverage report, not a data-quality certification.",
            "CNYRUB_TOM and IMOEX have volume intentionally stored as NULL.",
            "CNYRUBF and IMOEXF are separate volume-proxy series; their prices are not spliced into spot/index series.",
            "BZ=F, GC=F and HG=F are Yahoo vendor futures series; quarterly-contract seams require a later audit.",
            "Current-session refresh logic is intentionally not implemented in this initial historical loader.",
        ],
    }
    report_path = path.parent / "coverage_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    validate_dates(args.from_date, args.till_date)
    items = select_instruments(args.source, args.instrument)
    db_path = Path(args.db_path)
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path
    conn = connect_db(db_path)
    results = []
    try:
        for item in items:
            LOG.info("Downloading %s (%s)", item.instrument_id, item.symbol)
            result = download_one(conn, item, args.from_date, args.till_date, args.delay)
            results.append(result)
            LOG.info("%s: %s rows; %s -> %s; status=%s",
                     item.instrument_id, result["rows_received"],
                     result["first_candle"], result["last_candle"], result["status"])
        write_coverage_report(conn, db_path)
    finally:
        conn.close()

    print("\nDOWNLOAD SUMMARY")
    print("-" * 72)
    for row in results:
        print(f"{row['instrument_id']:16} {row['status']:8} "
              f"{row['rows_received']:>8,}  {row['first_candle']} -> {row['last_candle']}")
        if row["error"]:
            print(f"  ERROR: {row['error']}")
    print(f"SQLite: {db_path}")
    print(f"Coverage: {db_path.parent / 'coverage_report.json'}")
    return 0 if all(row["status"] == "success" for row in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
