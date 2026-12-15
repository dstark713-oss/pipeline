from __future__ import annotations

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUTPUT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage2_batch1_data_gate.md"

RATE_IDS = ("US13W", "US5Y", "US10Y")
TARGET_IDS = ("NASDAQ100_INDEX", "SP500_INDEX", "BTCUSDT_SPOT", "ETHUSDT_SPOT")
HORIZONS = (5, 20)


def connect_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


def build_report(processed_path: Path, panel_path: Path) -> str:
    lines = [
        "# Stage 2 / Batch 1 — narrow data availability gate",
        "",
        "Read-only inventory. This report does not train models or assign a hypothesis verdict.",
        "",
    ]
    with closing(connect_readonly(processed_path)) as conn:
        meta = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM metadata")}
        lines += ["## Processed database", "", f"- Path: `{processed_path}`"]
        for key in ("processing_version", "sample_upper_bound_inclusive", "source_inventory_fingerprint"):
            lines.append(f"- {key}: {meta.get(key, 'MISSING')}")
        columns = table_columns(conn, "observations")
        required = {"instrument_id", "observation_date", "status", "close"}
        lines.append(f"- observations schema required fields: {'OK' if required <= columns else 'MISSING ' + ', '.join(sorted(required-columns))}")
        if "yield_change_bps_from_prev_observation" in columns:
            lines.append("- yield_change_bps_from_prev_observation: present")
        else:
            lines.append("- yield_change_bps_from_prev_observation: MISSING")
        for iid in RATE_IDS + TARGET_IDS:
            rows = conn.execute(
                """SELECT status, COUNT(*) AS n, MIN(observation_date) AS first_date,
                          MAX(observation_date) AS last_date
                   FROM observations WHERE instrument_id = ? GROUP BY status ORDER BY status""",
                (iid,),
            ).fetchall()
            if not rows:
                lines.append(f"- {iid}: NO ROWS")
                continue
            total = sum(row["n"] for row in rows)
            usable = sum(row["n"] for row in rows if row["status"] == "USABLE")
            first_date = min(row["first_date"] for row in rows if row["first_date"] is not None)
            last_date = max(row["last_date"] for row in rows if row["last_date"] is not None)
            status_counts = ", ".join(f"{row['status']}={row['n']}" for row in rows)
            lines.append(f"- {iid}: total={total}; usable={usable}; dates={first_date}..{last_date}; {status_counts}")

    with closing(connect_readonly(panel_path)) as conn:
        meta = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM metadata")}
        lines += ["", "## Decision panel", "", f"- Path: `{panel_path}`"]
        for key in ("source_processing_version", "source_inventory_fingerprint", "sample_upper_bound_inclusive", "decision_timestamp_rule"):
            lines.append(f"- {key}: {meta.get(key, 'MISSING')}")
        decision = conn.execute(
            "SELECT COUNT(*) AS n, MIN(decision_date) AS first_date, MAX(decision_date) AS last_date FROM decision_points"
        ).fetchone()
        lines.append(f"- decision_points: n={decision['n']}; dates={decision['first_date']}..{decision['last_date']}")
        feature_cols = table_columns(conn, "features")
        needed = {"instrument_id", "decision_date", "feature_status", "pit_eligibility",
                  "source_observation_date", "feature_age_days", "feature_yield_change_bps",
                  "feature_change_interval_days"}
        lines.append(f"- features schema: {'OK' if needed <= feature_cols else 'MISSING ' + ', '.join(sorted(needed-feature_cols))}")
        lines.append(f"- feature_yield_change_bps: {'present' if 'feature_yield_change_bps' in feature_cols else 'MISSING'}")
        if needed <= feature_cols:
            for iid in RATE_IDS:
                rows = conn.execute(
                    """SELECT feature_status, pit_eligibility, COUNT(*) AS n,
                              SUM(CASE WHEN feature_yield_change_bps IS NOT NULL THEN 1 ELSE 0 END) AS with_change,
                              AVG(feature_age_days) AS mean_age,
                              MAX(feature_age_days) AS max_age,
                              MIN(source_observation_date) AS first_source,
                              MAX(source_observation_date) AS last_source,
                              AVG(feature_change_interval_days) AS mean_change_interval
                       FROM features WHERE instrument_id = ?
                       GROUP BY feature_status, pit_eligibility ORDER BY feature_status, pit_eligibility""",
                    (iid,),
                ).fetchall()
                if not rows:
                    lines.append(f"- {iid} features: NO ROWS")
                for row in rows:
                    lines.append(
                        f"- {iid} features [{row['feature_status']} / {row['pit_eligibility']}]: "
                        f"n={row['n']}; with_yield_change={row['with_change']}; "
                        f"mean_age_days={row['mean_age']}; max_age_days={row['max_age']}; "
                        f"source_dates={row['first_source']}..{row['last_source']}; "
                        f"mean_change_interval_days={row['mean_change_interval']}"
                    )
        target_cols = table_columns(conn, "forward_targets")
        target_needed = {"instrument_id", "decision_date", "horizon_observations", "target_status", "target_return"}
        lines.append(f"- forward_targets schema: {'OK' if target_needed <= target_cols else 'MISSING ' + ', '.join(sorted(target_needed-target_cols))}")
        if target_needed <= target_cols:
            for iid in TARGET_IDS:
                for horizon in HORIZONS:
                    rows = conn.execute(
                        """SELECT target_status, COUNT(*) AS n,
                                  SUM(CASE WHEN target_return IS NOT NULL THEN 1 ELSE 0 END) AS with_target,
                                  MIN(target_start_close_date) AS first_start,
                                  MAX(target_end_close_date) AS last_end
                           FROM forward_targets
                           WHERE instrument_id = ? AND horizon_observations = ?
                           GROUP BY target_status ORDER BY target_status""",
                        (iid, horizon),
                    ).fetchall()
                    if not rows:
                        lines.append(f"- {iid} H{horizon}: NO ROWS")
                    for row in rows:
                        lines.append(
                            f"- {iid} H{horizon} [{row['target_status']}]: "
                            f"n={row['n']}; with_return={row['with_target']}; "
                            f"target_dates={row['first_start']}..{row['last_end']}"
                        )

    lines += [
        "",
        "## Gate interpretation",
        "",
        "- This inventory is descriptive only. It does not certify publication-time availability beyond the repository's date-based decision convention.",
        "- Compare processed and decision-panel source metadata; any mismatch blocks the experiment.",
        "- Rate markers with insufficient PIT coverage or stale observations must be excluded before the frozen feature subset is approved; do not silently substitute another rate series.",
        "- A missing rate-change feature is not imputed. The exact eligible marker subset and common OOS dates must be fixed before model design is frozen.",
        "- H5/H20 target coverage must be checked on matched dates for all target assets.",
        "- No model fitting, hypothesis testing, tuning or portfolio metrics are performed by this script.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the narrow Stage 2 Batch 1 data/PIT availability gate.")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    report = build_report(args.processed_db, args.decision_panel_db)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nSaved: {args.output}")


if __name__ == "__main__":
    main()
