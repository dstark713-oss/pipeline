from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
PANEL_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
REPORT_DEFAULT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "commodity_roll_sensitivity.md"
JSON_DEFAULT = ROOT / "data" / "gm_dataset" / "commodity_roll_sensitivity.json"
CUTOFF = "2026-12-01"
COMMODITIES = ("BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO")
YAHOO_CONTINUOUS = set(COMMODITIES)
HORIZONS = (1, 5, 20)


def connect_readonly(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def quantile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    xs = sorted(values)
    pos = (len(xs) - 1) * p
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return xs[lo]
    return xs[lo] * (hi - pos) + xs[hi] * (pos - lo)


def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "mean": statistics.fmean(values),
        "std": statistics.pstdev(values),
        "median": statistics.median(values),
        "q01": quantile(values, .01),
        "q05": quantile(values, .05),
        "q95": quantile(values, .95),
        "q99": quantile(values, .99),
        "min": min(values),
        "max": max(values),
        "max_abs": max(abs(x) for x in values),
    }


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    dx, dy = [x - mx for x in xs], [y - my for y in ys]
    sx = math.sqrt(sum(x*x for x in dx))
    sy = math.sqrt(sum(y*y for y in dy))
    if sx == 0 or sy == 0:
        return None
    return sum(x*y for x, y in zip(dx, dy)) / (sx * sy)


def robust_outlier_intervals(pairs: list[dict], threshold: float = 8.0) -> set[tuple[str, str]]:
    if len(pairs) < 100:
        return set()
    scaled = [
        math.log(p["end_close"] / p["start_close"]) / math.sqrt(max(p["elapsed_days"], 1))
        for p in pairs
    ]
    center = statistics.median(scaled)
    mad = statistics.median(abs(x - center) for x in scaled)
    if mad > 1e-12:
        scale = mad / 0.67448975
    else:
        q75, q25 = quantile(scaled, .75), quantile(scaled, .25)
        iqr = q75 - q25
        if iqr <= 1e-12:
            return set()
        scale = iqr / 1.3489795
    return {
        (p["start_date"], p["end_date"])
        for p, x in zip(pairs, scaled)
        if abs((x - center) / scale) >= threshold
    }


def make_pairs(observations: list[dict]) -> list[dict]:
    usable = [o for o in observations if o["status"] == "USABLE" and o["close"] is not None]
    pairs = []
    for previous, current in zip(usable, usable[1:]):
        if previous["continuity_segment"] != current["continuity_segment"]:
            continue
        start, end = previous["observation_date"], current["observation_date"]
        elapsed = max((date.fromisoformat(end) - date.fromisoformat(start)).days, 1)
        pairs.append({
            "start_date": start, "end_date": end,
            "start_close": float(previous["close"]), "end_close": float(current["close"]),
            "return": float(current["close"]) / float(previous["close"]) - 1.0,
            "elapsed_days": elapsed,
        })
    return pairs


def classify_intervals(pairs: list[dict]) -> dict:
    month_boundary = {
        (p["start_date"], p["end_date"])
        for p in pairs if p["start_date"][:7] != p["end_date"][:7]
    }
    outliers = robust_outlier_intervals(pairs)
    return {
        "month_boundary": month_boundary,
        "robust_8sigma": outliers,
        "union_stress": month_boundary | outliers,
    }


def scenario_values(pairs: list[dict], excluded: set[tuple[str, str]]) -> list[float]:
    return [p["return"] for p in pairs if (p["start_date"], p["end_date"]) not in excluded]


