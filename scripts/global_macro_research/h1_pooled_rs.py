from __future__ import annotations

import argparse
import json
import sqlite3
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .volatility.data import (
    ASSETS, ASSET_IDS, DEFAULT_DB, DEFAULT_DECISION_DB,
    load_processed, load_decision_dates,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h1_pooled_rs"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h1_pooled_rs_report.md"
HORIZONS = (5, 20)
LOOKBACKS = (20, 60)
PRIMARY_LOOKBACK = 20
PIT_MAX_AGE_DAYS = 3
MIN_CROSS_SECTION = 10
MIN_INFERENTIAL_DATES = 800
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_REPETITIONS = 9999
BOOTSTRAP_SEED = 20261214
PRIMARY_FAMILY_SIZE = 6


def holm(p_values: list[float], family_size: int = PRIMARY_FAMILY_SIZE) -> list[float]:
    values = np.asarray(p_values, dtype=float)
    adjusted = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    order = valid[np.argsort(values[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size - rank) * values[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def circular_block_indices(n: int, repetitions: int, block: int,
                           rng: np.random.Generator) -> np.ndarray:
    if n < 1 or block < 1 or repetitions < 1:
        raise ValueError("n, repetitions and block must be positive")
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(repetitions, n_blocks))
    offsets = np.arange(block)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(
        repetitions, -1
    )[:, :n]


def block_bootstrap_mean(values: np.ndarray, repetitions: int = BOOTSTRAP_REPETITIONS,
                         block: int = BOOTSTRAP_BLOCK,
                         seed: int = BOOTSTRAP_SEED) -> dict:
    """Circular MBB over the full decision calendar; NaN positions remain in place."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1:
        raise ValueError("values must be one-dimensional")
    n_timeline = len(x)
    n_valid = int(np.isfinite(x).sum())
    observed = float(np.nanmean(x)) if n_valid else np.nan
    empty = {
        "n": n_valid, "timeline_n": n_timeline, "mean": observed,
        "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan,
        "valid_reps": 0, "bootstrap_effective_n_p10": np.nan,
        "bootstrap_effective_n_median": np.nan,
    }
    if n_timeline < 2 * block or n_valid < 2 or not np.isfinite(observed):
        return empty

    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan)
    effective = np.zeros(repetitions, dtype=int)
    for start in range(0, repetitions, 128):
        count = min(128, repetitions - start)
        indices = circular_block_indices(n_timeline, count, block, rng)
        sample = x[indices]
        counts = np.isfinite(sample).sum(axis=1)
        sums = np.nansum(sample, axis=1)
        boot[start:start + count] = np.divide(
            sums, counts, out=np.full(count, np.nan), where=counts > 0
        )
        effective[start:start + count] = counts
    valid = boot[np.isfinite(boot)]
    if not len(valid):
        return empty
    # One-sided test of H1: E(metric) > 0, using the bootstrap distribution
    # recentered at the observed estimate to impose the null boundary at zero.
    centered = valid - observed
    p_value = (np.count_nonzero(centered >= observed) + 1) / (len(valid) + 1)
    low, high = np.quantile(valid, [0.025, 0.975])
    return {
        "n": n_valid, "timeline_n": n_timeline, "mean": observed,
        "ci95_low": float(low), "ci95_high": float(high),
        "p_one_sided": float(p_value), "valid_reps": int(len(valid)),
        "bootstrap_effective_n_p10": float(np.quantile(effective, .10)),
        "bootstrap_effective_n_median": float(np.median(effective)),
    }


def _feature_and_target(series, decision_dates: np.ndarray,
                        decision_panel_db: Path) -> pd.DataFrame:
    """Build strict-prior pooled RS features and forward cumulative log-return labels."""
    if not decision_panel_db.exists():
        raise FileNotFoundError(f"Decision panel SQLite not found: {decision_panel_db}")
    conn = sqlite3.connect(decision_panel_db.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        pit_rows = conn.execute(
            """SELECT decision_date, instrument_id, feature_status,
                      source_observation_date, feature_age_days, pit_eligibility
               FROM features
               WHERE instrument_id IN (%s)
               ORDER BY decision_date, instrument_id""" %
            ",".join("?" for _ in ASSET_IDS), ASSET_IDS
        ).fetchall()
        target_rows = conn.execute(
            """SELECT decision_date, instrument_id, horizon_observations,
                      target_status, target_start_close_date, target_end_close_date,
                      target_return
               FROM forward_targets
               WHERE instrument_id IN (%s) AND horizon_observations IN (5, 20)
               ORDER BY decision_date, instrument_id, horizon_observations""" %
            ",".join("?" for _ in ASSET_IDS), ASSET_IDS
        ).fetchall()
        panel_metadata = dict(conn.execute("SELECT key, value FROM metadata"))
    finally:
        conn.close()
    pit = {
        (str(row["decision_date"]), row["instrument_id"]): dict(row)
        for row in pit_rows
    }
    targets = {
        (str(row["decision_date"]), row["instrument_id"], int(row["horizon_observations"])): dict(row)
        for row in target_rows
    }

    records = []
    for iid in ASSET_IDS:
        s = series[iid]
        for raw_date in decision_dates:
            decision = np.datetime64(raw_date, "D")
            day = str(decision)
            prior = int(np.searchsorted(s.dates, decision, side="left") - 1)
            p = pit.get((day, iid), {})
            source_date = str(s.dates[prior]) if prior >= 0 else None
            age = int((decision - s.dates[prior]).astype("timedelta64[D]").astype(int)) if prior >= 0 else None
            panel_source = p.get("source_observation_date")
            if panel_source is not None and str(panel_source)[:10] != source_date:
                raise RuntimeError(
                    f"PIT source mismatch for {iid} on {day}: "
                    f"series={source_date}, panel={panel_source}"
                )
            feature_ok = (
                prior >= 0
                and p.get("feature_status") in {"FRESH_PREVIOUS_CALENDAR_DAY", "STALE_ASOF"}
                and age is not None and age <= PIT_MAX_AGE_DAYS
                and p.get("feature_age_days") is not None
                and int(p["feature_age_days"]) == age
            )
            row = {
                "decision_date": pd.Timestamp(decision),
                "instrument_id": iid,
                "asset_label": next(k for k, v in ASSETS.items() if v == iid),
                "source_close_date": pd.Timestamp(source_date) if source_date else pd.NaT,
                "feature_age_days": age if age is not None else np.nan,
                "pit_eligibility": p.get("pit_eligibility"),
                "feature_status": p.get("feature_status", "NO_PIT_ROW"),
                "feature_eligible": bool(feature_ok),
                "feature_exclusion_reason": "",
                "rs20": np.nan,
                "rs60": np.nan,
                "target_status_h5": "NO_CANONICAL_TARGET_ROW",
                "target_status_h20": "NO_CANONICAL_TARGET_ROW",
                "target_start_close_date_h5": pd.NaT,
                "target_start_close_date_h20": pd.NaT,
                "target_end_close_date_h5": pd.NaT,
                "target_end_close_date_h20": pd.NaT,
                "future_return_h5": np.nan,
                "future_return_h20": np.nan,
            }
            if not feature_ok:
                row["feature_exclusion_reason"] = (
                    "NO_PRIOR_OR_PIT_ROW" if prior < 0 or not p else
                    "PIT_STATUS_OR_AGE_OVER_3_DAYS"
                )
            else:
                for lookback in LOOKBACKS:
                    start = prior - lookback + 1
                    window = s.returns[start:prior + 1] if start >= 1 else np.asarray([])
                    if len(window) == lookback and np.isfinite(window).all():
                        row[f"rs{lookback}"] = float(np.sum(window))
                    else:
                        row[f"feature_exclusion_reason"] = f"INSUFFICIENT_OR_BROKEN_RS{lookback}"
                row["feature_eligible"] = bool(np.isfinite(row["rs20"]))
            if prior >= 0:
                for horizon in HORIZONS:
                    target = targets.get((day, iid, horizon))
                    if target is None:
                        continue
                    row[f"target_status_h{horizon}"] = target["target_status"]
                    row[f"target_start_close_date_h{horizon}"] = (
                        pd.Timestamp(target["target_start_close_date"])
                        if target["target_start_close_date"] else pd.NaT
                    )
                    row[f"target_end_close_date_h{horizon}"] = (
                        pd.Timestamp(target["target_end_close_date"])
                        if target["target_end_close_date"] else pd.NaT
                    )
                    if target["target_start_close_date"] and str(target["target_start_close_date"])[:10] != source_date:
                        raise RuntimeError(
                            f"Canonical target anchor mismatch for {iid} on {day}, H{horizon}: "
                            f"feature source={source_date}, target anchor={target['target_start_close_date']}"
                        )
                    target_value = target["target_return"]
                    if (target["target_status"] in {"OK", "VENDOR_CONTINUOUS_ASSUMPTION"}
                            and target_value is not None and float(target_value) > -1.0):
                        # Canonical panel stores simple close-to-close return; convert
                        # to cumulative log return for consistency with the RS hypothesis.
                        row[f"future_return_h{horizon}"] = float(np.log1p(float(target_value)))
            records.append(row)

    panel = pd.DataFrame.from_records(records)
    if panel.empty:
        raise RuntimeError("Pooled RS feature/target panel is empty")
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    panel.attrs["decision_panel_metadata"] = panel_metadata
    return panel.sort_values(["decision_date", "instrument_id"]).reset_index(drop=True)


def evaluate_dates(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate only full ten-name cross-sections; no ticker-order tie breaking."""
    daily_rows = []
    date_rows = []
    grouped = {d: g.set_index("instrument_id") for d, g in panel.groupby("decision_date")}
    dates = sorted(grouped)
    for date in dates:
        group = grouped[date].reindex(ASSET_IDS)
        feature_ok = group["feature_eligible"].fillna(False).to_numpy(dtype=bool)
        if int(feature_ok.sum()) != MIN_CROSS_SECTION:
            continue
        base = {
            "decision_date": pd.Timestamp(date),
            "eligible_instruments": int(feature_ok.sum()),
            "feature_coverage": float(feature_ok.mean()),
            "rs20_cutoff_tie": False,
        }
        rs20 = group["rs20"].to_numpy(dtype=float)
        rs60 = group["rs60"].to_numpy(dtype=float)
        future20 = group["future_return_h20"].to_numpy(dtype=float)
        for horizon in HORIZONS:
            actual = group[f"future_return_h{horizon}"].to_numpy(dtype=float)
            if not np.isfinite(actual).all():
                date_rows.append({
                    **base, "horizon": horizon, "target_coverage": int(np.isfinite(actual).sum()),
                    "status": "INCOMPLETE_TARGET_CROSS_SECTION",
                })
                continue
            if not np.isfinite(rs20).all():
                date_rows.append({
                    **base, "horizon": horizon, "target_coverage": 10,
                    "status": "INCOMPLETE_RS20_CROSS_SECTION",
                })
                continue
            rank_ic = float(spearmanr(rs20, actual).statistic)
            order = np.argsort(-rs20, kind="mergesort")
            rs_cut_tie = bool(np.isclose(rs20[order[4]], rs20[order[5]], rtol=1e-12, atol=1e-14))
            future_order = np.argsort(-actual, kind="mergesort")
            future_cut_tie = bool(np.isclose(actual[future_order[4]], actual[future_order[5]], rtol=1e-12, atol=1e-14))
            row = {
                **base, "horizon": horizon, "target_coverage": 10,
                "status": "OK",
                "rank_ic_rs20": rank_ic,
                "rs20_top5_all_spread": np.nan,
                "rs20_top5_bottom5_spread": np.nan,
                "rs20_top5_mean_future_return": np.nan,
                "all10_mean_future_return": float(np.mean(actual)),
                "bottom5_mean_future_return": np.nan,
                "top5_hit_rate": np.nan,
                "rs20_cutoff_tie": rs_cut_tie,
                "future_top_half_cutoff_tie": future_cut_tie,
            }
            if not rs_cut_tie:
                top = order[:5]
                bottom = order[5:]
                top_mean = float(np.mean(actual[top]))
                all_mean = float(np.mean(actual))
                bottom_mean = float(np.mean(actual[bottom]))
                row.update({
                    "rs20_top5_mean_future_return": top_mean,
                    "rs20_top5_all_spread": top_mean - all_mean,
                    "rs20_top5_bottom5_spread": top_mean - bottom_mean,
                    "bottom5_mean_future_return": bottom_mean,
                })
                if not future_cut_tie:
                    future_top = set(future_order[:5])
                    row["top5_hit_rate"] = len(set(top) & future_top) / 5.0
            row["rank_ic_rs60"] = (
                float(spearmanr(rs60, actual).statistic) if np.isfinite(rs60).all() else np.nan
            )
            daily_rows.append(row)
            date_rows.append({
                **base, "horizon": horizon, "target_coverage": 10,
                "status": "OK",
            })
    daily = pd.DataFrame(daily_rows)
    coverage = pd.DataFrame(date_rows)
    if daily.empty:
        raise RuntimeError("No complete ten-instrument dates with valid H1 targets were found")
    return daily, coverage


def inference_table(daily: pd.DataFrame, timeline: pd.DatetimeIndex,
                    repetitions: int = BOOTSTRAP_REPETITIONS) -> pd.DataFrame:
    rows = []
    specs = (
        ("rank_ic_rs20", "Rank IC RS20"),
        ("rs20_top5_all_spread", "Top5 minus All10"),
        ("rs20_top5_bottom5_spread", "Top5 minus Bottom5"),
    )
    for horizon in HORIZONS:
        subset = daily.loc[daily.horizon.eq(horizon)]
        for metric, label in specs:
            values = np.full(len(timeline), np.nan, dtype=float)
            indexed = subset.set_index("decision_date")[metric]
            positions = timeline.get_indexer(indexed.index)
            valid = positions >= 0
            values[positions[valid]] = indexed.to_numpy(dtype=float)[valid]
            result = block_bootstrap_mean(
                values, repetitions=repetitions, block=BOOTSTRAP_BLOCK,
                seed=BOOTSTRAP_SEED + horizon * 100 + len(rows),
            )
            rows.append({
                "lookback": PRIMARY_LOOKBACK, "horizon": horizon,
                "metric": metric, "metric_label": label, **result,
                "inference_eligible": result["n"] >= MIN_INFERENTIAL_DATES,
            })
    out = pd.DataFrame(rows)
    out["holm_p_family6"] = holm(out.p_one_sided.tolist(), PRIMARY_FAMILY_SIZE)
    out["gate_pass"] = (
        out.inference_eligible
        & out["mean"].gt(0)
        & out.ci95_low.gt(0)
        & out.holm_p_family6.lt(0.05)
    )
    return out


def annual_summary(daily: pd.DataFrame) -> pd.DataFrame:
    if daily.empty:
        return pd.DataFrame()
    rows = []
    metrics = ("rank_ic_rs20", "rs20_top5_all_spread",
               "rs20_top5_bottom5_spread", "top5_hit_rate")
    for (horizon, year), group in daily.assign(
        year=daily.decision_date.dt.year
    ).groupby(["horizon", "year"], sort=True):
        row = {"horizon": int(horizon), "year": int(year), "n_dates": int(len(group))}
        for metric in metrics:
            vals = group[metric].dropna().to_numpy(dtype=float)
            row[f"mean_{metric}"] = float(np.mean(vals)) if len(vals) else np.nan
            row[f"positive_fraction_{metric}"] = float(np.mean(vals > 0)) if len(vals) else np.nan
            row[f"n_{metric}"] = int(len(vals))
        rows.append(row)
    return pd.DataFrame(rows)


def _markdown_table(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    table = frame if columns is None else frame[columns]
    if table.empty:
        return "_No rows._"
    headers = [str(column) for column in table.columns]
    def cell(value):
        if pd.isna(value):
            return ""
        if isinstance(value, (float, np.floating)):
            return f"{float(value):.6g}"
        return str(value).replace("|", "\\|").replace("\n", " ")
    rows = [[cell(value) for value in row] for row in table.itertuples(index=False, name=None)]
    widths = [max(len(headers[i]), *(len(row[i]) for row in rows)) for i in range(len(headers))]
    header = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    rule = "| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |"
    body = ["| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |" for row in rows]
    return "\n".join([header, rule, *body])


def render_report(panel: pd.DataFrame, daily: pd.DataFrame, coverage: pd.DataFrame,
                  annual: pd.DataFrame, inference: pd.DataFrame,
                  metadata: dict, repetitions: int) -> str:
    exclusion_counts = (
        panel.loc[~panel.feature_eligible, "feature_exclusion_reason"]
        .replace("", "UNSPECIFIED").value_counts().rename_axis("reason")
        .reset_index(name="rows")
    )
    tie_counts = daily.groupby("horizon").agg(
        rs20_cutoff_tie_dates=("rs20_cutoff_tie", "sum"),
        future_top_half_cutoff_tie_dates=("future_top_half_cutoff_tie", "sum"),
    ).reset_index()
    lines = [
        "# H1 pooled simple Relative Strength — historical forward ranking evaluation",
        "",
        f"**Run timestamp (UTC):** {metadata['run_timestamp_utc']}",
        f"**Status:** {'FULL FROZEN INFERENCE' if repetitions == BOOTSTRAP_REPETITIONS else 'SMOKE / NON-INFERENTIAL'}",
        "",
        "## Frozen specification",
        "",
        "- Fixed ten-instrument inter-class pool: " + ", ".join(ASSETS.keys()) + ".",
        "- Primary score: cumulative trailing 20 usable log returns (RS20); RS60 is secondary descriptive only.",
        "- Targets: future cumulative log returns H5 primary and H20 secondary, under the canonical usable-observation convention.",
        f"- PIT rule: latest strictly prior usable close, source age <= {PIT_MAX_AGE_DAYS} calendar days; complete ten-name cross-section required.",
        "- Each decision date is evaluated only if all ten assets have valid RS20 features and all ten forward targets for the horizon.",
        "- Top-5 is selected by descending RS20; exact cutoff ties are excluded from Top5 spread inference, never broken by ticker order.",
        "- Rank IC uses per-date Spearman; date-level metrics are equally weighted over the complete ordered decision calendar.",
        f"- Inference: circular moving-block bootstrap, block={BOOTSTRAP_BLOCK}, repetitions={repetitions}, seed base={BOOTSTRAP_SEED}; missing dates remain missing.",
        "- Confirmatory family: RS20 × (Rank IC, Top5-All, Top5-Bottom5) × (H5, H20), Holm FWER family size 6; one-sided positive-effect tests.",
        f"- Minimum inferential coverage: {MIN_INFERENTIAL_DATES} eligible dates per metric/horizon.",
        "- RS60, Hit Rate, annual breakdown and coverage diagnostics are secondary/descriptive and cannot rescue a failed RS20 gate.",
        "",
        "## Important interpretation boundary",
        "",
        "This is a deterministic ranking-rule test, not a fitted model test. No train/test fitting split is required: every score is computed strictly from information available before its decision timestamp, and the rule was frozen before the local confirmatory run. This is a historical forward-origin test, not an untouched holdout sample: every feature precedes its own label, but the hypothesis was selected during the broader research process. Chronological date-level inference accounts for serial dependence and overlapping forward labels. Holm correction covers only this registered six-test family, not all prior research hypotheses. The results are not a portfolio backtest and do not establish executable P&L.",
        "",
        "No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.",
        "",
        "## Coverage",
        "",
        f"- Decision dates in canonical calendar: {metadata['decision_calendar_n']:,}",
        f"- Panel rows: {len(panel):,}",
        f"- Dates with complete ten-name RS20 features: {metadata['full_feature_dates']:,}",
        "",
        "### Complete target dates by horizon",
        "",
        _markdown_table(coverage.groupby(["horizon", "status"]).size().rename("dates").reset_index()),
        "",
        "### Feature exclusions",
        "",
        _markdown_table(exclusion_counts),
        "",
        "### Tie diagnostics",
        "",
        _markdown_table(tie_counts),
        "",
        "### Exclusions and data assumptions",
        "",
        f"- Maximum feature age: {PIT_MAX_AGE_DAYS} calendar days.",
        "- All ten instruments must be present. No partial-pool Top-5 comparisons are used.",
        "- Brent, Copper and Gold targets retain the existing vendor-continuous-series assumption; this is not verified same-contract futures P&L.",
        "- No forward-fill, synthetic bars, zero-return imputation or ticker-order tie-break.",
        "",
        "## Confirmatory inference",
        "",
        _markdown_table(inference[[
            "horizon", "metric_label", "n", "mean", "ci95_low", "ci95_high",
            "p_one_sided", "holm_p_family6", "gate_pass"
        ]]),
        "",
        "Gate pass requires all of: at least the frozen minimum date count, positive mean, lower 95% CI above zero, and Holm-adjusted one-sided p < .05. This is a deliberately strict statistical gate; practical effect size and temporal stability are assessed separately and are not inferred from significance alone.",
        "",
        "## Annual diagnostics",
        "",
        _markdown_table(annual) if not annual.empty else "No annual rows.",
        "",
        "## Secondary diagnostics",
        "",
        f"- Mean RS60 Rank IC H5: {daily.loc[daily.horizon.eq(5), 'rank_ic_rs60'].mean():.6g}",
        f"- Mean RS60 Rank IC H20: {daily.loc[daily.horizon.eq(20), 'rank_ic_rs60'].mean():.6g}",
        f"- Mean Top-5 hit rate H5: {daily.loc[daily.horizon.eq(5), 'top5_hit_rate'].mean():.6g}",
        f"- Mean Top-5 hit rate H20: {daily.loc[daily.horizon.eq(20), 'top5_hit_rate'].mean():.6g}",
        "",
        "## Files",
        "",
        "- feature_target_panel.csv",
        "- daily_metrics.csv",
        "- date_coverage.csv",
        "- annual_metrics.csv",
        "- inference.csv",
        "- run_metadata.json",
        "",
        "## Runtime provenance",
        "",
        "The script writes local outputs only. Committing this implementation does not imply that local unit tests or the SQLite experiment have run. The report is generated by the user's local execution.",
        "",
    ]
    return "\n".join(lines)


def run(input_db: Path = DEFAULT_DB, decision_panel_db: Path = DEFAULT_DECISION_DB,
        output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
        repetitions: int = BOOTSTRAP_REPETITIONS) -> dict:
    if repetitions < 100:
        raise ValueError("Use at least 100 bootstrap repetitions, even for a smoke run")
    started = time.time()
    processed_meta, series, _ = load_processed(input_db)
    decision_dates = load_decision_dates(decision_panel_db, processed_meta)
    panel = _feature_and_target(series, decision_dates, decision_panel_db)
    daily, coverage = evaluate_dates(panel)
    timeline = pd.DatetimeIndex(pd.to_datetime(decision_dates))
    inference = inference_table(daily, timeline, repetitions=repetitions)
    annual = annual_summary(daily)
    full_feature_dates = int(
        panel.loc[panel.feature_eligible].groupby("decision_date").instrument_id.nunique()
        .eq(MIN_CROSS_SECTION).sum()
    )
    metadata = {
        "experiment": "H1 pooled simple RS",
        "processing_version": processed_meta.get("processing_version"),
        "source_inventory_fingerprint": processed_meta.get("source_inventory_fingerprint"),
        "decision_calendar_n": int(len(decision_dates)),
        "panel_rows": int(len(panel)),
        "full_feature_dates": full_feature_dates,
        "complete_h5_dates": int(daily.loc[daily.horizon.eq(5)].decision_date.nunique()),
        "complete_h20_dates": int(daily.loc[daily.horizon.eq(20)].decision_date.nunique()),
        "pit_max_age_days": PIT_MAX_AGE_DAYS,
        "min_cross_section": MIN_CROSS_SECTION,
        "min_inferential_dates": MIN_INFERENTIAL_DATES,
        "bootstrap_block": BOOTSTRAP_BLOCK,
        "bootstrap_repetitions": repetitions,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "confirmatory_family_size": PRIMARY_FAMILY_SIZE,
        "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "runtime_seconds": round(time.time() - started, 3),
        "inference_status": "FULL_FROZEN_INFERENCE" if repetitions == BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    daily.to_csv(output_dir / "daily_metrics.csv", index=False)
    coverage.to_csv(output_dir / "date_coverage.csv", index=False)
    annual.to_csv(output_dir / "annual_metrics.csv", index=False)
    inference.to_csv(output_dir / "inference.csv", index=False)
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    report = render_report(panel, daily, coverage, annual, inference, metadata, repetitions)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="H1 pooled simple RS OOS ranking evaluation")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    metadata = run(
        input_db=args.input_db, decision_panel_db=args.decision_panel_db,
        output_dir=args.output_dir, report_path=args.report,
        repetitions=args.bootstrap_repetitions,
    )
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
