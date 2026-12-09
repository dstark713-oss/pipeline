from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from bisect import bisect_left
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DEFAULT = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
PANEL_DEFAULT = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
REPORT_DEFAULT = ROOT / "docs/research/global_macro_trading/reports/edge_discovery.md"
OUTPUT_DEFAULT = ROOT / "data/gm_dataset/edge_discovery"
LOOKBACKS = (1, 2, 3, 5, 10, 20, 40, 60, 120, 240)
HORIZONS = (1, 5, 20, 60)
LAGS = (1, 2, 3, 5, 10, 20, 40, 60, 120, 240)
TRADABLE_ASSET_IDS = {
    "CNYRUB_TOM", "IMOEX", "RGBI", "SP500_INDEX", "NASDAQ100_INDEX",
    "BTCUSDT_SPOT", "ETHUSDT_SPOT", "BRENT_FUT_YAHOO",
    "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO",
}
NONTRADABLE_MARKER_IDS = {"VIX", "DXY", "US10Y", "US5Y", "US13W"}


def instrument_group(instrument_id):
    if instrument_id in TRADABLE_ASSET_IDS:
        return "tradable_asset"
    if instrument_id in NONTRADABLE_MARKER_IDS:
        return "nontradable_marker"
    if instrument_id in VOLUME_PROXIES:
        return "volume_proxy"
    raise ValueError(f"Instrument has no explicit research group: {instrument_id}")
YIELDS = {"US10Y", "US5Y", "US13W"}
VOLUME_PROXIES = {"CNYRUBF", "IMOEXF"}
VALID_TARGETS = {"OK", "VENDOR_CONTINUOUS_ASSUMPTION"}