def load_inputs(processed_path: Path, panel_path: Path) -> dict:
    processed = connect_readonly(processed_path)
    panel = connect_readonly(panel_path)
    try:
        pmeta = {r["key"]: r["value"] for r in processed.execute("SELECT key,value FROM metadata")}
        panel_meta = {r["key"]: r["value"] for r in panel.execute("SELECT key,value FROM metadata")}
        if pmeta.get("processing_version") != "2026-12-09-fast-pass-v4":
            raise ValueError("Processed DB version mismatch. Rebuild with the current processor.")
        observations = {
            iid: [dict(r) for r in processed.execute("""
                SELECT instrument_id, observation_date, close, status, reason_code,
                       continuity_segment, close_return_start_date
                FROM observations WHERE instrument_id=? AND observation_date<=?
                ORDER BY observation_date, source_candle_time
            """, (iid, CUTOFF))]
            for iid in COMMODITIES
        }
        decision_dates = [r["decision_date"] for r in panel.execute(
            "SELECT decision_date FROM decision_points WHERE decision_date<=? ORDER BY decision_date", (CUTOFF,)
        )]
        features = [dict(r) for r in panel.execute("""
            SELECT decision_date, instrument_id, feature_return, feature_yield_change_bps,
                   feature_change_start_date, feature_change_end_date, pit_eligibility
            FROM features
            WHERE decision_date<=?
              AND (feature_return IS NOT NULL OR feature_yield_change_bps IS NOT NULL)
              AND feature_change_start_date IS NOT NULL AND feature_change_end_date IS NOT NULL
        """, (CUTOFF,))]
    finally:
        processed.close()
        panel.close()
    return {
        "processed_metadata": pmeta,
        "panel_metadata": panel_meta,
        "observations": observations,
        "decision_dates": decision_dates,
        "features": features,
    }


def build_targets(observations: list[dict], decision_dates: list[str], flagged: set[tuple[str, str]]) -> dict:
    usable = [o for o in observations if o["status"] == "USABLE" and o["close"] is not None]
    dates = [o["observation_date"] for o in usable]
    out = {
        h: {
            "all": [], "stress": [], "all_by_path": {}, "stress_by_path": {},
            "flagged_labels": 0, "valid_labels": 0, "flagged_paths": set(),
        }
        for h in HORIZONS
    }
    for decision in decision_dates:
        # Last close strictly before D is the anchor; first close on/after D is future observation 1.
        lo, hi = 0, len(dates)
        while lo < hi:
            mid = (lo + hi) // 2
            if dates[mid] < decision:
                lo = mid + 1
            else:
                hi = mid
        future_idx = lo
        anchor_idx = future_idx - 1
        if anchor_idx < 0:
            continue
        for horizon in HORIZONS:
            end_idx = future_idx + horizon - 1
            if end_idx >= len(usable):
                continue
            start_obs, end_obs = usable[anchor_idx], usable[end_idx]
            if start_obs["continuity_segment"] != end_obs["continuity_segment"]:
                continue
            path_pairs = [
                (usable[i]["observation_date"], usable[i + 1]["observation_date"])
                for i in range(anchor_idx, end_idx)
            ]
            if any(pair in flagged for pair in path_pairs):
                is_flagged = True
            else:
                is_flagged = False
            value = float(end_obs["close"]) / float(start_obs["close"]) - 1.0
            path_key = (start_obs["observation_date"], end_obs["observation_date"])
            out[horizon]["all"].append(value)
            out[horizon]["all_by_path"].setdefault(path_key, value)
            out[horizon]["valid_labels"] += 1
            if is_flagged:
                out[horizon]["flagged_labels"] += 1
                out[horizon]["flagged_paths"].add(path_key)
            else:
                out[horizon]["stress"].append(value)
                out[horizon]["stress_by_path"].setdefault(path_key, value)
    for horizon in HORIZONS:
        out[horizon]["unique_all"] = list(out[horizon]["all_by_path"].values())
        out[horizon]["unique_stress"] = list(out[horizon]["stress_by_path"].values())
        out[horizon]["unique_valid_labels"] = len(out[horizon]["all_by_path"])
        out[horizon]["unique_flagged_labels"] = len(out[horizon]["flagged_paths"])
    return out


