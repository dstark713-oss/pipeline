from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from .coordinates import (
    BLOCKS, MACRO_FEATURES, WINDOWS, _window_change_status,
    build_raw_coordinate_panel, fit_robust_scaler, transform_block_coordinates,
)
from .data import CRYPTO_IDS, DEFAULT_DB, DEFAULT_DECISION_DB, MACRO_IDS, ROOT, TARGET_IDS, load_inputs

DEFAULT_OUTPUT = (
    ROOT / "docs" / "research" / "global_macro_trading" / "reports"
    / "h6_coverage_diagnostics"
)
ALL_BLOCKS = BLOCKS


def _first_history_ready(series, window: int) -> str | None:
    for index in range(len(series.dates)):
        _, status = _window_change_status(series, index, window)
        if status == "OK":
            return str(series.dates[index])
    return None


def _common_history_start(inputs) -> tuple[str | None, dict[str, str | None]]:
    """Return first PIT decision date strictly after all required source histories are ready."""
    ready: dict[str, str | None] = {}
    for iid in TARGET_IDS:
        ready[f"{iid}__h60"] = _first_history_ready(inputs.series[iid], 60)
    for iid in MACRO_IDS:
        ready[f"{iid}__h20"] = _first_history_ready(inputs.series[iid], 20)

    ten, five = inputs.series["US10Y"], inputs.series["US5Y"]
    common, ten_pos, five_pos = np.intersect1d(
        ten.dates, five.dates, assume_unique=True, return_indices=True
    )
    slope_ready = None
    if len(common) > 20:
        same_segments = (
            (ten.segments[ten_pos[1:]] == ten.segments[ten_pos[:-1]])
            & (five.segments[five_pos[1:]] == five.segments[five_pos[:-1]])
        )
        for end in range(20, len(common)):
            start = end - 20
            if np.all(same_segments[start:end]):
                slope_ready = str(common[end])
                break
    ready["US10Y_US5Y_SLOPE__h20"] = slope_ready

    if any(value is None for value in ready.values()):
        return None, ready
    latest_source_ready = max(value for value in ready.values() if value is not None)
    # A decision at D may only use observations dated before D. Therefore the
    # first eligible decision date must be strictly later than the latest
    # source-history-ready date, not equal to it.
    decision_dates = np.asarray(inputs.decision_dates, dtype="datetime64[D]")
    position = int(np.searchsorted(decision_dates, np.datetime64(latest_source_ready), side="right"))
    if position >= len(decision_dates):
        return None, ready
    return str(decision_dates[position]), ready


def _monthly_train_only_coverage(raw: pd.DataFrame) -> pd.DataFrame:
    """Apply a fresh expanding train-only scaler to each calendar month's rows."""
    work = raw.copy()
    work["decision_date"] = work["decision_date"].astype(str)
    months = work["decision_date"].str.slice(0, 7)
    outputs: list[pd.DataFrame] = []
    for month in sorted(months.unique()):
        test_mask = months == month
        train = work.loc[months < month]
        test = work.loc[test_mask]
        if train.empty:
            result = pd.DataFrame({
                "decision_date": test["decision_date"].to_numpy(),
                "train_rows": 0,
                "scaled_model_input_complete": False,
                "scaler_invalid_coordinate_count": len([
                    f"{iid}__h{w}" for iid in TARGET_IDS for w in WINDOWS
                ]) + len(MACRO_FEATURES),
            })
        else:
            scaler = fit_robust_scaler(train)
            transformed = transform_block_coordinates(test, scaler)
            invalid_count = sum(not valid for valid in scaler.valid.values())
            result = pd.DataFrame({
                "decision_date": test["decision_date"].to_numpy(),
                "train_rows": len(train),
                "scaled_model_input_complete": transformed["complete_model_input"].to_numpy(dtype=bool),
                "scaler_invalid_coordinate_count": invalid_count,
            })
        outputs.append(result)
    if not outputs:
        return pd.DataFrame(columns=[
            "decision_date", "train_rows", "scaled_model_input_complete",
            "scaler_invalid_coordinate_count",
        ])
    return pd.concat(outputs, ignore_index=True)


