from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .h1_pooled_rs import (
    BOOTSTRAP_BLOCK, BOOTSTRAP_REPETITIONS, MIN_INFERENTIAL_DATES,
    _feature_and_target, _markdown_table, block_bootstrap_mean,
)
from .volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, load_processed, load_decision_dates

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h1_intra_class_rs"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h1_intra_class_rs_report.md"
LOOKBACK = 20
HORIZON = 20
PIT_MAX_AGE_DAYS = 3
SEED_BASE = 20261228

# Fixed classes. RGBI and CNY/RUB are deliberately grouped as a two-name
# heterogeneous "rates_fx" comparison so both can produce a relative choice.
CLASSES = {
    "equities": ("IMOEX", "NASDAQ100_INDEX", "SP500_INDEX"),
    "crypto": ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
    "commodities": ("COPPER_FUT_YAHOO", "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO"),
    "rates_fx": ("RGBI", "CNYRUB_TOM"),
}


def holm(p_values: list[float], family_size: int) -> list[float]:
    values = np.asarray(p_values, dtype=float)
    adjusted = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    order = valid[np.argsort(values[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size - rank) * values[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def evaluate_intra_class(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Select one RS20 leader per frozen class/date; abstain on top-score ties."""
    rows = []
    selections = []
    for date, cross in panel.groupby("decision_date", sort=True):
        indexed = cross.set_index("instrument_id")
        for class_name, members in CLASSES.items():
            group = indexed.reindex(members)
            ok = (
                group["feature_eligible"].fillna(False).to_numpy(dtype=bool)
                & np.isfinite(group["rs20"].to_numpy(dtype=float))
                & np.isfinite(group["future_return_h20"].to_numpy(dtype=float))
            )
            if not ok.all():
                rows.append({
                    "decision_date": pd.Timestamp(date), "class_name": class_name,
                    "class_size": len(members), "status": "INCOMPLETE_CLASS_CROSS_SECTION",
                    "selection_tie": False, "selected_instrument": None,
                    "selected_future_return": np.nan, "class_mean_future_return": np.nan,
                    "top1_excess_vs_class_mean": np.nan, "top1_hit_rate": np.nan,
                    "future_top_tie": False,
                })
                continue
            scores = group["rs20"].to_numpy(dtype=float)
            future = group["future_return_h20"].to_numpy(dtype=float)
            top_score = np.max(scores)
            winners = np.flatnonzero(np.isclose(scores, top_score, rtol=1e-12, atol=1e-14))
            score_tie = len(winners) != 1
            if score_tie:
                selected_idx = None
                selected_ret = np.nan
                excess = np.nan
                hit = np.nan
            else:
                selected_idx = int(winners[0])
                selected_ret = float(future[selected_idx])
                excess = selected_ret - float(np.mean(future))
                future_top = np.flatnonzero(np.isclose(
                    future, np.max(future), rtol=1e-12, atol=1e-14
                ))
                hit = float(1.0 / len(future_top)) if selected_idx in future_top else 0.0
            selected_id = members[selected_idx] if selected_idx is not None else None
            rows.append({
                "decision_date": pd.Timestamp(date), "class_name": class_name,
                "class_size": len(members), "status": "OK",
                "selection_tie": bool(score_tie), "selected_instrument": selected_id,
                "selected_future_return": selected_ret,
                "class_mean_future_return": float(np.mean(future)),
                "top1_excess_vs_class_mean": excess, "top1_hit_rate": hit,
                "future_top_tie": bool(len(np.flatnonzero(np.isclose(
                    future, np.max(future), rtol=1e-12, atol=1e-14
                ))) > 1),
            })
            if selected_id is not None:
                selections.append({
                    "decision_date": pd.Timestamp(date), "class_name": class_name,
                    "instrument_id": selected_id, "rs20": float(scores[selected_idx]),
                    "selected_future_return": selected_ret, "class_mean_future_return": float(np.mean(future)),
                    "top1_excess_vs_class_mean": excess, "top1_hit_rate": hit,
                })
    daily = pd.DataFrame(rows)
    selected = pd.DataFrame(selections)
    if daily.empty:
        raise RuntimeError("No class/date evaluations were produced")
    return daily, selected


def inference_table(daily: pd.DataFrame, timeline: pd.DatetimeIndex,
                   repetitions: int = BOOTSTRAP_REPETITIONS) -> pd.DataFrame:
    rows = []
    for class_name in CLASSES:
        subset = daily.loc[daily.class_name.eq(class_name)]
        indexed = subset.set_index("decision_date")["top1_excess_vs_class_mean"]
        values = np.full(len(timeline), np.nan)
        pos = timeline.get_indexer(indexed.index)
        valid = pos >= 0
        values[pos[valid]] = indexed.to_numpy(dtype=float)[valid]
        result = block_bootstrap_mean(
            values, repetitions=repetitions, block=BOOTSTRAP_BLOCK,
            seed=SEED_BASE + list(CLASSES).index(class_name),
        )
        rows.append({"class_name": class_name, "metric": "Top1 excess vs class mean",
                     **result, "minimum_coverage_pass": result["n"] >= MIN_INFERENTIAL_DATES})
    out = pd.DataFrame(rows)
    out["holm_p_family4"] = holm(out.p_one_sided.tolist(), family_size=4)
    out["gate_pass"] = (
        out.minimum_coverage_pass & out["mean"].gt(0) & out.ci95_low.gt(0)
        & out.holm_p_family4.lt(0.05)
    )
    # Equal-weight class aggregation per decision date; avoids letting the
    # three-member classes dominate the two-member classes.
    pooled = daily.pivot(index="decision_date", columns="class_name",
                         values="top1_excess_vs_class_mean")
    pooled["equal_weight_class_mean_excess"] = pooled.mean(axis=1, skipna=True)
    values = np.full(len(timeline), np.nan)
    indexed = pooled["equal_weight_class_mean_excess"]
    pos = timeline.get_indexer(indexed.index)
    valid = pos >= 0
    values[pos[valid]] = indexed.to_numpy(dtype=float)[valid]
    result = block_bootstrap_mean(values, repetitions=repetitions,
                                  block=BOOTSTRAP_BLOCK, seed=SEED_BASE + 100)
    pooled_row = {
        "class_name": "equal_weight_classes", "metric": "Date-level equal-weight mean class excess",
        **result, "minimum_coverage_pass": result["n"] >= MIN_INFERENTIAL_DATES,
        "holm_p_family4": np.nan,
        "gate_pass": bool(result["n"] >= MIN_INFERENTIAL_DATES and result["mean"] > 0
                          and result["ci95_low"] > 0),
    }
    return pd.concat([out, pd.DataFrame([pooled_row])], ignore_index=True)


def annual_summary(daily: pd.DataFrame) -> pd.DataFrame:
    valid = daily.loc[daily.status.eq("OK")].copy()
    if valid.empty:
        return pd.DataFrame()
    valid["year"] = valid.decision_date.dt.year
    return valid.groupby(["class_name", "year"], as_index=False).agg(
        eligible_dates=("status", "size"),
        selected_excess_mean=("top1_excess_vs_class_mean", "mean"),
        hit_rate=("top1_hit_rate", "mean"),
        selection_tie_rate=("selection_tie", "mean"),
    )


def render_report(daily: pd.DataFrame, selected: pd.DataFrame, annual: pd.DataFrame,
                  inference: pd.DataFrame, metadata: dict, repetitions: int) -> str:
    class_summary = daily.groupby("class_name", as_index=False).agg(
        evaluated_dates=("status", "size"),
        complete_dates=("status", lambda x: int((x == "OK").sum())),
        selection_tie_rate=("selection_tie", "mean"),
        mean_top1_excess=("top1_excess_vs_class_mean", "mean"),
        mean_top1_hit_rate=("top1_hit_rate", "mean"),
    )
    lines = [
        "# H1 Intra-class Relative Strength — H20",
        "",
        f"**Run timestamp UTC:** {metadata['run_timestamp_utc']}",
        f"**Inference status:** {'FULL_FROZEN_INFERENCE' if repetitions == BOOTSTRAP_REPETITIONS else 'SMOKE_NON_INFERENTIAL'}",
        "",
        "## Frozen design",
        "",
        "- Lookback RS20: sum of the previous 20 usable log returns, strictly prior to decision timestamp.",
        "- Forecast horizon H20 only; H5 was deliberately not added after pooled ML challengers failed.",
        "- Select exactly one highest-RS20 instrument within each fixed class per eligible date.",
        "- Classes: equities (IMOEX/Nasdaq100/S&P500), crypto (BTC/ETH), commodities (Copper/Brent/Gold), rates_fx (RGBI/CNYRUB).",
        "- RGBI and CNY/RUB are combined solely to create a two-member relative-choice group; this is heterogeneous and exploratory, not a claim they are economically equivalent.",
        "- Require complete class cross-section and valid H20 canonical forward targets. No partial group, ticker-order tie-break, forward fill or synthetic returns.",
        "- If the highest RS20 score is tied, abstain for that class/date and exclude it from selected-winner inference.",
        "- Primary metric: selected instrument H20 cumulative log return minus equal-weight class mean H20 cumulative log return.",
        "- Secondary diagnostic: top-1 hit rate; future ties share credit fractionally. Annual/class diagnostics are descriptive.",
        "- Inference: circular moving-block bootstrap over full canonical decision calendar, 40 calendar-day blocks, 9,999 repetitions; four-class confirmatory family with Holm FWER.",
        "- Minimum inferential coverage: 800 eligible class-date observations per class. Equal-weight pooled class aggregate is descriptive confirmatory support, not a fifth Holm test.",
        "",
        "## Coverage and class diagnostics",
        "",
        _markdown_table(class_summary),
        "",
        "## Class-level inference",
        "",
        _markdown_table(inference[["class_name", "n", "mean", "ci95_low", "ci95_high",
                                  "p_one_sided", "holm_p_family4", "minimum_coverage_pass", "gate_pass"]]),
        "",
        "## Annual diagnostics",
        "",
        _markdown_table(annual),
        "",
        "## Interpretation boundary",
        "",
        "This is a historical forward-origin ranking-rule test, not an untouched holdout, portfolio backtest or executable P&L. Four class-specific confirmatory tests are Holm-adjusted. The rates_fx class is deliberately heterogeneous and its result must not be generalized to a natural asset class. Crypto has only two instruments; its pairwise choice is intrinsically narrow. Vendor continuous assumptions remain for Brent/Copper/Gold.",
        "",
        "No Sharpe, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.",
        "",
        "## Output files",
        "",
        "- class_date_metrics.csv",
        "- selected_top1.csv",
        "- annual_metrics.csv",
        "- inference.csv",
        "- run_metadata.json",
        "",
        "Commit presence does not imply local tests or SQLite execution have run.",
        "",
    ]
    return "\n".join(lines)


def run(input_db: Path = DEFAULT_DB, decision_panel_db: Path = DEFAULT_DECISION_DB,
        output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
        repetitions: int = BOOTSTRAP_REPETITIONS) -> dict:
    if repetitions < 100:
        raise ValueError("Use at least 100 bootstrap repetitions, even for smoke/debug")
    started = time.time()
    processed_meta, series, _ = load_processed(input_db)
    dates = load_decision_dates(decision_panel_db, processed_meta)
    panel = _feature_and_target(series, dates, decision_panel_db)
    panel = panel.loc[panel.feature_eligible].copy()
    daily, selected = evaluate_intra_class(panel)
    timeline = pd.DatetimeIndex(pd.to_datetime(dates))
    inference = inference_table(daily, timeline, repetitions=repetitions)
    annual = annual_summary(daily)
    metadata = {
        "experiment": "H1 intra-class simple RS20 top1",
        "processing_version": processed_meta.get("processing_version"),
        "source_inventory_fingerprint": processed_meta.get("source_inventory_fingerprint"),
        "decision_calendar_n": int(len(dates)), "panel_rows": int(len(panel)),
        "lookback": LOOKBACK, "horizon": HORIZON, "classes": CLASSES,
        "bootstrap_block_calendar_days": BOOTSTRAP_BLOCK,
        "bootstrap_repetitions": repetitions, "seed_base": SEED_BASE,
        "confirmatory_family_size": 4, "minimum_inferential_dates": MIN_INFERENTIAL_DATES,
        "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "runtime_seconds": round(time.time() - started, 3),
        "inference_status": "FULL_FROZEN_INFERENCE" if repetitions == BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    daily.to_csv(output_dir / "class_date_metrics.csv", index=False)
    selected.to_csv(output_dir / "selected_top1.csv", index=False)
    annual.to_csv(output_dir / "annual_metrics.csv", index=False)
    inference.to_csv(output_dir / "inference.csv", index=False)
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(daily, selected, annual, inference, metadata, repetitions), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="H1 intra-class simple RS20 top-1 H20")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    metadata = run(args.input_db, args.decision_panel_db, args.output_dir, args.report,
                   args.bootstrap_repetitions)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