def run(processed_path: Path, panel_path: Path) -> dict:
    data = load_inputs(processed_path, panel_path)
    result = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "sample_cutoff_inclusive": CUTOFF,
        "processed_database": str(processed_path),
        "decision_panel_database": str(panel_path),
        "read_only": True,
        "scope": "Sensitivity analysis only. No production observations are masked, adjusted, deleted, or reclassified.",
        "instruments": {},
    }
    for iid in COMMODITIES:
        obs = data["observations"].get(iid, [])
        pairs = make_pairs(obs)
        flags = classify_intervals(pairs)
        all_intervals = {(p["start_date"], p["end_date"]) for p in pairs}
        scenarios = {
            "BASE_ALL_OBSERVED_INTERVALS": set(),
            "CALENDAR_MONTH_BOUNDARY_STRESS": flags["month_boundary"],
            "ROBUST_8SIGMA_OUTLIER_STRESS": flags["robust_8sigma"],
            "UNION_STRESS": flags["union_stress"],
        }
        returns = {
            name: summarize(scenario_values(pairs, excluded))
            for name, excluded in scenarios.items()
        }
        intervals = {}
        for name, excluded in scenarios.items():
            kept = all_intervals - excluded
            intervals[name] = {
                "excluded_intervals": len(excluded & all_intervals),
                "excluded_share_of_return_intervals_pct": 100 * len(excluded & all_intervals) / len(all_intervals) if all_intervals else None,
                "retained_intervals": len(kept),
            }

        # Cross-asset dependence: exact interval matching only. Compare full sample
        # with stress samples after removing commodity intervals flagged by each screen.
        feature_by_key = defaultdict(dict)
        for f in data["features"]:
            feature_by_key[(f["instrument_id"], f["feature_change_start_date"], f["feature_change_end_date"])] = (
                f["feature_return"] if f["feature_return"] is not None else f["feature_yield_change_bps"]
            )
        cross_asset = {}
        for other in sorted({f["instrument_id"] for f in data["features"]} - {iid} - YAHOO_CONTINUOUS):
            aligned = []
            for p in pairs:
                key = (other, p["start_date"], p["end_date"])
                if key in feature_by_key:
                    aligned.append((p, feature_by_key[key]))
            if len(aligned) < 3:
                continue
            base_corr = pearson([p["return"] for p, _ in aligned], [v for _, v in aligned])
            entry = {"matched_interval_n": len(aligned), "base_correlation": base_corr, "scenarios": {}}
            for name, excluded in scenarios.items():
                sample = [(p, v) for p, v in aligned if (p["start_date"], p["end_date"]) not in excluded]
                corr = pearson([p["return"] for p, _ in sample], [v for _, v in sample])
                entry["scenarios"][name] = {"n": len(sample), "correlation": corr}
            cross_asset[other] = entry

        target_sensitivity = {}
        for name, excluded in scenarios.items():
            labels = build_targets(obs, data["decision_dates"], excluded)
            target_sensitivity[name] = {
                str(h): {
                    "base": summarize(labels[h]["unique_all"]),
                    "stress": summarize(labels[h]["unique_stress"]),
                    "decision_label_count": labels[h]["valid_labels"],
                    "decision_flagged_labels": labels[h]["flagged_labels"],
                    "unique_flagged_labels": labels[h]["unique_flagged_labels"],
                    "flagged_share_pct": 100 * labels[h]["flagged_labels"] / labels[h]["valid_labels"] if labels[h]["valid_labels"] else None,
                    "unique_flagged_share_pct": 100 * labels[h]["unique_flagged_labels"] / labels[h]["unique_valid_labels"] if labels[h]["unique_valid_labels"] else None,
                }
                for h in HORIZONS
            }

        result["instruments"][iid] = {
            "observation_rows": len(obs),
            "usable_observation_rows": sum(o["status"] == "USABLE" and o["close"] is not None for o in obs),
            "return_intervals": len(pairs),
            "month_boundary_intervals": len(flags["month_boundary"]),
            "robust_8sigma_intervals": len(flags["robust_8sigma"]),
            "interval_scenarios": intervals,
            "daily_return_statistics": returns,
            "exact_interval_cross_asset_correlations": cross_asset,
            "forward_target_sensitivity": target_sensitivity,
            "limits": [
                "Calendar-month boundary is only a stress proxy, not an exchange expiry date or an identified roll.",
                "An 8-sigma robust outlier is a sensitivity flag, not proof of a bad observation or roll.",
                "The stress samples deliberately remove flagged intervals only for comparison; they do not recommend deleting genuine market shocks.",
                "No dated-contract identity is present in the Yahoo continuous series, so this cannot validate investable contract P&L or reconstruct roll yield.",
                "No predictive model is fitted; this measures descriptive distribution, matched-interval correlation, and forward-label sensitivity only. Daily decision dates and forward labels overlap, so label counts are not independent sample sizes.",
            ],
        }
    return result


