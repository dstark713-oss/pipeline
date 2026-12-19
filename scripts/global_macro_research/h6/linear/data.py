from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ...volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, PROCESSING_VERSION

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_linear"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_phase2_linear_report.md"

TARGET_IDS = (
    "IMOEX", "BTCUSDT_SPOT", "ETHUSDT_SPOT", "NASDAQ100_INDEX",
    "SP500_INDEX", "COPPER_FUT_YAHOO", "BRENT_FUT_YAHOO",
    "GOLD_FUT_YAHOO", "RGBI", "CNYRUB_TOM",
)
# Full EDA-approved Layer 1 target/source allowlist. No source is selected from outcomes.
SOURCE_MAP = {
    "IMOEX": ("SP500_INDEX", "NASDAQ100_INDEX", "VIX", "BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO", "RGBI"),
    "RGBI": ("CNYRUB_TOM", "IMOEX", "SP500_INDEX", "NASDAQ100_INDEX", "VIX", "DXY"),
    "CNYRUB_TOM": ("BRENT_FUT_YAHOO", "RGBI"),
    "SP500_INDEX": ("NASDAQ100_INDEX", "VIX", "BTCUSDT_SPOT", "ETHUSDT_SPOT", "COPPER_FUT_YAHOO", "US5Y", "US10Y"),
    "NASDAQ100_INDEX": ("SP500_INDEX", "VIX", "BTCUSDT_SPOT", "ETHUSDT_SPOT", "COPPER_FUT_YAHOO"),
    "BTCUSDT_SPOT": ("ETHUSDT_SPOT", "SP500_INDEX", "NASDAQ100_INDEX", "VIX"),
    "ETHUSDT_SPOT": ("BTCUSDT_SPOT", "SP500_INDEX", "NASDAQ100_INDEX", "VIX"),
    "BRENT_FUT_YAHOO": ("COPPER_FUT_YAHOO", "IMOEX", "US10Y", "US5Y", "CNYRUB_TOM"),
    "GOLD_FUT_YAHOO": ("DXY", "COPPER_FUT_YAHOO", "US5Y", "US10Y"),
    "COPPER_FUT_YAHOO": ("BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "SP500_INDEX", "IMOEX", "DXY", "VIX"),
}
LOAD_IDS = tuple(sorted(set(TARGET_IDS) | {s for values in SOURCE_MAP.values() for s in values}))
HORIZONS = (5, 20)
SEED = 29


@dataclass(frozen=True)
class InstrumentSeries:
    instrument_id: str
    dates: np.ndarray
    closes: np.ndarray
    segments: np.ndarray
    returns: np.ndarray


def calculate_returns(
    instrument_id: str, closes: np.ndarray, segments: np.ndarray
) -> np.ndarray:
    """Price log returns, except Treasury marker changes expressed in bps."""
    values = np.asarray(closes, dtype=float)
    segment_ids = np.asarray(segments, dtype=int)
    returns = np.full(len(values), np.nan, dtype=float)
    if len(values) <= 1:
        return returns
    same_segment = segment_ids[1:] == segment_ids[:-1]
    if instrument_id in {"US5Y", "US10Y", "US13W"}:
        # Yahoo Treasury yield closes are quoted in percentage points.
        # A 0.01 percentage-point move equals one basis point.
        idx = np.flatnonzero(same_segment) + 1
        returns[idx] = np.diff(values)[same_segment] * 100.0
    else:
        valid = same_segment & (values[1:] > 0) & (values[:-1] > 0)
        idx = np.flatnonzero(valid) + 1
        returns[idx] = np.log(values[idx] / values[idx - 1])
    return returns


def load_series(path: Path = DEFAULT_DB) -> tuple[dict, dict[str, InstrumentSeries]]:
    """Read the fixed H6 universe from SQLite in read-only mode."""
    if not path.exists():
        raise FileNotFoundError(f"Processed SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Expected processing version {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        placeholders = ",".join("?" for _ in LOAD_IDS)
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, close, status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            LOAD_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[str, dict[str, dict]] = {iid: {} for iid in LOAD_IDS}
    for raw in rows:
        row = dict(raw)
        if row["status"] == "USABLE" and row["close"] is not None:
            grouped[row["instrument_id"]][str(row["observation_date"])] = row
    missing = [iid for iid, values in grouped.items() if not values]
    if missing:
        raise RuntimeError(f"Required H6 target/source series missing from processed DB: {missing}")

    result = {}
    for iid, by_date in grouped.items():
        records = [by_date[key] for key in sorted(by_date)]
        dates = np.asarray([r["observation_date"] for r in records], dtype="datetime64[D]")
        closes = np.asarray([r["close"] for r in records], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in records], dtype=int)
        returns = calculate_returns(iid, closes, segments)
        result[iid] = InstrumentSeries(iid, dates, closes, segments, returns)
    return metadata, result


def load_decision_dates(
    path: Path = DEFAULT_DECISION_DB, source_metadata: dict | None = None
) -> np.ndarray:
    if not path.exists():
        raise FileNotFoundError(f"Decision-panel SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if source_metadata is not None:
            expected = {
                "source_processing_version": source_metadata.get("processing_version"),
                "source_inventory_fingerprint": source_metadata.get("source_inventory_fingerprint"),
                "sample_upper_bound_inclusive": source_metadata.get("sample_upper_bound_inclusive"),
            }
            mismatches = {
                key: (metadata.get(key), value)
                for key, value in expected.items()
                if value is not None and metadata.get(key) != value
            }
            if mismatches:
                raise RuntimeError(f"Decision panel does not match processed database: {mismatches}")
        rows = conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        ).fetchall()
    finally:
        conn.close()
    if not rows:
        raise RuntimeError("Decision panel contains no decision_points")
    return np.asarray([r["decision_date"] for r in rows], dtype="datetime64[D]")


def future_label(
    series: InstrumentSeries, future_idx: int, anchor_idx: int, horizon: int
) -> tuple[float, pd.Timestamp | pd.NaT, str]:
    end_idx = future_idx + horizon - 1
    if future_idx >= len(series.dates) or end_idx >= len(series.dates):
        return np.nan, pd.NaT, "NO_FUTURE_HORIZON"
    values = series.returns[future_idx : future_idx + horizon]
    end_date = pd.Timestamp(series.dates[end_idx])
    if len(values) != horizon or not np.isfinite(values).all():
        return np.nan, end_date, "CONTINUITY_BREAK_OR_INVALID_RETURN"
    if series.segments[anchor_idx] != series.segments[end_idx]:
        return np.nan, end_date, "CONTINUITY_BREAK"
    return float(np.sum(values)), end_date, "OK"
