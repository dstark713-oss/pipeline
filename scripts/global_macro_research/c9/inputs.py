from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

import pandas as pd

from ..volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, PROCESSING_VERSION
from .config import REQUIRED_IDS

FEATURE_COLUMNS = (
    "decision_date", "instrument_id", "feature_status", "pit_eligibility",
    "source_observation_date", "feature_age_days", "feature_return",
    "feature_yield_change_bps", "feature_change_start_date",
    "feature_change_end_date", "feature_change_interval_days",
)


def _read_metadata(conn: sqlite3.Connection) -> dict[str, str]:
    return {str(row[0]): str(row[1]) for row in conn.execute(
        "SELECT key, value FROM metadata"
    )}


def _connect_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def load_inputs(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
) -> tuple[dict, dict, pd.DataFrame, str]:
    """Load the canonical panel once and validate its processed-source lineage."""
    processed_conn = _connect_readonly(processed_path)
    try:
        processed_metadata = _read_metadata(processed_conn)
    finally:
        processed_conn.close()

    if processed_metadata.get("processing_version") != PROCESSING_VERSION:
        raise RuntimeError(
            "Processed database version mismatch: "
            f"expected {PROCESSING_VERSION}, got "
            f"{processed_metadata.get('processing_version')}"
        )

    decision_conn = _connect_readonly(decision_path)
    try:
        decision_metadata = _read_metadata(decision_conn)
        placeholders = ",".join("?" for _ in REQUIRED_IDS)
        query = f"""
            SELECT {", ".join(FEATURE_COLUMNS)}
            FROM features
            WHERE instrument_id IN ({placeholders})
            ORDER BY decision_date, instrument_id
        """
        rows = decision_conn.execute(query, REQUIRED_IDS).fetchall()
    finally:
        decision_conn.close()

    expected = {
        "source_processing_version": processed_metadata.get("processing_version"),
        "source_inventory_fingerprint": processed_metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": processed_metadata.get("sample_upper_bound_inclusive"),
    }
    mismatches = {
        key: (decision_metadata.get(key), value)
        for key, value in expected.items()
        if value is not None and decision_metadata.get(key) != value
    }
    if mismatches:
        raise RuntimeError(
            "Decision panel does not match the processed database: "
            f"{mismatches}"
        )
    if not rows:
        raise RuntimeError("Canonical decision panel contains no C9 feature rows.")

    frame = pd.DataFrame([dict(row) for row in rows], columns=FEATURE_COLUMNS)
    present = set(frame["instrument_id"].unique())
    missing = sorted(set(REQUIRED_IDS) - present)
    if missing:
        raise RuntimeError(f"Required C9 instruments absent from decision panel: {missing}")

    # Fingerprint actual selected panel rows, not only upstream inventory metadata.
    payload = frame.to_json(orient="records", date_format="iso", double_precision=15)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return processed_metadata, decision_metadata, frame, digest