def _continuity_boundaries(inputs) -> pd.DataFrame:
    rows: list[dict] = []
    for iid, series in inputs.series.items():
        for index in range(1, len(series.dates)):
            previous_segment = int(series.segments[index - 1])
            current_segment = int(series.segments[index])
            if previous_segment == current_segment:
                continue
            previous_date = str(series.dates[index - 1])
            current_date = str(series.dates[index])
            rows.append({
                "instrument_id": iid,
                "previous_observation_date": previous_date,
                "current_observation_date": current_date,
                "previous_source_candle_time": str(series.source_times[index - 1]),
                "current_source_candle_time": str(series.source_times[index]),
                "previous_segment": previous_segment,
                "current_segment": current_segment,
                "calendar_gap_days": (
                    date.fromisoformat(current_date) - date.fromisoformat(previous_date)
                ).days,
                "previous_close": float(series.closes[index - 1]),
                "current_close": float(series.closes[index]),
            })
    return pd.DataFrame(rows)


def _unresolved_calendar_days(raw: pd.DataFrame, inputs) -> pd.DataFrame:
    rows: list[dict] = []
    for _, item in raw.iterrows():
        decision = date.fromisoformat(str(item["decision_date"]))
        for iid in TARGET_IDS + MACRO_IDS:
            source_value = item.get(f"{iid}__source_observation_date")
            freshness = item.get(f"{iid}__freshness")
            if freshness != "FRESHNESS_UNVERIFIED" or not source_value or iid in CRYPTO_IDS:
                continue
            source = date.fromisoformat(str(source_value)[:10])
            for offset in range(1, (decision - source).days):
                missing_day = (source + timedelta(days=offset)).isoformat()
                state = inputs.calendar_states.get((iid, missing_day), "NO_CALENDAR_RECORD")
                if state == "CLOSED_WEEKEND":
                    continue
                rows.append({
                    "decision_date": str(item["decision_date"]),
                    "instrument_id": iid,
                    "source_observation_date": source.isoformat(),
                    "unresolved_calendar_date": missing_day,
                    "calendar_state": state,
                    "age_days": (decision - source).days,
                })
    return pd.DataFrame(rows)


