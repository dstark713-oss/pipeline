from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ...volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, PROCESSING_VERSION

ROOT = Path(__file__).resolve().parents[4]
TARGET_IDS = (
    "IMOEX", "RGBI", "CNYRUB_TOM", "SP500_INDEX", "NASDAQ100_INDEX",
    "BTCUSDT_SPOT", "ETHUSDT_SPOT", "BRENT_FUT_YAHOO",
    "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO",
)
MACRO_IDS = ("DXY", "US10Y", "US5Y", "US13W")
SOURCE_IDS = TARGET_IDS + MACRO_IDS
YIELD_IDS = frozenset({"US10Y", "US5Y", "US13W"})
CRYPTO_IDS = frozenset({"BTCUSDT_SPOT", "ETHUSDT_SPOT"})
VENDOR_CONTINUOUS_IDS = frozenset({
    "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"
})


@dataclass(frozen=True)
class InstrumentSeries:
    instrument_id: str
    dates: np.ndarray
    source_times: np.ndarray
    closes: np.ndarray
    segments: np.ndarray
    changes: np.ndarray


@dataclass(frozen=True)
class PanelInputs:
    processed_metadata: dict[str, str]
    decision_metadata: dict[str, str]
    decision_dates: np.ndarray
    series: dict[str, InstrumentSeries]
    feature_rows: dict[tuple[str, str], dict]
    calendar_states: dict[tuple[str, str], str]


def _connect_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def _load_processed(path: Path) -> tuple[dict[str, str], dict[str, InstrumentSeries]]:
    conn = _connect_readonly(path)
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Processed DB version mismatch: expected {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        placeholders = ",".join("?" for _ in SOURCE_IDS)
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, source_candle_time, close,
                       status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            SOURCE_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[str, list[dict]] = {iid: [] for iid in SOURCE_IDS}
    for raw in rows:
        grouped[raw["instrument_id"]].append(dict(raw))

    missing = [iid for iid, values in grouped.items() if not values]
    if missing:
        raise RuntimeError(f"Required H6 source series missing: {missing}")

    result: dict[str, InstrumentSeries] = {}
    for iid, raw_rows in grouped.items():
        # The approved decision panel uses the first usable row on a date:
        # bisect_left(date) - 1 selects that row when duplicate dates exist.
        usable_by_date: dict[str, dict] = {}
        for row in raw_rows:
            if row["status"] != "USABLE" or row["close"] is None:
                continue
            usable_by_date.setdefault(str(row["observation_date"]), row)
        records = [usable_by_date[d] for d in sorted(usable_by_date)]
        dates = np.asarray([r["observation_date"] for r in records], dtype="datetime64[D]")
        source_times = np.asarray([r["source_candle_time"] for r in records], dtype=object)
        closes = np.asarray([r["close"] for r in records], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in records], dtype=int)
        changes = np.full(len(records), np.nan, dtype=float)
        if len(records) > 1:
            same_segment = segments[1:] == segments[:-1]
            if iid in YIELD_IDS:
                valid = same_segment
                changes[1:][valid] = np.diff(closes)[valid] * 10.0
            else:
                valid = same_segment & (closes[1:] > 0) & (closes[:-1] > 0)
                changes[1:][valid] = np.log(closes[1:][valid] / closes[:-1][valid])
        result[iid] = InstrumentSeries(
            iid, dates, source_times, closes, segments, changes
        )
    return metadata, result


def _load_decision_panel(
    path: Path, processed_metadata: dict[str, str]
) -> tuple[dict[str, str], np.ndarray, dict[tuple[str, str], dict], dict[tuple[str, str], str]]:
    conn = _connect_readonly(path)
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        expected = {
            "source_processing_version": processed_metadata.get("processing_version"),
            "source_inventory_fingerprint": processed_metadata.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": processed_metadata.get("sample_upper_bound_inclusive"),
        }
        mismatches = {
            key: (metadata.get(key), value)
            for key, value in expected.items()
            if value is not None and metadata.get(key) != value
        }
        if mismatches:
            raise RuntimeError(f"Canonical decision panel does not match processed DB: {mismatches}")
        expected_rule = "00:05 UTC on D; features use only observations dated before D"
        if metadata.get("decision_timestamp_rule") != expected_rule:
            raise RuntimeError(
                "Canonical decision timestamp rule changed: "
                f"{metadata.get('decision_timestamp_rule')!r}"
            )
        decision_dates = np.asarray([
            r[0] for r in conn.execute(
                "SELECT decision_date FROM decision_points ORDER BY decision_date"
            )
        ], dtype="datetime64[D]")
        if not len(decision_dates):
            raise RuntimeError("Canonical decision panel has no decision dates")

        placeholders = ",".join("?" for _ in SOURCE_IDS)
        feature_rows: dict[tuple[str, str], dict] = {}
        for raw in conn.execute(
            f"""SELECT decision_date, instrument_id, feature_status, pit_eligibility,
                       source_observation_date, feature_age_days, feature_close,
                       crypto_weekend_return, crypto_weekend_start_date,
                       crypto_weekend_end_date, crypto_weekend_interval_days,
                       crypto_weekend_status
                FROM features
                WHERE instrument_id IN ({placeholders})""",
            SOURCE_IDS,
        ):
            row = dict(raw)
            feature_rows[(row["decision_date"], row["instrument_id"])] = row

        calendar_states = {
            (r["instrument_id"], r["calendar_date"]): r["state"]
            for r in conn.execute(
                f"""SELECT instrument_id, calendar_date, state FROM calendar
                    WHERE instrument_id IN ({placeholders})""",
                SOURCE_IDS,
            )
        }
    finally:
        conn.close()

    expected_rows = len(decision_dates) * len(SOURCE_IDS)
    if len(feature_rows) != expected_rows:
        raise RuntimeError(
            "Canonical PIT feature grid is incomplete: "
            f"{len(feature_rows)} rows, expected {expected_rows}"
        )
    return metadata, decision_dates, feature_rows, calendar_states


def load_inputs(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
) -> PanelInputs:
    processed_metadata, series = _load_processed(processed_path)
    decision_metadata, decision_dates, feature_rows, calendar_states = _load_decision_panel(
        decision_path, processed_metadata
    )
    return PanelInputs(
        processed_metadata, decision_metadata, decision_dates,
        series, feature_rows, calendar_states,
    )