def fmt(value, digits=4):
    return "—" if value is None else f"{value:.{digits}f}"


def markdown_report(result: dict) -> str:
    lines = [
        "# Commodity Continuous-Futures Sensitivity Check", "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Sample cutoff: {result['sample_cutoff_inclusive']} inclusive",
        f"- Processed DB: {result['processed_database']}",
        f"- Decision panel DB: {result['decision_panel_database']}",
        "- Source access: read-only; no production data mutated.", "",
        "## What this check answers", "",
        "It quantifies whether a small set of possible transition/outlier intervals materially changes (1) each commodity's daily-return distribution, (2) correlations with other assets on exactly matching return intervals, and (3) forward close-to-close labels reconstructed with the decision panel's anchor/horizon convention.",
        "",
        "Three stress screens are kept separate: calendar-month boundary intervals; robust 8-sigma return candidates; and their union. The base sample retains every currently usable interval. None of the stress screens is treated as a confirmed roll classification or a data-cleaning recommendation.",
        "",
        "## Instrument summary", "",
        "| Instrument | Usable observations | Return intervals | Month-boundary intervals | 8σ intervals |",
        "|---|---:|---:|---:|---:|",
    ]
    for iid, x in result["instruments"].items():
        lines.append(f"| {iid} | {x['usable_observation_rows']} | {x['return_intervals']} | {x['month_boundary_intervals']} | {x['robust_8sigma_intervals']} |")
    for iid, x in result["instruments"].items():
        lines += ["", f"## {iid}", "",
                  "### Daily return distribution", "",
                  "| Scenario | N | Mean | Std | Δ Std % vs base | Median | Q01 | Q05 | Q95 | Q99 | Max abs | Excluded intervals | Excluded share |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        base_std = x["daily_return_statistics"]["BASE_ALL_OBSERVED_INTERVALS"].get("std")
        for name, stats in x["daily_return_statistics"].items():
            iv = x["interval_scenarios"][name]
            std_delta = ((stats["std"] / base_std) - 1.0) * 100 if stats.get("std") is not None and base_std else None
            lines.append(
                f"| {name} | {stats.get('n',0)} | {fmt(stats.get('mean'))} | {fmt(stats.get('std'))} | {fmt(std_delta,2)}% | "
                f"{fmt(stats.get('median'))} | {fmt(stats.get('q01'))} | {fmt(stats.get('q05'))} | "
                f"{fmt(stats.get('q95'))} | {fmt(stats.get('q99'))} | {fmt(stats.get('max_abs'))} | "
                f"{iv['excluded_intervals']} | {fmt(iv['excluded_share_of_return_intervals_pct'],2)}% |"
            )
        lines += ["", "### Exact-interval cross-asset correlations", "",
                  "Correlations are paired only where the commodity return and the other instrument's return or yield-change feature have identical start and end dates. Yield changes remain in bps. Values are descriptive, not predictive.", "",
                  "| Other instrument | Base N | Base corr | Month N / corr | 8σ N / corr | Union N / corr |",
                  "|---|---:|---:|---:|---:|---:|"]
        for other, entry in sorted(x["exact_interval_cross_asset_correlations"].items()):
            sc = entry["scenarios"]
            lines.append(f"| {other} | {entry['matched_interval_n']} | {fmt(entry['base_correlation'],3)} | "
                         f"{sc['CALENDAR_MONTH_BOUNDARY_STRESS']['n']} / {fmt(sc['CALENDAR_MONTH_BOUNDARY_STRESS']['correlation'],3)} | "
                         f"{sc['ROBUST_8SIGMA_OUTLIER_STRESS']['n']} / {fmt(sc['ROBUST_8SIGMA_OUTLIER_STRESS']['correlation'],3)} | "
                         f"{sc['UNION_STRESS']['n']} / {fmt(sc['UNION_STRESS']['correlation'],3)} |")
        lines += ["", "### Forward-label sensitivity", "",
                  "Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. The report deduplicates identical start/end target paths for distribution statistics, while also showing the number of calendar decision labels that map to them. This avoids overweighting closed-market dates that reuse the same next tradable close. These are research labels, not executable P&L.", "",
                  "| Scenario | Horizon | Decision labels | Unique base paths | Unique stress paths | Unique flagged paths | Flagged path share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for scenario, horizons in x["forward_target_sensitivity"].items():
            for horizon, vals in horizons.items():
                b, s = vals["base"], vals["stress"]
                mean_delta_pp = (s["mean"] - b["mean"]) * 100 if s.get("mean") is not None and b.get("mean") is not None else None
                std_delta_pct = ((s["std"] / b["std"]) - 1) * 100 if s.get("std") is not None and b.get("std") else None
                lines.append(f"| {scenario} | {horizon} | {vals['decision_label_count']} | {b.get('n',0)} | {s.get('n',0)} | "
                             f"{vals['unique_flagged_labels']} | {fmt(vals['unique_flagged_share_pct'],2)}% | "
                             f"{fmt(b.get('mean'))} | {fmt(s.get('mean'))} | {fmt(mean_delta_pp,3)} | "
                             f"{fmt(b.get('std'))} | {fmt(s.get('std'))} | {fmt(std_delta_pct,2)}% |")
        lines += ["", "### Interpretation limits", ""]
        lines.extend(f"- {item}" for item in x["limits"])
    lines += ["", "## Decision rule", "",
              "Do not remove genuine market shocks because they are statistically influential. If the stress screens barely move distribution summaries, matched-interval dependence and forward-label statistics, the continuous series can be retained for exploratory macro EDA with an explicit vendor-roll caveat. If sensitivity is material, quarantine only the affected interval class for the affected analysis, not the entire instrument, and keep both base/stress results visible. Neither outcome validates the Yahoo series for actual futures P&L; that still requires dated-contract identity, expiry/roll construction and execution-cost treatment.", "",
              "## Important distinction", "",
              "This report does not determine whether Yahoo's BZ=F/GC=F/HG=F series is front-month, volume-selected or back-adjusted. It is an impact test under transparent exclusion scenarios, not a reconstruction of the continuous contract methodology.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Quantify commodity continuous-futures roll/outlier sensitivity without modifying source data.")
    parser.add_argument("--processed-db", default=str(PROCESSED_DEFAULT))
    parser.add_argument("--panel-db", default=str(PANEL_DEFAULT))
    parser.add_argument("--report", default=str(REPORT_DEFAULT))
    parser.add_argument("--json-output", default=str(JSON_DEFAULT))
    args = parser.parse_args()
    result = run(Path(args.processed_db), Path(args.panel_db))
    report_path, json_path = Path(args.report), Path(args.json_output)
    if not report_path.is_absolute():
        report_path = ROOT / report_path
    if not json_path.is_absolute():
        json_path = ROOT / json_path
    report_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(markdown_report(result), encoding="utf-8")
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("COMMODITY ROLL SENSITIVITY COMPLETE")
    print(json.dumps({
        "report": str(report_path), "machine_output": str(json_path), "read_only": True,
        "instruments": {
            iid: {
                "return_intervals": x["return_intervals"],
                "month_boundary_intervals": x["month_boundary_intervals"],
                "robust_8sigma_intervals": x["robust_8sigma_intervals"],
            } for iid, x in result["instruments"].items()
        }
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
