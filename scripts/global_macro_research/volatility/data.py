from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_DECISION_DB = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h3_a_logreg"
ASSETS = {
    "IMOEX": "IMOEX",
    "BTC": "BTCUSDT_SPOT",
    "ETH": "ETHUSDT_SPOT",
    "NASDAQ100": "NASDAQ100_INDEX",
    "SP500": "SP500_INDEX",
    "COPPER": "COPPER_FUT_YAHOO",
    "BRENT": "BRENT_FUT_YAHOO",
    "GOLD": "GOLD_FUT_YAHOO",
    "RGBI": "RGBI",
    "CNYRUB": "CNYRUB_TOM",
}
ASSET_IDS = tuple(ASSETS.values())
HORIZONS = (5, 20)
NUMERIC_FEATURES = (
    "abs_return_1",
    "squared_return_1",
    "log_rv_5",
    "log_rv_20",
    "log_rv_63",
    "rv_ratio_5_20",
    "rv_ratio_20_63",
)
EPSILON = 1e-12
PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"
VENDOR_STATUS = {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}


@dataclass
class InstrumentSeries:
    instrument_id: str
    dates: np.ndarray
    closes: np.ndarray
    segments: np.ndarray
    returns: np.ndarray
    statuses: np.ndarray


def load_processed(path: Path) -> tuple[dict, dict[str, InstrumentSeries], np.ndarray]:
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
        placeholders = ",".join("?" for _ in ASSET_IDS)
        available = {
            row[0] for row in conn.execute(
                f"SELECT DISTINCT instrument_id FROM observations WHERE instrument_id IN ({placeholders})",
                ASSET_IDS,
            )
        }
        missing = sorted(set(ASSET_IDS) - available)
        if missing:
            raise RuntimeError(f"Tradable instruments missing from processed DB: {missing}")
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, close, status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            ASSET_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[str, list] = {iid: [] for iid in ASSET_IDS}
    for row in rows:
        grouped[row["instrument_id"]].append(dict(row))

    series: dict[str, InstrumentSeries] = {}
    all_dates = []
    for iid in ASSET_IDS:
        raw = grouped[iid]
        all_dates.extend(r["observation_date"] for r in raw)
        usable = [r for r in raw if r["status"] == "USABLE" and r["close"] is not None]
        dates = np.asarray([r["observation_date"] for r in usable], dtype="datetime64[D]")
        closes = np.asarray([r["close"] for r in usable], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
        returns = np.full(len(usable), np.nan, dtype=float)
        if len(usable) > 1:
            same_segment = segments[1:] == segments[:-1]
            positive = (closes[1:] > 0) & (closes[:-1] > 0)
            valid = same_segment & positive
            idx = np.flatnonzero(valid) + 1
            returns[idx] = np.log(closes[idx] / closes[idx - 1])
        series[iid] = InstrumentSeries(
            iid, dates, closes, segments, returns,
            np.asarray([r["status"] for r in usable], dtype=object),
        )
    decision_dates = np.unique(np.asarray(all_dates, dtype="datetime64[D]"))
    return metadata, series, decision_dates


def load_decision_dates(path: Path, processed_metadata: dict) -> np.ndarray:
    """Use the canonical PIT decision calendar and reject a stale/mismatched panel."""
    if not path.exists():
        raise FileNotFoundError(f"Decision panel SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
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
            raise RuntimeError(f"Decision panel does not match processed database: {mismatches}")
        rows = conn.execute("SELECT decision_date FROM decision_points ORDER BY decision_date").fetchall()
    finally:
        conn.close()
    if not rows:
        raise RuntimeError("Decision panel contains no decision_points")
    return np.asarray([row["decision_date"] for row in rows], dtype="datetime64[D]")


def _window_rv(returns: np.ndarray, end_index: int, window: int) -> float | None:
    start = end_index - window + 1
    if start < 1:
        return None
    values = returns[start : end_index + 1]
    if len(values) != window or not np.isfinite(values).all():
        return None
    return float(np.dot(values, values))


def build_feature_target_panel(
    series: dict[str, InstrumentSeries], decision_dates: np.ndarray
) -> pd.DataFrame:
    """Build PIT features and forward labels from close paths, never cumulative returns."""
    records = []
    for iid in ASSET_IDS:
        s = series[iid]
        for decision_date in decision_dates:
            prior = int(np.searchsorted(s.dates, decision_date, side="left") - 1)
            future = int(np.searchsorted(s.dates, decision_date, side="left"))
            base = {
                "decision_date": pd.Timestamp(decision_date),
                "instrument_id": iid,
                "feature_status": "OK",
                "target_status_h5": "OK",
                "target_status_h20": "OK",
                "source_close_date": None,
                "target_start_close_date_h5": None,
                "target_end_close_date_h5": None,
                "target_start_close_date_h20": None,
                "target_end_close_date_h20": None,
            }
            for h in HORIZONS:
                base[f"rv_past_{h}"] = np.nan
                base[f"rv_future_{h}"] = np.nan
                base[f"target_{h}"] = np.nan
            for name in NUMERIC_FEATURES:
                base[name] = np.nan

            if prior < 0:
                base["feature_status"] = "NO_PRIOR_CLOSE"
                for h in HORIZONS:
                    base[f"target_status_h{h}"] = "NO_PRIOR_ANCHOR"
                records.append(base)
                continue

            base["source_close_date"] = pd.Timestamp(s.dates[prior])
            for h in HORIZONS:
                base[f"rv_past_{h}"] = _window_rv(s.returns, prior, h)
            rv5 = _window_rv(s.returns, prior, 5)
            rv20 = _window_rv(s.returns, prior, 20)
            rv63 = _window_rv(s.returns, prior, 63)
            if rv5 is None or rv20 is None or rv63 is None:
                base["feature_status"] = "INSUFFICIENT_OR_BROKEN_63_RETURN_HISTORY"
            else:
                last_return = float(s.returns[prior])
                base.update({
                    "abs_return_1": abs(last_return),
                    "squared_return_1": last_return * last_return,
                    "log_rv_5": float(np.log(rv5 + EPSILON)),
                    "log_rv_20": float(np.log(rv20 + EPSILON)),
                    "log_rv_63": float(np.log(rv63 + EPSILON)),
                    "rv_ratio_5_20": float(np.log((rv5 + EPSILON) / (rv20 + EPSILON))),
                    "rv_ratio_20_63": float(np.log((rv20 + EPSILON) / (rv63 + EPSILON))),
                })

            for h in HORIZONS:
                end = future + h - 1
                if future >= len(s.dates) or end >= len(s.dates):
                    base[f"target_status_h{h}"] = "NO_FUTURE_HORIZON"
                    continue
                future_returns = s.returns[future : future + h]
                if len(future_returns) != h or not np.isfinite(future_returns).all():
                    base[f"target_status_h{h}"] = "CONTINUITY_BREAK_OR_INVALID_RETURN"
                    continue
                if s.segments[prior] != s.segments[end]:
                    base[f"target_status_h{h}"] = "CONTINUITY_BREAK"
                    continue
                rv_future = float(np.dot(future_returns, future_returns))
                rv_past = base[f"rv_past_{h}"]
                if rv_past is None or not np.isfinite(rv_past):
                    base[f"target_status_h{h}"] = "INSUFFICIENT_PAST_TARGET_WINDOW"
                    continue
                base[f"rv_future_{h}"] = rv_future
                base[f"target_{h}"] = int(rv_future > rv_past)
                base[f"target_start_close_date_h{h}"] = pd.Timestamp(s.dates[prior])
                base[f"target_end_close_date_h{h}"] = pd.Timestamp(s.dates[end])
                if iid in VENDOR_STATUS:
                    base[f"target_status_h{h}"] = "VENDOR_CONTINUOUS_ASSUMPTION"
            records.append(base)

    panel = pd.DataFrame.from_records(records)
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    # A market may be closed for several calendar decision dates. The same last-known
    # close then produces an identical feature/target interval. Keep only the first
    # decision state after each new close so stale repeats do not overweight that asset.
    panel = panel.sort_values(["instrument_id", "decision_date"])
    panel = panel.drop_duplicates(subset=["instrument_id", "source_close_date"], keep="first")
    panel = panel.reset_index(drop=True)
    for h in HORIZONS:
        for col in (f"target_start_close_date_h{h}", f"target_end_close_date_h{h}"):
            panel[col] = pd.to_datetime(panel[col])
    return panel