def connect_ro(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def corr(x, y):
    if len(x) < 3 or len(x) != len(y):
        return None
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if np.std(x) == 0 or np.std(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def average_ranks(values):
    order = np.argsort(values, kind="mergesort")
    sorted_values = values[order]
    ranks = np.empty(len(values), dtype=float)
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and sorted_values[end] == sorted_values[start]:
            end += 1
        ranks[order[start:end]] = (start + 1 + end) / 2.0
        start = end
    return ranks


def deduplicate_pairs(x, y, interval_keys):
    """Keep one observation per unique predictor/target interval combination."""
    seen = set()
    keep = []
    for i, key in enumerate(interval_keys):
        if key not in seen:
            seen.add(key)
            keep.append(i)
    return np.asarray(x, dtype=float)[keep], np.asarray(y, dtype=float)[keep]


def association(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    n = len(x)
    nonzero = (x != 0) & (y != 0)
    return {
        "n": n,
        "pearson": corr(x, y),
        "spearman": corr(average_ranks(x), average_ranks(y)) if n >= 3 else None,
        "sign_agreement": float(np.mean(np.sign(x[nonzero]) == np.sign(y[nonzero]))) if np.any(nonzero) else None,
        "sign_reversal": float(np.mean(np.sign(x[nonzero]) != np.sign(y[nonzero]))) if np.any(nonzero) else None,
    }


def return_series(rows, iid):
    values, dates, segments = [], [], []
    previous = None
    for row in rows:
        if row["status"] != "USABLE" or row["close"] is None:
            continue
        close, segment = float(row["close"]), int(row["continuity_segment"])
        if previous is not None and previous[1] == segment:
            prior = previous[0]
            if iid in YIELDS:
                value = (close - prior) * 10.0
            elif close > 0 and prior > 0:
                value = float(np.log(close / prior))
            else:
                value = None
            if value is not None and np.isfinite(value):
                values.append(value)
                dates.append(row["observation_date"])
                segments.append(segment)
        previous = (close, segment)
    return np.asarray(values), np.asarray(dates), np.asarray(segments)


def acf_table(iid, values, segments):
    result = []
    for lag in LAGS:
        if len(values) <= lag:
            x, y = np.array([]), np.array([])
        else:
            same_segment = segments[lag:] == segments[:-lag]
            x, y = values[lag:][same_segment], values[:-lag][same_segment]
        result.append({
            "instrument_id": iid,
            "series_type": "yield_change_bps" if iid in YIELDS else "log_return",
            "lag_observations": lag,
            "n_pairs": len(x),
            "autocorrelation": corr(x, y),
        })
    return result


def trailing_move(usable, decision_date, lookback, iid):
    dates = [r["observation_date"] for r in usable]
    end = bisect_left(dates, decision_date) - 1
    if end < lookback:
        return None
    window = usable[end - lookback:end + 1]
    if len({int(r["continuity_segment"]) for r in window}) != 1:
        return None
    first, last = float(window[0]["close"]), float(window[-1]["close"])
    if iid in YIELDS:
        return (last - first) * 10.0
    if first <= 0 or last <= 0:
        return None
    return float(np.log(last / first))


def trailing_moves(usable, decision_dates, lookback, iid):
    """Vectorized as-of cumulative move; never crosses continuity segments."""
    obs_dates = np.asarray([r["observation_date"] for r in usable], dtype=str)
    closes = np.asarray([r["close"] for r in usable], dtype=float)
    segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
    decisions = np.asarray(decision_dates, dtype=str)
    end = np.searchsorted(obs_dates, decisions, side="left") - 1
    start = end - lookback
    result = np.full(len(decisions), np.nan, dtype=float)
    valid = (start >= 0) & (end >= 0)
    valid_indices = np.flatnonzero(valid)
    if len(valid_indices):
        s, e = start[valid], end[valid]
        valid[valid_indices] &= segments[s] == segments[e]
        valid_indices = np.flatnonzero(valid)
        if len(valid_indices):
            s, e = start[valid], end[valid]
            first, last = closes[s], closes[e]
            if iid in YIELDS:
                result[valid] = (last - first) * 10.0
            else:
                positive = (first > 0) & (last > 0)
                valid_indices = np.flatnonzero(valid)
                valid[valid_indices[~positive]] = False
                result[valid] = np.log(last[positive] / first[positive])
    return result


def write_csv(path, rows, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run(processed_db, panel_db, output_dir, report_path):
    if not processed_db.exists() or not panel_db.exists():
        raise FileNotFoundError("Run after the processed dataset and decision panel exist.")
    db = connect_ro(processed_db)
    try:
        instruments = [dict(r) for r in db.execute(
            "SELECT instrument_id, description, series_role FROM instruments ORDER BY instrument_id"
        )]
        observations = [dict(r) for r in db.execute("""
            SELECT instrument_id, observation_date, close, status, continuity_segment
            FROM observations ORDER BY instrument_id, observation_date, source_candle_time
        """)]
    finally:
        db.close()

    panel = connect_ro(panel_db)
    try:
        decision_dates = [r[0] for r in panel.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        )]
        targets = [dict(r) for r in panel.execute("""
            SELECT decision_date, instrument_id, horizon_observations, target_status,
                   target_start_close_date AS target_start_date,
                   target_end_close_date AS target_end_date,
                   target_return, target_yield_change_bps
            FROM forward_targets ORDER BY instrument_id, decision_date, horizon_observations
        """)]
        panel_horizons = list(panel.execute(
            "SELECT DISTINCT horizon_observations FROM forward_targets"
        ))
        weekends = [dict(r) for r in panel.execute("""
            SELECT decision_date, instrument_id, crypto_weekend_return,
                   crypto_weekend_start_date, crypto_weekend_end_date, crypto_weekend_status
            FROM features WHERE instrument_id IN ('BTCUSDT_SPOT','ETHUSDT_SPOT')
        """)]
    finally:
        panel.close()

    by_instrument = {}
    for row in observations:
        by_instrument.setdefault(row["instrument_id"], []).append(row)
    target_map = {(r["instrument_id"], r["decision_date"], int(r["horizon_observations"])): r for r in targets}
    weekend_map = {(r["instrument_id"], r["decision_date"]): r for r in weekends}
    available_horizons = {int(r[0]) for r in panel_horizons}
    missing_horizons = set(HORIZONS) - available_horizons
    if missing_horizons:
        raise RuntimeError(
            f"Decision panel lacks required horizons {sorted(missing_horizons)}. "
            "Rebuild it with the current build_decision_panel.py first."
        )

    acf_rows, momentum_rows, universe_rows = [], [], []
    status_counts = {}
    for instrument in instruments:
        iid = instrument["instrument_id"]
        if instrument["series_role"] == "volume_proxy" or iid in VOLUME_PROXIES:
            continue
        rows = by_instrument.get(iid, [])
        usable = [r for r in rows if r["status"] == "USABLE" and r["close"] is not None]
        if len(usable) < 3:
            continue
        group = instrument_group(iid)
        values, dates, segments = return_series(rows, iid)
        acf_rows.extend({**r, "instrument_group": group} for r in acf_table(iid, values, segments))
        universe_rows.append({
            "instrument_id": iid,
            "instrument_group": group,
            "description": instrument["description"],
            "series_type": "yield_change_bps" if iid in YIELDS else "log_return",
            "usable_closes": len(usable),
            "return_observations": len(values),
            "first_return_date": str(dates[0]) if len(dates) else "",
            "last_return_date": str(dates[-1]) if len(dates) else "",
        })

        for lookback in LOOKBACKS:
            predictor = trailing_moves(usable, decision_dates, lookback, iid)
            for horizon in HORIZONS:
                xs, ys, interval_keys = [], [], []
                obs_dates = np.asarray([r["observation_date"] for r in usable], dtype=str)
                end_indices = np.searchsorted(obs_dates, np.asarray(decision_dates, dtype=str), side="left") - 1
                start_indices = end_indices - lookback
                for day_index, day in enumerate(decision_dates):
                    x = predictor[day_index]
                    target = target_map.get((iid, day, horizon))
                    if not np.isfinite(x) or target is None:
                        continue
                    status = target["target_status"]
                    status_counts[status] = status_counts.get(status, 0) + 1
                    if status not in VALID_TARGETS:
                        continue
                    if iid in YIELDS:
                        y = target["target_yield_change_bps"]
                    else:
                        simple = target["target_return"]
                        y = None if simple is None or simple <= -1 else float(np.log1p(simple))
                    if y is not None:
                        xs.append(x)
                        ys.append(float(y))
                        si, ei = start_indices[day_index], end_indices[day_index]
                        interval_keys.append((
                            usable[si]["observation_date"], usable[ei]["observation_date"],
                            target["target_start_date"], target["target_end_date"],
                        ))
                xs, ys = deduplicate_pairs(xs, ys, interval_keys)
                momentum_rows.append({
                    "instrument_id": iid,
                    "instrument_group": group,
                    "predictor": "trailing_yield_change_bps" if iid in YIELDS else "trailing_log_return",
                    "lookback_observations": lookback,
                    "target": "forward_yield_change_bps" if iid in YIELDS else "forward_log_return",
                    "target_horizon_observations": horizon,
                    **association(xs, ys),
                })

        if iid in {"BTCUSDT_SPOT", "ETHUSDT_SPOT"}:
            for horizon in HORIZONS:
                xs, ys, interval_keys = [], [], []
                for day in decision_dates:
                    w = weekend_map.get((iid, day))
                    target = target_map.get((iid, day, horizon))
                    if (w is None or w["crypto_weekend_status"] != "OK"
                            or w["crypto_weekend_return"] is None or target is None
                            or target["target_status"] not in VALID_TARGETS):
                        continue
                    simple = target["target_return"]
                    if simple is not None and simple > -1:
                        xs.append(float(np.log1p(w["crypto_weekend_return"])))
                        ys.append(float(np.log1p(simple)))
                        interval_keys.append((
                            w["crypto_weekend_start_date"], w["crypto_weekend_end_date"],
                            target["target_start_date"], target["target_end_date"],
                        ))
                xs, ys = deduplicate_pairs(xs, ys, interval_keys)
                momentum_rows.append({
                    "instrument_id": iid,
                    "instrument_group": group,
                    "predictor": "separate_monday_friday_sunday_log_return",
                    "lookback_observations": "FRI_SUN",
                    "target": "forward_log_return",
                    "target_horizon_observations": horizon,
                    **association(xs, ys),
                })

    acf_cols = ["instrument_id", "instrument_group", "series_type", "lag_observations", "n_pairs", "autocorrelation"]
    mom_cols = ["instrument_id", "instrument_group", "predictor", "lookback_observations", "target",
                "target_horizon_observations", "n", "pearson", "spearman",
                "sign_agreement", "sign_reversal"]
    universe_cols = ["instrument_id", "instrument_group", "description", "series_type", "usable_closes",
                     "return_observations", "first_return_date", "last_return_date"]
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "edge_autocorrelation.csv", acf_rows, acf_cols)
    write_csv(output_dir / "edge_momentum_forward.csv", momentum_rows, mom_cols)
    write_csv(output_dir / "edge_instrument_universe.csv", universe_rows, universe_cols)

    eligible = [r for r in momentum_rows if r["n"] >= 100 and r["spearman"] is not None]
    groups = (
        ("tradable_asset", "Tradable asset series"),
        ("nontradable_marker", "Non-tradable markers"),
    )
    lines = [
        "# Stage 4.1 — Instrument-level edge discovery (expanded horizons)", "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Instruments analyzed: {len(universe_rows)}",
        "- Primary question: does an instrument's own past movement predict its own future movement?",
        "- Tradable asset series and non-tradable markers are reported separately and never ranked in one combined list.",
        "- Accepted research convention: spot/index proxy series are valid research representations for the asset; this is not a derivatives-arbitrage or contract-execution study.",
        "- Commodity series remain Yahoo vendor continuous proxies under VENDOR_CONTINUOUS_ASSUMPTION.",
        "- Price series use log returns; yield markers use changes in basis points.",
        "- No risk statistics, cross-asset dependencies, lead/lag, regimes, significance tests or backtests are included.",
        "", "## Method", "",
        f"- Lookbacks (usable-observation intervals): {', '.join(map(str, LOOKBACKS))}.",
        f"- Forward horizons (usable observations after decision): {', '.join(map(str, HORIZONS))}.",
        f"- Return autocorrelation lags: {', '.join(map(str, LAGS))}.",
        "- A lookback of 240 uses 241 usable closes and measures the cumulative move between the endpoints.",
        "- Pearson/Spearman association, sign continuation and reversal rates are descriptive. No p-values are computed.",
        "- Repeated decision labels with identical predictor and target intervals are deduplicated. Adjacent overlapping but non-identical intervals remain dependent; N is not an independent-sample count.",
        "- BTC/ETH Monday Friday-to-Sunday return remains a separate predictor and is deduplicated by exact weekend and target intervals.",
        "- CNYRUBF/IMOEXF volume proxies are excluded from price prediction.",
        "", "## Instrument inventory", "",
        "| Group | Instrument | Series | Usable closes | Return observations | First | Last |",
        "| --- | --- | --- | ---: | ---: | --- | --- |",
    ]
    for r in universe_rows:
        lines.append(
            f"| {r['instrument_group']} | {r['instrument_id']} | {r['series_type']} | "
            f"{r['usable_closes']} | {r['return_observations']} | "
            f"{r['first_return_date']} | {r['last_return_date']} |"
        )
    for group, heading in groups:
        lines += ["", f"## {heading}", "",
                  "Best five descriptive configurations per instrument (N ≥ 100), sorted by absolute Spearman. Full grid is in the machine CSV.", ""]
        for instrument in sorted(r["instrument_id"] for r in universe_rows if r["instrument_group"] == group):
            selected = sorted(
                [r for r in eligible if r["instrument_group"] == group and r["instrument_id"] == instrument],
                key=lambda r: abs(r["spearman"]), reverse=True
            )[:5]
            if not selected:
                lines += [f"### {instrument}", "", "No configuration reached N ≥ 100.", ""]
                continue
            lines += [f"### {instrument}", "",
                      "| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |",
                      "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
            for r in selected:
                fmt = lambda x: "" if x is None else f"{x:.4f}"
                lines.append(
                    f"| {r['predictor']} | {r['lookback_observations']} | "
                    f"{r['target_horizon_observations']} | {r['n']} | "
                    f"{fmt(r['pearson'])} | {fmt(r['spearman'])} | "
                    f"{fmt(r['sign_agreement'])} | {fmt(r['sign_reversal'])} |"
                )
            lines.append("")
    lines += ["## Return autocorrelation", "",
              "Autocorrelation of log returns (assets) or basis-point changes (yield markers).",
              "",
              "| Group | Instrument | Series | Lag | N pairs | Autocorrelation |",
              "| --- | --- | --- | ---: | ---: | ---: |"]
    for r in acf_rows:
        value = "" if r["autocorrelation"] is None else f"{r['autocorrelation']:.4f}"
        lines.append(
            f"| {r['instrument_group']} | {r['instrument_id']} | {r['series_type']} | "
            f"{r['lag_observations']} | {r['n_pairs']} | {value} |"
        )
    lines += ["", "## Interpretation boundary", "",
              "- This is an exploratory map of own-series predictability, not a validated trading edge or causal result.",
              "- The full historical sample has been viewed; this is not independent holdout evidence.",
              "- Cash/index/spot series are intentionally accepted as research proxies for the corresponding tradable asset. No futures-vs-spot equivalence or derivatives arbitrage is being claimed.",
              "- Commodity results rely on VENDOR_CONTINUOUS_ASSUMPTION; their vendor roll construction is not verified.",
              "- Adjacent overlapping lookback/target intervals induce dependence. The reported N is a count of unique interval pairs, not independent observations.",
              "- Markers are not trading targets in this module. Their own-series persistence is reported separately; using markers to predict assets belongs to cross-asset/lead-lag modules.",
              "", "## Machine outputs", "",
              "- data/gm_dataset/edge_discovery/edge_autocorrelation.csv",
              "- data/gm_dataset/edge_discovery/edge_momentum_forward.csv",
              "- data/gm_dataset/edge_discovery/edge_instrument_universe.csv", ""]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return {"instruments_analyzed": len(universe_rows), "autocorrelation_rows": len(acf_rows),
            "momentum_relationships": len(momentum_rows), "ranked_candidates_n_ge_100": len(eligible),
            "target_status_counts": status_counts, "report": str(report_path),
            "output_dir": str(output_dir)}


def main():
    parser = argparse.ArgumentParser(description="Stage 4.1 instrument-level edge discovery.")
    parser.add_argument("--processed-db", default=str(PROCESSED_DEFAULT))
    parser.add_argument("--panel-db", default=str(PANEL_DEFAULT))
    parser.add_argument("--output-dir", default=str(OUTPUT_DEFAULT))
    parser.add_argument("--report", default=str(REPORT_DEFAULT))
    args = parser.parse_args()
    result = run(Path(args.processed_db), Path(args.panel_db), Path(args.output_dir), Path(args.report))
    print("EDGE DISCOVERY COMPLETE")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