def diagnose(raw: pd.DataFrame, inputs, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    common_start, ready_dates = _common_history_start(inputs)
    if common_start is None:
        raise RuntimeError(f"Could not establish PIT common-history start: {ready_dates}")

    period = raw[raw["decision_date"] >= common_start].copy().reset_index(drop=True)
    if period.empty:
        raise RuntimeError(f"No decision dates on/after PIT common-history start {common_start}")

    date_rows: list[dict] = []
    for _, row in period.iterrows():
        item: dict[str, object] = {"decision_date": row["decision_date"]}
        for iid in TARGET_IDS + MACRO_IDS:
            item[f"{iid}__freshness"] = row[f"{iid}__freshness"]
            item[f"{iid}__source_observation_date"] = row[f"{iid}__source_observation_date"]
            item[f"{iid}__age_days"] = row[f"{iid}__age_days"]
            item[f"{iid}__continuity_segment"] = row[f"{iid}__continuity_segment"]
        for window in WINDOWS:
            block_ok = {
                block: all(np.isfinite(row.get(f"{iid}__h{window}", np.nan)) for iid in members)
                for block, members in BLOCKS.items()
            }
            missing_targets = []
            for iid in TARGET_IDS:
                status = str(row[f"{iid}__h{window}__status"])
                item[f"{iid}__h{window}__status"] = status
                if status != "OK":
                    missing_targets.append(iid)
            item[f"available_blocks_h{window}"] = sum(block_ok.values())
            item[f"missing_blocks_h{window}"] = ";".join(
                name for name, ok in block_ok.items() if not ok
            )
            item[f"missing_targets_h{window}"] = ";".join(missing_targets)
            item[f"complete_target_vector_h{window}"] = not missing_targets

        macro_missing = [name for name in MACRO_FEATURES if not np.isfinite(row.get(name, np.nan))]
        item["macro_missing_count"] = len(macro_missing)
        item["macro_missing_coordinates"] = ";".join(macro_missing)
        item["slope_status"] = row["US10Y_US5Y_SLOPE__status"]
        for iid in MACRO_IDS:
            for window in (5, 20):
                item[f"{iid}__h{window}__status"] = row[f"{iid}__h{window}__status"]
        item["complete_macro_context"] = not macro_missing
        for window in (5, 20):
            item[f"complete_input_vector_h{window}"] = (
                item[f"complete_target_vector_h{window}"] and item["complete_macro_context"]
            )
        item["complete_raw_input_all_windows"] = (
            all(item[f"complete_target_vector_h{window}"] for window in WINDOWS)
            and item["complete_macro_context"]
        )
        date_rows.append(item)

    dates = pd.DataFrame(date_rows)
    scaled = _monthly_train_only_coverage(period)
    dates = dates.merge(scaled, on="decision_date", how="left", validate="one_to_one")
    n = len(dates)

    summary_rows: list[dict] = []

    def add(metric: str, value: object, detail: str = "") -> None:
        summary_rows.append({"metric": metric, "value": value, "detail": detail})

    add("decision_dates_full_panel", len(raw), "All canonical decision dates; not the coverage denominator.")
    add("latest_source_history_ready_date", max(v for v in ready_dates.values() if v is not None),
        "Latest source observation date required to establish H60/H20 history.")
    add("common_history_start_pit_decision", common_start,
        "First canonical decision date strictly after latest source-history-ready date.")
    add("post_common_history_dates", n, "PIT decision dates in the common-history denominator.")
    for key, value in ready_dates.items():
        add("history_ready__" + key, value or "UNAVAILABLE",
            "First source observation date with required continuous lookback; not itself a PIT decision date.")

    for window in WINDOWS:
        count = int(dates[f"complete_target_vector_h{window}"].sum())
        add(f"complete_target_vector_h{window}", count, f"{count / n:.4%} of PIT common-history dates.")
        add(f"mean_available_blocks_h{window}",
            round(float(dates[f"available_blocks_h{window}"].mean()), 4),
            "Mean of eight blocks; paired block requires both members.")
    for window in (5, 20):
        count = int(dates[f"complete_input_vector_h{window}"].sum())
        add(f"complete_raw_input_vector_h{window}", count,
            f"{count / n:.4%}; all target coordinates at this horizon plus all macro coordinates.")
    raw_count = int(dates["complete_raw_input_all_windows"].sum())
    add("complete_raw_input_all_windows", raw_count,
        f"{raw_count / n:.4%}; raw targets at H1/H5/H20/H60 plus all raw macro coordinates.")
    scaled_count = int(dates["scaled_model_input_complete"].fillna(False).sum())
    add("complete_scaled_model_input_monthly_train_only", scaled_count,
        f"{scaled_count / n:.4%}; each month scaled only from rows strictly before that month. Diagnostic walk-forward, no model fit.")
    add("dates_without_train_only_scaler", int((dates["train_rows"].fillna(0) == 0).sum()),
        "Initial month(s) with no prior rows for a train-only scaler.")
    add("dates_with_invalid_scaler_coordinates",
        int((dates["scaler_invalid_coordinate_count"].fillna(0) > 0).sum()),
        "Dates whose preceding-month training sample yields at least one invalid/zero-IQR scaler coordinate.")

    source_rows: list[dict] = []
    for iid in TARGET_IDS + MACRO_IDS:
        freshness_counts = period[f"{iid}__freshness"].value_counts(dropna=False)
        source_item: dict[str, object] = {
            "instrument_id": iid,
            "history_ready_date": ready_dates.get(f"{iid}__h60", ready_dates.get(f"{iid}__h20")),
            "fresh": int(freshness_counts.get("FRESH", 0)),
            "calendar_closed": int(freshness_counts.get("CALENDAR_CLOSED", 0)),
            "freshness_unverified": int(freshness_counts.get("FRESHNESS_UNVERIFIED", 0)),
            "no_prior": int(freshness_counts.get("NO_PRIOR_USABLE_OBSERVATION", 0)),
            "pit_violation": int(freshness_counts.get("PIT_DATE_VIOLATION", 0)),
        }
        for window in WINDOWS:
            counts = period[f"{iid}__h{window}__status"].value_counts(dropna=False)
            for status, value in counts.items():
                source_item[f"h{window}__{status}"] = int(value)
            source_item[f"h{window}__ok"] = int(counts.get("OK", 0))
        source_rows.append(source_item)

    continuity = _continuity_boundaries(inputs)
    unresolved = _unresolved_calendar_days(period, inputs)
    continuity_counts = continuity.groupby("instrument_id").size().to_dict() if not continuity.empty else {}
    calendar_counts = unresolved.groupby("instrument_id").size().to_dict() if not unresolved.empty else {}
    for iid in TARGET_IDS + MACRO_IDS:
        add(f"continuity_segment_boundaries__{iid}", int(continuity_counts.get(iid, 0)),
            "Count of segment transitions in the full processed source series; inspect boundary CSV.")
        add(f"unresolved_calendar_day_records__{iid}", int(calendar_counts.get(iid, 0)),
            "Non-weekend intervening calendar records behind FRESHNESS_UNVERIFIED anchors; inspect CSV.")

    date_path = output_dir / "coverage_diagnostic_dates.csv"
    source_path = output_dir / "coverage_diagnostic_by_source.csv"
    summary_path = output_dir / "coverage_diagnostic_summary.csv"
    report_path = output_dir / "coverage_diagnostic_report.md"
    continuity_path = output_dir / "coverage_diagnostic_continuity_boundaries.csv"
    calendar_path = output_dir / "coverage_diagnostic_unresolved_calendar.csv"

    dates.to_csv(date_path, index=False)
    pd.DataFrame(source_rows).to_csv(source_path, index=False)
    pd.DataFrame(summary_rows).to_csv(summary_path, index=False)
    continuity.to_csv(continuity_path, index=False)
    unresolved.to_csv(calendar_path, index=False)

    report = [
        "# H6 Coverage Diagnostic",
        "",
        f"- Latest source-history-ready date: {max(v for v in ready_dates.values() if v is not None)}",
        f"- First PIT common-history decision date: {common_start}",
        f"- Full decision calendar: {len(raw):,}",
        f"- PIT common-history denominator: {n:,}",
        "",
        "The common-history denominator begins at the first canonical decision date strictly after every target has continuous H60 source history, every macro marker has H20 source history, and the paired US10Y-US5Y slope has H20 source history. The source-ready date itself is not a decision date eligible to use that same date's close.",
        "",
        "## Raw completeness versus train-only scaled completeness",
        "",
    ]
    for row in summary_rows:
        if row["metric"].startswith(("complete_", "mean_available_blocks", "dates_without_train", "dates_with_invalid")):
            report.append(f"- {row['metric']}: {row['value']} ({row['detail']})")
    report += [
        "",
        "Scaled completeness is evaluated by monthly expanding folds: each month's scaler is fitted only on dates strictly before that month, then applied to that month's raw rows. This is a deterministic coordinate-availability diagnostic only; no PCA/GMM/HMM or OOS response evaluation is performed.",
        "",
        "## Diagnostic files",
        "",
        "- coverage_diagnostic_summary.csv: denominator and aggregate raw/scaled coverage.",
        "- coverage_diagnostic_by_source.csv: freshness and window-status counts by source.",
        "- coverage_diagnostic_dates.csv: PIT dates, source anchors, continuity segment IDs, missing targets/blocks, macro statuses, raw and scaled completeness.",
        "- coverage_diagnostic_continuity_boundaries.csv: every segment transition with adjacent source dates, segment IDs, timestamps, closes and calendar gap.",
        "- coverage_diagnostic_unresolved_calendar.csv: each non-weekend intervening calendar date behind a FRESHNESS_UNVERIFIED anchor, with the canonical calendar state.",
        "",
        "Calendar and continuity counts may overlap. No cause counts should be summed as a sequential waterfall.",
        "",
        "No imputation, forward-fill, calendar relaxation, model fitting, or OOS evaluation is performed.",
        "",
    ]
    report_path.write_text("\n".join(report), encoding="utf-8")
    return {
        "summary": summary_path,
        "by_source": source_path,
        "dates": date_path,
        "continuity_boundaries": continuity_path,
        "unresolved_calendar": calendar_path,
        "report": report_path,
    }


def run(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUTPUT,
) -> dict[str, Path]:
    inputs = load_inputs(processed_path, decision_path)
    raw = build_raw_coordinate_panel(inputs)
    return diagnose(raw, inputs, output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Diagnose H6 common-history coverage")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    outputs = run(args.processed_db, args.decision_db, args.output_dir)
    print("H6 coverage diagnostic complete")
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
