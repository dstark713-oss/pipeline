from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"

# Canonical IDs from the Stage 0 downloader/processor. Do not substitute proxies.
PAIRS = {
    "NASDAQ100_SP500": ("NASDAQ100_INDEX", "SP500_INDEX"),
    "BTC_ETH": ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
    "BRENT_COPPER": ("BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO"),
    "IMOEX_BRENT": ("IMOEX", "BRENT_FUT_YAHOO"),
    "IMOEX_CNYRUB": ("IMOEX", "CNYRUB_TOM"),
    "IMOEX_RGBI": ("IMOEX", "RGBI"),
    "CNYRUB_RGBI": ("CNYRUB_TOM", "RGBI"),
}
REQUIRED = tuple(dict.fromkeys(i for pair in PAIRS.values() for i in pair))
BLOCK_SIZE = 80
FEATURE_SIZE = 60
TARGET_SIZE = 20
MIN_BLOCKS = 30
MAX_FEATURE_AGE_DAYS = 3
DECISION_TIME_UTC = "00:05:00Z"
FISHER_EPS = 1e-12


def readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def metadata(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM metadata")}


def load_series(conn: sqlite3.Connection, instrument_id: str) -> dict[str, Any]:
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment, source_candle_time
           FROM observations WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""",
        (instrument_id,),
    ).fetchall()
    # Canonical Stage 2 daily-series convention: final row per observation date.
    by_day = {str(r["observation_date"])[:10]: dict(r) for r in rows}
    usable = [
        by_day[d] for d in sorted(by_day)
        if by_day[d]["status"] == "USABLE"
        and by_day[d]["close"] is not None
        and np.isfinite(float(by_day[d]["close"]))
        and float(by_day[d]["close"]) > 0
    ]
    dates = pd.to_datetime([r["observation_date"] for r in usable])
    closes = np.asarray([float(r["close"]) for r in usable], dtype=float)
    segments = np.asarray([int(r["continuity_segment"]) for r in usable], dtype=int)
    intervals = []
    for i in range(1, len(usable)):
        if segments[i] != segments[i - 1]:
            continue
        if not np.isfinite(closes[i - 1:i + 1]).all() or min(closes[i - 1:i + 1]) <= 0:
            continue
        intervals.append({
            "start": dates[i - 1], "end": dates[i],
            "return": float(np.log(closes[i] / closes[i - 1])),
            "segment": int(segments[i]),
        })
    return {
        "dates": dates, "close": closes, "segments": segments,
        "intervals": intervals, "usable_n": len(usable),
        "first": dates[0].strftime("%Y-%m-%d") if len(dates) else None,
        "last": dates[-1].strftime("%Y-%m-%d") if len(dates) else None,
    }


def _interval_map(series: dict[str, Any]) -> dict[tuple[pd.Timestamp, pd.Timestamp], dict]:
    return {(r["start"], r["end"]): r for r in series["intervals"]}


def build_pair_intervals(
    left: dict[str, Any],
    right: dict[str, Any],
    decision_dates: list[str] | list[pd.Timestamp],
    max_age_days: int = MAX_FEATURE_AGE_DAYS,
) -> tuple[list[dict], dict]:
    """Exact common intervals, freshness-screened and split at every continuity/gap."""
    lm, rm = _interval_map(left), _interval_map(right)
    shared = sorted(set(lm).intersection(rm))
    decisions = pd.DatetimeIndex(pd.to_datetime(decision_dates)).sort_values().unique()
    rows = []
    exclusions = {"no_later_decision": 0, "stale_at_decision": 0}
    for start, end in shared:
        next_pos = int(decisions.searchsorted(end, side="right"))
        if next_pos >= len(decisions):
            exclusions["no_later_decision"] += 1
            continue
        decision = pd.Timestamp(decisions[next_pos])
        age = int((decision - end).days)
        if age < 0 or age > max_age_days:
            exclusions["stale_at_decision"] += 1
            continue
        a, b = lm[(start, end)], rm[(start, end)]
        rows.append({
            "start": pd.Timestamp(start), "end": pd.Timestamp(end),
            "left_return": float(a["return"]), "right_return": float(b["return"]),
            "left_segment": int(a["segment"]), "right_segment": int(b["segment"]),
            "availability_decision": decision,
            "availability_timestamp_utc": f"{decision.strftime('%Y-%m-%d')}T{DECISION_TIME_UTC}",
            "source_age_days": age,
        })

    # Rebuild segments after freshness filtering. Missing intervals never become adjacent.
    segment_id = -1
    previous = None
    for row in rows:
        contiguous = (
            previous is not None
            and row["start"] == previous["end"]
            and row["left_segment"] == previous["left_segment"]
            and row["right_segment"] == previous["right_segment"]
        )
        if not contiguous:
            segment_id += 1
        row["segment_id"] = segment_id
        previous = row
    summary = {
        "exact_common_intervals_before_freshness": len(shared),
        "fresh_exact_common_intervals": len(rows),
        "freshness_exclusions": exclusions,
        "continuous_segments": segment_id + 1 if rows else 0,
    }
    return rows, summary


def corr(values_x: np.ndarray, values_y: np.ndarray) -> float:
    x = np.asarray(values_x, dtype=float)
    y = np.asarray(values_y, dtype=float)
    if len(x) < 2 or len(x) != len(y):
        return np.nan
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        return np.nan
    sx, sy = float(np.std(x)), float(np.std(y))
    if sx <= 1e-15 or sy <= 1e-15:
        return np.nan
    value = float(np.corrcoef(x, y)[0, 1])
    return float(np.clip(value, -1.0, 1.0))


def fisher_z(value: float) -> float:
    if not np.isfinite(value):
        return np.nan
    bounded = float(np.clip(value, -(1.0 - FISHER_EPS), 1.0 - FISHER_EPS))
    return float(np.arctanh(bounded))


def build_blocks(pair_rows: list[dict], pair_id: str) -> tuple[list[dict], dict]:
    """Partition each eligible segment from its own beginning into 80-return blocks."""
    by_segment: dict[int, list[dict]] = {}
    for row in pair_rows:
        by_segment.setdefault(int(row["segment_id"]), []).append(row)
    blocks, segment_summary = [], []
    excluded_short_segments = 0
    rejected_nonfuture_blocks = 0
    for segment_id, rows in sorted(by_segment.items()):
        rows = sorted(rows, key=lambda x: (x["start"], x["end"]))
        n = len(rows)
        if n < 2 * BLOCK_SIZE:
            excluded_short_segments += 1
            segment_summary.append({
                "segment_id": segment_id, "n_intervals": n,
                "status": "EXCLUDED_SHIFT_TOO_SHORT", "complete_blocks": 0,
            })
            continue
        count = n // BLOCK_SIZE
        segment_summary.append({
            "segment_id": segment_id, "n_intervals": n,
            "status": "ELIGIBLE", "complete_blocks": count,
        })
        x = np.asarray([r["left_return"] for r in rows], dtype=float)
        y = np.asarray([r["right_return"] for r in rows], dtype=float)
        for block_no in range(count):
            start = block_no * BLOCK_SIZE
            stop = start + BLOCK_SIZE
            feature_available = rows[start + FEATURE_SIZE - 1]["availability_decision"]
            target_available = rows[stop - 1]["availability_decision"]
            if target_available <= feature_available:
                rejected_nonfuture_blocks += 1
                continue
            feature_corr = corr(x[start:start + FEATURE_SIZE], y[start:start + FEATURE_SIZE])
            target_corr = corr(x[start + FEATURE_SIZE:stop], y[start + FEATURE_SIZE:stop])
            if not np.isfinite(feature_corr) or not np.isfinite(target_corr):
                continue
            blocks.append({
                "pair_id": pair_id, "segment_id": segment_id, "block_no": block_no,
                "interval_start": rows[start]["start"].strftime("%Y-%m-%d"),
                "feature_end": rows[start + FEATURE_SIZE - 1]["end"].strftime("%Y-%m-%d"),
                "target_start": rows[start + FEATURE_SIZE]["start"].strftime("%Y-%m-%d"),
                "target_end": rows[stop - 1]["end"].strftime("%Y-%m-%d"),
                "feature_available_timestamp_utc": rows[start + FEATURE_SIZE - 1]["availability_timestamp_utc"],
                "target_available_timestamp_utc": rows[stop - 1]["availability_timestamp_utc"],
                "max_source_age_days": max(r["source_age_days"] for r in rows[start:stop]),
                "feature_corr_60": feature_corr,
                "feature_fisher_z": fisher_z(feature_corr),
                "target_corr_h20": target_corr,
                "target_fisher_z": fisher_z(target_corr),
                "block_observation_n": BLOCK_SIZE,
            })
    return blocks, {
        "segments": segment_summary,
        "segments_excluded_shift_too_short": excluded_short_segments,
        "blocks_rejected_target_not_future_at_feature_availability": rejected_nonfuture_blocks,
        "complete_blocks_before_valid_corr_filter": sum(
            x["complete_blocks"] for x in segment_summary if x["status"] == "ELIGIBLE"
        ),
        "valid_blocks": len(blocks),
    }


def rowwise_corr(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Vectorized row-wise Pearson correlation for matrices with equal shapes."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    ac = a - a.mean(axis=1, keepdims=True)
    bc = b - b.mean(axis=1, keepdims=True)
    denom = np.sqrt(np.sum(ac * ac, axis=1) * np.sum(bc * bc, axis=1))
    numer = np.sum(ac * bc, axis=1)
    out = np.divide(numer, denom, out=np.full(len(a), np.nan), where=denom > 1e-15)
    return np.clip(out, -1.0, 1.0)


def slope_with_intercept(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 3:
        return np.nan
    xc = x - x.mean()
    denom = float(np.dot(xc, xc))
    if denom <= 1e-15:
        return np.nan
    return float(np.dot(xc, y - y.mean()) / denom)


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    finite = [(k, float(v)) for k, v in p_values.items() if np.isfinite(v)]
    ordered = sorted(finite, key=lambda item: item[1])
    m = len(ordered)
    adjusted, running = {}, 0.0
    for rank, (key, p) in enumerate(ordered):
        running = max(running, (m - rank) * p)
        adjusted[key] = min(1.0, running)
    for key in p_values:
        adjusted.setdefault(key, np.nan)
    return adjusted
