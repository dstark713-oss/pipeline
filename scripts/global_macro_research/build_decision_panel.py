from __future__ import annotations

import argparse
import json
from bisect import bisect_left
import sqlite3
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUT_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
OUTPUT_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
REPORT_DEFAULT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "decision_panel_report.md"
CUTOFF = date(2026, 12, 1)
HORIZONS = (1, 5, 20, 60)  # additional usable observations, not certified exchange sessions
CRYPTO = {"BTCUSDT_SPOT", "ETHUSDT_SPOT"}
YIELDS = {"US10Y", "US5Y", "US13W"}
VOLUME_PROXY_IDS = {"CNYRUBF", "IMOEXF"}
YAHOO_CONTINUOUS_FUTURES = {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}
EXPECTED_PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"


def connect_readonly(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def iso_day(value: str) -> date:
    return date.fromisoformat(str(value)[:10])


def calendar_state(instrument: str, day: date, observation):
    if observation is not None:
        status = observation["status"]
        reason = observation["reason_code"]
        if status == "USABLE":
            return "OBSERVED", reason
        if status == "MASKED":
            return "MASKED", reason
        if reason == "MOEX_WEEKEND_EVENT_NOT_DAILY_CLOSE":
            return "SPECIAL_SESSION_EXCLUDED", reason
        if day.weekday() >= 5 and instrument not in CRYPTO:
            return "CLOSED_WEEKEND", reason
        if reason in {"EMPTY_PLACEHOLDER", "PARTIAL_BAR"}:
            return "EXCLUDED_QUALITY", reason
        return "EXCLUDED_POLICY", reason

    if day.weekday() >= 5 and instrument not in CRYPTO:
        return "CLOSED_WEEKEND", "WEEKEND_NON_TRADING_APPROXIMATION"
    return "NO_OBSERVATION_UNRESOLVED", "NO_SOURCE_ROW_CALENDAR_NOT_CERTIFIED"


def build(input_path: Path, output_path: Path, report_path: Path) -> dict:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Decision panel must not overwrite the processed input database.")

    source = connect_readonly(input_path)
    try:
        metadata = {r["key"]: r["value"] for r in source.execute("SELECT key, value FROM metadata")}
        if metadata.get("processing_version") != EXPECTED_PROCESSING_VERSION:
            raise ValueError(
                f"Expected processed dataset {EXPECTED_PROCESSING_VERSION}; "
                "run process_dataset.py again before building the decision panel."
            )
        instruments = [dict(r) for r in source.execute(
            "SELECT * FROM instruments ORDER BY instrument_id"
        )]
        observations = [dict(r) for r in source.execute("""
            SELECT * FROM observations
            WHERE observation_date <= ?
            ORDER BY instrument_id, observation_date, source_candle_time
        """, (CUTOFF.isoformat(),))]
    finally:
        source.close()

    by_instrument = {}
    all_days = []
    for obs in observations:
        by_instrument.setdefault(obs["instrument_id"], []).append(obs)
        all_days.append(iso_day(obs["observation_date"]))
    if not all_days:
        raise ValueError("Processed input contains no observations.")
    first_day = min(all_days)
    last_decision_day = CUTOFF + timedelta(days=1)
    decision_days = []
    current = first_day + timedelta(days=1)
    while current <= last_decision_day:
        decision_days.append(current)
        current += timedelta(days=1)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()
    out = sqlite3.connect(output_path)
    out.executescript("""
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE calendar (
            instrument_id TEXT NOT NULL,
            calendar_date TEXT NOT NULL,
            state TEXT NOT NULL,
            reason_code TEXT NOT NULL,
            PRIMARY KEY (instrument_id, calendar_date)
        );
        CREATE TABLE decision_points (
            decision_date TEXT PRIMARY KEY,
            decision_timestamp_utc TEXT NOT NULL,
            convention TEXT NOT NULL
        );
        CREATE TABLE features (
            decision_date TEXT NOT NULL,
            instrument_id TEXT NOT NULL,
            feature_status TEXT NOT NULL,
            pit_eligibility TEXT NOT NULL,
            source_observation_date TEXT,
            feature_age_days INTEGER,
            feature_close REAL,
            feature_volume REAL,
            feature_turnover REAL,
            feature_return REAL,
            feature_yield_change_bps REAL,
            feature_change_start_date TEXT,
            feature_change_end_date TEXT,
            feature_change_interval_days INTEGER,
            crypto_weekend_return REAL,
            crypto_weekend_start_date TEXT,
            crypto_weekend_end_date TEXT,
            crypto_weekend_interval_days INTEGER,
            crypto_weekend_status TEXT NOT NULL,
            PRIMARY KEY (decision_date, instrument_id)
        );
        CREATE TABLE forward_targets (
            decision_date TEXT NOT NULL,
            instrument_id TEXT NOT NULL,
            horizon_observations INTEGER NOT NULL,
            target_status TEXT NOT NULL,
            target_start_close_date TEXT,
            target_end_close_date TEXT,
            target_anchor_age_days INTEGER,
            target_interval_calendar_days INTEGER,
            target_return REAL,
            target_yield_change_bps REAL,
            PRIMARY KEY (decision_date, instrument_id, horizon_observations)
        );
        CREATE INDEX idx_calendar_date ON calendar(calendar_date);
        CREATE INDEX idx_features_instrument_date ON features(instrument_id, decision_date);
        CREATE INDEX idx_targets_instrument_date ON forward_targets(instrument_id, decision_date);
    """)

    roles = {item["instrument_id"]: item["series_role"] for item in instruments}
    obs_by_day = {}
    usable_by_instrument = {}
    usable_dates_by_instrument = {}
    positions_by_instrument = {}
    for instrument, series in by_instrument.items():
        obs_by_day[instrument] = {iso_day(o["observation_date"]): o for o in series}
        usable = [o for o in series if o["status"] == "USABLE" and o["close"] is not None]
        usable_by_instrument[instrument] = usable
        usable_dates_by_instrument[instrument] = [iso_day(o["observation_date"]) for o in usable]
        positions_by_instrument[instrument] = {o["source_candle_time"]: i for i, o in enumerate(series)}

    calendar_counts = {}
    for instrument in instruments:
        iid = instrument["instrument_id"]
        series_map = obs_by_day.get(iid, {})
        start = min((iso_day(o["observation_date"]) for o in by_instrument.get(iid, [])), default=first_day)
        day = start
        while day <= CUTOFF:
            obs = series_map.get(day)
            state, reason = calendar_state(iid, day, obs)
            out.execute("INSERT INTO calendar VALUES (?, ?, ?, ?)",
                        (iid, day.isoformat(), state, reason))
            calendar_counts.setdefault(iid, {})
            calendar_counts[iid][state] = calendar_counts[iid].get(state, 0) + 1
            day += timedelta(days=1)

    convention = (
        "Decision at 00:05 UTC on date D, after daily bars labelled D-1 are presumed complete. "
        "Only observations with observation_date < D may enter features. This is the approved "
        "first-cycle date-based approximation, not proof of vendor/exchange publication timestamps."
    )
    for decision_day in decision_days:
        decision_date = decision_day.isoformat()
        timestamp = datetime.combine(decision_day, time(0, 5), tzinfo=timezone.utc).isoformat()
        out.execute("INSERT INTO decision_points VALUES (?, ?, ?)",
                    (decision_date, timestamp, convention))

        for instrument in instruments:
            iid = instrument["instrument_id"]
            series = by_instrument.get(iid, [])
            usable = usable_by_instrument.get(iid, [])
            usable_dates = usable_dates_by_instrument.get(iid, [])
            prior_index = bisect_left(usable_dates, decision_day) - 1
            is_volume_proxy = roles.get(iid) == "volume_proxy" or iid in VOLUME_PROXY_IDS
            # Monday-only Friday-to-Sunday return, kept separate from the
            # ordinary latest daily return. Require all three completed UTC
            # daily closes and one intact continuity segment.
            weekend_return = weekend_start = weekend_end = weekend_interval = None
            if iid not in CRYPTO:
                weekend_status = "NOT_CRYPTO"
            elif decision_day.weekday() != 0:
                weekend_status = "NOT_MONDAY"
            else:
                friday = decision_day - timedelta(days=3)
                saturday = decision_day - timedelta(days=2)
                sunday = decision_day - timedelta(days=1)
                weekend_rows = [obs_by_day.get(iid, {}).get(day)
                                for day in (friday, saturday, sunday)]
                if any(o is None or o["status"] != "USABLE" or o["close"] is None
                       for o in weekend_rows):
                    weekend_status = "WEEKEND_DATA_UNAVAILABLE"
                elif len({o["continuity_segment"] for o in weekend_rows}) != 1:
                    weekend_status = "CONTINUITY_BREAK"
                else:
                    weekend_return = weekend_rows[2]["close"] / weekend_rows[0]["close"] - 1.0
                    weekend_start = friday.isoformat()
                    weekend_end = sunday.isoformat()
                    weekend_interval = 3
                    weekend_status = "OK"

            if prior_index < 0:
                if is_volume_proxy:
                    pit_eligibility = "VOLUME_PROXY_ONLY"
                elif iid in YAHOO_CONTINUOUS_FUTURES:
                    pit_eligibility = "UNVALIDATED_VENDOR_ROLL"
                else:
                    pit_eligibility = "DATE_BASED_APPROXIMATION"
                out.execute("INSERT INTO features VALUES (?, ?, ?, ?, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, ?, ?, ?, ?, ?)",
                            (decision_date, iid, "NO_PRIOR_USABLE_OBSERVATION", pit_eligibility,
                             weekend_return, weekend_start, weekend_end, weekend_interval, weekend_status))
            else:
                feature = usable[prior_index]
                obs_day = iso_day(feature["observation_date"])
                age = (decision_day - obs_day).days
                feature_status = "FRESH_PREVIOUS_CALENDAR_DAY" if age == 1 else "STALE_ASOF"
                start_date = feature.get("close_return_start_date")
                # Processed schema v3 stores the exact interval start; v2 fallback is intentionally rejected.
                if "close_return_start_date" not in feature:
                    raise ValueError("Processed DB lacks close_return_start_date. Re-run process_dataset.py v4.")
                ret = feature["close_return_from_prev_observation"]
                yield_change = feature["yield_change_bps_from_prev_observation"]
                has_change = ret is not None or yield_change is not None
                interval_days = ((obs_day - iso_day(start_date)).days
                                 if start_date and has_change else None)
                if is_volume_proxy:
                    pit_eligibility = "VOLUME_PROXY_ONLY"
                elif iid in YAHOO_CONTINUOUS_FUTURES:
                    pit_eligibility = "UNVALIDATED_VENDOR_ROLL"
                else:
                    pit_eligibility = "DATE_BASED_APPROXIMATION"
                out.execute("INSERT INTO features VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    decision_date, iid, feature_status, pit_eligibility, feature["observation_date"], age,
                    None if is_volume_proxy else feature["close"],
                    feature["volume"], feature["turnover"],
                    None if is_volume_proxy else ret,
                    None if is_volume_proxy else yield_change,
                    None if is_volume_proxy else start_date,
                    None if is_volume_proxy or not has_change else feature["observation_date"],
                    None if is_volume_proxy else interval_days,
                    weekend_return, weekend_start, weekend_end, weekend_interval, weekend_status,
                ))

            # Targets are deliberately isolated from features. The first target anchor is
            # the first usable close on/after the decision date; horizon H ends H additional usable observations later.
            future_index = bisect_left(usable_dates, decision_day)
            future_count = len(usable) - future_index
            prior_index = future_index - 1
            for horizon in HORIZONS:
                if roles.get(iid) == "volume_proxy" or iid in VOLUME_PROXY_IDS:
                    out.execute("INSERT INTO forward_targets VALUES (?, ?, ?, ?, NULL, NULL, NULL, NULL, NULL, NULL)",
                                (decision_date, iid, horizon, "VOLUME_PROXY_NO_PRICE_TARGET"))
                    continue
                if prior_index < 0:
                    out.execute("INSERT INTO forward_targets VALUES (?, ?, ?, ?, NULL, NULL, NULL, NULL, NULL, NULL)",
                                (decision_date, iid, horizon, "NO_PRIOR_ANCHOR"))
                    continue
                if future_count < horizon:
                    out.execute("INSERT INTO forward_targets VALUES (?, ?, ?, ?, NULL, NULL, NULL, NULL, NULL, NULL)",
                                (decision_date, iid, horizon, "NO_FUTURE_HORIZON"))
                    continue
                # Anchor at the last close known before decision D. The H-th
                # usable close on/after D is the target endpoint. Thus H=1
                # captures the first complete post-decision close-to-close move.
                start_obs = usable[prior_index]
                end_obs = usable[future_index + horizon - 1]
                positions = positions_by_instrument[iid]
                start_idx = positions[start_obs["source_candle_time"]]
                end_idx = positions[end_obs["source_candle_time"]]
                between = series[start_idx:end_idx + 1]
                broken = (
                    start_obs["continuity_segment"] != end_obs["continuity_segment"]
                    or any(
                        o["status"] == "MASKED"
                        or o["reason_code"] in {"EMPTY_PLACEHOLDER", "PARTIAL_BAR"}
                        for o in between
                    )
                )
                if broken:
                    target_status = "CONTINUITY_BREAK"
                    target_return = target_yield = None
                else:
                    target_status = (
                        "VENDOR_CONTINUOUS_ASSUMPTION"
                        if iid in YAHOO_CONTINUOUS_FUTURES else "OK"
                    )
                    if iid in YIELDS:
                        target_return = None
                        target_yield = (end_obs["close"] - start_obs["close"]) * 10.0
                    else:
                        target_return = end_obs["close"] / start_obs["close"] - 1.0
                        target_yield = None
                out.execute("INSERT INTO forward_targets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    decision_date, iid, horizon, target_status,
                    start_obs["observation_date"], end_obs["observation_date"],
                    (decision_day - iso_day(start_obs["observation_date"])).days,
                    (iso_day(end_obs["observation_date"]) - iso_day(start_obs["observation_date"])).days,
                    target_return, target_yield,
                ))

    output_metadata = {
        "source_processing_version": metadata.get("processing_version", "UNKNOWN"),
        "sample_upper_bound_inclusive": CUTOFF.isoformat(),
        "decision_timestamp_rule": "00:05 UTC on D; features use only observations dated before D",
        "target_alignment_rule": "Target anchor is the last usable close strictly before D; horizon H ends at the H-th usable close on/after D; target tables are isolated from feature tables",
        "forward_horizons_observations": ",".join(map(str, HORIZONS)),
        "same_date_close_leakage": "PREVENTED_BY_STRICT_DATE_CUTOFF",
        "calendar_policy": "Observed/masked/excluded rows are explicit; non-crypto weekends are approximate closures; weekday absences and crypto absences remain unresolved, never silently called holidays",
        "volume_proxy_policy": "CNYRUBF and IMOEXF expose volume/turnover only; no close-price return features or forward price targets are generated",
        "crypto_weekend_feature_policy": "Monday-only Friday-to-Sunday close return; requires usable Friday/Saturday/Sunday observations in one continuity segment; exact endpoints stored separately from daily return",
        "correlation_policy": "Do not correlate feature changes unless their feature_change_start_date and feature_change_end_date match; otherwise intervals differ. Full-sample correlations are descriptive only, not predictive validation.",
        "target_timing_limitation": "Daily close timestamps differ across markets. All target anchors are strictly after the decision date, but same-date cross-market target closes are not claimed to be synchronized intraday.",
        "execution_policy": "No execution price, slippage, or fill model is implied. Targets are delayed close-to-close research labels, not executable PnL.",
        "commodity_target_policy": "BRENT_FUT_YAHOO, GOLD_FUT_YAHOO and COPPER_FUT_YAHOO forward targets are available under VENDOR_CONTINUOUS_ASSUMPTION; this is a vendor continuous-series proxy, not verified same-contract returns or validated executable futures PnL.",
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint", "UNKNOWN"),
        "calendar_counts": json.dumps(calendar_counts, sort_keys=True),
    }
    out.executemany("INSERT INTO metadata VALUES (?, ?)", output_metadata.items())
    out.commit()

    counts = {
        "instruments": len(instruments),
        "decision_dates": len(decision_days),
        "calendar_rows": sum(sum(v.values()) for v in calendar_counts.values()),
        "feature_rows": out.execute("SELECT COUNT(*) FROM features").fetchone()[0],
        "target_rows": out.execute("SELECT COUNT(*) FROM forward_targets").fetchone()[0],
        "target_ok": out.execute("SELECT COUNT(*) FROM forward_targets WHERE target_status='OK'").fetchone()[0],
        "target_vendor_assumption": out.execute("SELECT COUNT(*) FROM forward_targets WHERE target_status='VENDOR_CONTINUOUS_ASSUMPTION'").fetchone()[0],
        "unresolved_calendar_days": out.execute(
            "SELECT COUNT(*) FROM calendar WHERE state='NO_OBSERVATION_UNRESOLVED'"
        ).fetchone()[0],
        "calendar_state_counts": dict(out.execute(
            "SELECT state, COUNT(*) FROM calendar GROUP BY state ORDER BY state"
        ).fetchall()),
        "feature_eligibility_counts": dict(out.execute(
            "SELECT pit_eligibility, COUNT(*) FROM features GROUP BY pit_eligibility ORDER BY pit_eligibility"
        ).fetchall()),
        "crypto_weekend_status_counts": dict(out.execute(
            "SELECT crypto_weekend_status, COUNT(*) FROM features GROUP BY crypto_weekend_status ORDER BY crypto_weekend_status"
        ).fetchall()),
        "crypto_weekend_valid": out.execute(
            "SELECT COUNT(*) FROM features WHERE crypto_weekend_status='OK'"
        ).fetchone()[0],
        "target_status_counts": dict(out.execute(
            "SELECT target_status, COUNT(*) FROM forward_targets GROUP BY target_status ORDER BY target_status"
        ).fetchall()),
    }
    out.close()

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = [
        "# Point-in-Time Decision Panel",
        "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Input processing version: {metadata.get('processing_version', 'UNKNOWN')}",
        f"- Sample upper bound: {CUTOFF.isoformat()} inclusive",
        f"- Decision dates: {len(decision_days):,}",
        f"- Decision timestamp: 00:05 UTC on D",
        f"- Instruments: {len(instruments)}",
        f"- Calendar rows: {counts['calendar_rows']:,}",
        f"- Feature rows: {counts['feature_rows']:,}",
        f"- Forward target rows: {counts['target_rows']:,}",
        f"- Forward horizons (usable observations): {', '.join(map(str, HORIZONS))}",
        f"- Strictly OK target rows: {counts['target_ok']:,}",
        f"- Commodity target rows under VENDOR_CONTINUOUS_ASSUMPTION: {counts['target_vendor_assumption']:,}",
        f"- Unresolved calendar dates: {counts['unresolved_calendar_days']:,}",
        "",
        "## Calendar states",
        "",
        "| State | Rows |",
        "| --- | ---: |",
    ]
    for state, count in sorted(counts["calendar_state_counts"].items()):
        report.append(f"| {state} | {count:,} |")
    report.extend([
        "",
        "## Feature eligibility",
        "",
        "| Eligibility | Rows |",
        "| --- | ---: |",
    ])
    for status, count in sorted(counts["feature_eligibility_counts"].items()):
        report.append(f"| {status} | {count:,} |")
    report.extend([
        "",
        "## Crypto weekend feature",
        "",
        f"- Valid Friday-to-Sunday crypto weekend returns: {counts['crypto_weekend_valid']:,}",
        "",
        "| Status | Rows |",
        "| --- | ---: |",
    ])
    for status, count in sorted(counts["crypto_weekend_status_counts"].items()):
        report.append(f"| {status} | {count:,} |")
    report.extend([
        "",
        "## Forward target statuses",
        "",
        "| Status | Rows |",
        "| --- | ---: |",
    ])
    for status, count in sorted(counts["target_status_counts"].items()):
        report.append(f"| {status} | {count:,} |")
    report.extend([
        "",
        "## Decision-time contract",
        "",
        "- A decision on D uses only daily observations with observation_date strictly earlier than D.",
        "- Daily bars labelled D-1 are assumed complete by 00:05 UTC on D under the accepted date-based approximation.",
        "- For Monday decisions, completed weekend crypto candles can enter features; traditional-market features remain as-of the latest prior close and carry an explicit age.",
        "- A separate Monday-only crypto weekend return measures Friday close to Sunday close. It is populated only when Friday, Saturday and Sunday are all usable and share one continuity segment; exact interval endpoints are stored. The ordinary daily crypto return is unchanged.",
        "- Feature returns and yield changes retain their exact start/end observation dates. Correlations are comparable only when the feature-change intervals match; do not pair mismatched stale intervals as if synchronized.",
        "- Forward targets are stored separately. Their anchor is the last usable close strictly before D; horizon H ends at the H-th usable close on/after D. Thus H=1 includes the first complete post-decision close-to-close move. H counts usable observations, not certified exchange sessions.",
        "- Yield targets are changes in basis points; other series use close-to-close returns.",
        "",
        "## Calendar interpretation",
        "",
        "- OBSERVED, MASKED, EXCLUDED_QUALITY, SPECIAL_SESSION_EXCLUDED and CLOSED_WEEKEND are explicit states.",
        "- Weekday dates without a source row are NO_OBSERVATION_UNRESOLVED, not assumed holidays. Crypto weekend absences are also unresolved.",
        "- This is a conservative calendar-status layer, not a fully certified exchange holiday calendar.",
        "",
        "## Important limitations",
        "",
        "- Decision timestamps are a documented daily-bar approximation, not verified historical publication timestamps.",
        "- Same-date target closes across MOEX, US markets and crypto are not synchronized intraday; targets are strictly post-decision but their elapsed clock time differs by market.",
        "- CNYRUBF/IMOEXF are tagged VOLUME_PROXY_ONLY: only volume/turnover fields are exposed; close-price features and price targets are suppressed.",
        "- Yahoo continuous-futures features remain tagged UNVALIDATED_VENDOR_ROLL; forward targets are populated with status VENDOR_CONTINUOUS_ASSUMPTION under the accepted modeling assumption, not represented as verified same-contract returns or executable futures PnL.",
        "- No execution price, slippage, market impact or fill assumptions are included.",
        "- Full-sample correlations are descriptive only. Predictive selection requires time-ordered train/validation/test splits and a holdout not used for hypothesis selection.",
        "",
    ])
    report_path.write_text("\n".join(report), encoding="utf-8")
    return {**counts, "output": str(output_path), "report": str(report_path)}


def main():
    parser = argparse.ArgumentParser(description="Build a point-in-time decision/calendar panel.")
    parser.add_argument("--input-db", default=str(INPUT_DEFAULT))
    parser.add_argument("--output-db", default=str(OUTPUT_DEFAULT))
    parser.add_argument("--report", default=str(REPORT_DEFAULT))
    args = parser.parse_args()
    result = build(Path(args.input_db), Path(args.output_db), Path(args.report))
    print("DECISION PANEL COMPLETE")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
