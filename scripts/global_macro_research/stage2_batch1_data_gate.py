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
TARGET_IDS = ("NASDAQ100_INDEX", "SP500_INDEX", "BTCUSDT_SPOT")
HORIZONS = (5, 20)
AGE_CAPS = (1, 3, 7, 14)


def connect_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


def _metadata(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM metadata")}


def _date_set(conn: sqlite3.Connection, sql: str, params: tuple) -> set[str]:
    return {r["decision_date"] for r in conn.execute(sql, params)}


def build_report(processed_path: Path, panel_path: Path) -> str:
    """Run only Batch 1-specific availability checks; Stage 0 owns the broad data audit."""
    lines = [
        "# Stage 2 / Batch 1 — focused availability gate",
        "",
        "Read-only, hypothesis-specific checks. Broad source-data quality and coverage are inherited from the closed Stage 0 audit and are not repeated here.",
        "",
        "## Processing lineage",
        "",
    ]

    with closing(connect_readonly(processed_path)) as conn:
        processed_meta = _metadata(conn)
    with closing(connect_readonly(panel_path)) as conn:
        panel_meta = _metadata(conn)
        feature_cols = table_columns(conn, "features")
        target_cols = table_columns(conn, "forward_targets")
        decision = conn.execute(
            "SELECT COUNT(*) AS n, MIN(decision_date) AS first_date, MAX(decision_date) AS last_date FROM decision_points"
        ).fetchone()

        lines += [
            f"- processing_version: {processed_meta.get('processing_version', 'MISSING')}",
            f"- panel source_processing_version: {panel_meta.get('source_processing_version', 'MISSING')}",
            f"- sample_upper_bound_inclusive: processed={processed_meta.get('sample_upper_bound_inclusive', 'MISSING')}; panel={panel_meta.get('sample_upper_bound_inclusive', 'MISSING')}",
            f"- source_inventory_fingerprint: processed={processed_meta.get('source_inventory_fingerprint', 'MISSING')}; panel={panel_meta.get('source_inventory_fingerprint', 'MISSING')}",
            f"- decision_timestamp_rule: {panel_meta.get('decision_timestamp_rule', 'MISSING')}",
            f"- decision_points: n={decision['n']}; dates={decision['first_date']}..{decision['last_date']}",
        ]
        metadata_match = (
            processed_meta.get("processing_version") == panel_meta.get("source_processing_version")
            and processed_meta.get("sample_upper_bound_inclusive") == panel_meta.get("sample_upper_bound_inclusive")
            and processed_meta.get("source_inventory_fingerprint") == panel_meta.get("source_inventory_fingerprint")
        )
        lines.append(f"- processed/panel lineage match: {'OK' if metadata_match else 'MISMATCH — BLOCK BATCH 1'}")
        lines += ["", "## B1-A — rate-feature and matched-target availability", ""]
        required_features = {"instrument_id", "decision_date", "feature_status", "pit_eligibility",
                             "source_observation_date", "feature_age_days", "feature_yield_change_bps"}
        required_targets = {"instrument_id", "decision_date", "horizon_observations", "target_status", "target_return"}
        lines.append(f"- features required schema: {'OK' if required_features <= feature_cols else 'MISSING ' + ', '.join(sorted(required_features-feature_cols))}")
        lines.append(f"- forward_targets required schema: {'OK' if required_targets <= target_cols else 'MISSING ' + ', '.join(sorted(required_targets-target_cols))}")
        lines.append(f"- feature freshness convention: {panel_meta.get('decision_timestamp_rule', 'not recorded')}")
        lines.append("- PIT limitation: DATE_BASED_APPROXIMATION is the approved first-cycle convention, not certified publication-time PIT.")

        if required_features <= feature_cols and required_targets <= target_cols:
            # Show matched availability under several descriptive age caps. These are
            # diagnostics only; no stale-age threshold is selected by this script.
            rate_dates: dict[tuple[str, int], set[str]] = {}
            for iid in RATE_IDS:
                for age_cap in AGE_CAPS:
                    rate_dates[(iid, age_cap)] = _date_set(
                        conn,
                        """SELECT decision_date FROM features
                           WHERE instrument_id = ?
                             AND feature_yield_change_bps IS NOT NULL
                             AND pit_eligibility = 'DATE_BASED_APPROXIMATION'
                             AND feature_age_days BETWEEN 1 AND ?
                           GROUP BY decision_date""",
                        (iid, age_cap),
                    )
            lines += [
                "",
                "### Matched eligible decision dates",
                "",
                "Counts below intersect each rate-feature availability cohort with a valid target row on the same decision date. Age caps are descriptive sensitivity cohorts (1/3/7/14 calendar days), not approved freshness rules.",
                "",
                "| Rate feature cohort | Target | Horizon | Rate dates | Target dates | Matched dates |",
                "|---|---|---:|---:|---:|---:|",
            ]
            for cohort in (f"{iid} age≤{cap}d" for iid in RATE_IDS for cap in AGE_CAPS):
                iid, cap_text = cohort.split(" age≤")
                age_cap = int(cap_text[:-1])
                eligible = rate_dates[(iid, age_cap)]
                for target in TARGET_IDS:
                    for horizon in HORIZONS:
                        targets = _date_set(
                            conn,
                            """SELECT decision_date FROM forward_targets
                               WHERE instrument_id = ? AND horizon_observations = ?
                                 AND target_status = 'OK' AND target_return IS NOT NULL""",
                            (target, horizon),
                        )
                        lines.append(f"| {cohort} | {target} | H{horizon} | {len(eligible)} | {len(targets)} | {len(eligible & targets)} |")

            for age_cap in AGE_CAPS:
                joint = set.intersection(*(rate_dates[(iid, age_cap)] for iid in RATE_IDS))
                lines += ["", f"**All-three-rate joint cohort, age≤{age_cap}d:** {len(joint)} decision dates."]
                for target in TARGET_IDS:
                    for horizon in HORIZONS:
                        targets = _date_set(
                            conn,
                            """SELECT decision_date FROM forward_targets
                               WHERE instrument_id = ? AND horizon_observations = ?
                                 AND target_status = 'OK' AND target_return IS NOT NULL""",
                            (target, horizon),
                        )
                        lines.append(f"- {target} H{horizon}: matched={len(joint & targets)}")
        else:
            lines += ["", "Matched-date calculation skipped because required decision-panel columns are missing."]

        lines += [
            "",
            "## B1-B — volatility-state data availability",
            "",
            f"- features columns: {', '.join(sorted(feature_cols)) or 'NONE'}",
            f"- forward_targets columns: {', '.join(sorted(target_cols)) or 'NONE'}",
        ]
        volatility_tokens = ("volatility", "variance", "realized_var", "rv_")
        source_vol_cols = sorted(c for c in feature_cols if any(t in c.lower() for t in volatility_tokens))
        target_var_cols = sorted(c for c in target_cols if any(t in c.lower() for t in volatility_tokens))
        lines.append(f"- explicit source-volatility feature columns: {', '.join(source_vol_cols) if source_vol_cols else 'NONE'}")
        lines.append(f"- explicit future-variance target columns: {', '.join(target_var_cols) if target_var_cols else 'NONE'}")
        lines.append("- B1-B status: BLOCKED at panel-schema availability. The current canonical decision panel does not expose explicit source-volatility features or future-variance targets; do not infer their availability from price/return columns.")
        lines.append("- Next B1-B task: define and build a narrow, separately tested panel extension from prior close-to-close returns, plus H5/H20 future variance targets, preserving the existing date-based convention and strict-prior feature rule.")

    lines += [
        "",
        "## Gate interpretation",
        "",
        "- Stage 0 already owns broad source-data quality, coverage, timestamp and continuity audit. This script deliberately does not repeat those row-level inventories.",
        "- A lineage mismatch blocks both B1-A and B1-B.",
        "- Matched-date counts are descriptive availability diagnostics, not OOS sample sizes; walk-forward train minimums, purge/embargo and matched OOS dates must still be applied in the frozen experiment design.",
        "- The age-cap cohorts do not select a stale-feature policy. Approve one explicit rule before freezing B1-A.",
        "- DATE_BASED_APPROXIMATION remains the accepted first-cycle timing convention; it must not be described as certified publication-time PIT.",
        "- No model fitting, hypothesis testing, tuning, verdict or portfolio metric is produced.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run focused Stage 2 Batch 1 availability checks without repeating Stage 0 audit.")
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
