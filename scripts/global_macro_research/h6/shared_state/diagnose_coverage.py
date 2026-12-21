from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .coordinates import MACRO_FEATURES, WINDOWS, _window_change_status, build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, MACRO_IDS, ROOT, TARGET_IDS, load_inputs

DEFAULT_OUTPUT = (
    ROOT / "docs" / "research" / "global_macro_trading" / "reports"
    / "h6_coverage_diagnostics"
)


def _first_history_ready(series, window: int) -> str | None:
    for index in range(len(series.dates)):
        _, status = _window_change_status(series, index, window)
        if status == "OK":
            return str(series.dates[index])
    return None


def _common_history_start(inputs) -> tuple[str | None, dict[str, str | None]]:
    ready: dict[str, str | None] = {}
    for iid in TARGET_IDS:
        ready[f"{iid}__h60"] = _first_history_ready(inputs.series[iid], 60)
    for iid in MACRO_IDS:
        ready[f"{iid}__h20"] = _first_history_ready(inputs.series[iid], 20)

    # The slope history requires 20 paired, same-segment changes. Find its
    # first possible source date independently of decision-date freshness.
    ten, five = inputs.series["US10Y"], inputs.series["US5Y"]
    common, ten_pos, five_pos = np.intersect1d(
        ten.dates, five.dates, assume_unique=True, return_indices=True
    )
    slope_ready = None
    if len(common) > 20:
        slope = (ten.closes[ten_pos] - five.closes[five_pos]) * 10.0
        same_segments = (
            (ten.segments[ten_pos[1:]] == ten.segments[ten_pos[:-1]])
            & (five.segments[five_pos[1:]] == five.segments[five_pos[:-1]])
        )
        for end in range(20, len(common)):
            start = end - 20
            if (
                np.all(same_segments[start:end])
                and np.isfinite(slope[start : end + 1]).all()
            ):
                slope_ready = str(common[end])
                break
    ready["US10Y_US5Y_SLOPE__h20"] = slope_ready
    valid_dates = [value for value in ready.values() if value is not None]
    if len(valid_dates) != len(ready):
        return None, ready
    return max(valid_dates), ready


def diagnose(raw: pd.DataFrame, inputs, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    common_start, ready_dates = _common_history_start(inputs)
    if common_start is None:
        raise RuntimeError(f"Could not establish common history start: {ready_dates}")

    period = raw[raw["decision_date"] >= common_start].copy().reset_index(drop=True)
    if period.empty:
        raise RuntimeError(f"No decision dates on/after common history start {common_start}")

    macro_names = list(MACRO_FEATURES)
    source_ids = TARGET_IDS + MACRO_IDS
    date_rows: list[dict] = []
    for _, row in period.iterrows():
        item: dict[str, object] = {"decision_date": row["decision_date"]}
        for window in WINDOWS:
            block_ok = {}
            missing_targets = []
            for block, members in (
                ("US_EQUITIES", ("SP500_INDEX", "NASDAQ100_INDEX")),
                ("IMOEX", ("IMOEX",)),
                ("CRYPTO", ("BTCUSDT_SPOT", "ETHUSDT_SPOT")),
                ("CNY_RUB", ("CNYRUB_TOM",)),
                ("RGBI", ("RGBI",)),
                ("BRENT", ("BRENT_FUT_YAHOO",)),
                ("GOLD", ("GOLD_FUT_YAHOO",)),
                ("COPPER", ("COPPER_FUT_YAHOO",)),
            ):
                block_ok[block] = all(
                    np.isfinite(row.get(f"{iid}__h{window}", np.nan))
                    for iid in members
                )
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

        macro_missing = [
            name for name in macro_names
            if not np.isfinite(row.get(name, np.nan))
        ]
        item["macro_missing_count"] = len(macro_missing)
        item["macro_missing_coordinates"] = ";".join(macro_missing)
        item["slope_status"] = row["US10Y_US5Y_SLOPE__status"]
        item["complete_macro_context"] = not macro_missing
        for window in (5, 20):
            item[f"complete_input_vector_h{window}"] = (
                item[f"complete_target_vector_h{window}"]
                and item["complete_macro_context"]
            )
        item["complete_model_input_all_windows"] = (
            all(item[f"complete_target_vector_h{window}"] for window in WINDOWS)
            and item["complete_macro_context"]
        )
        date_rows.append(item)

    dates = pd.DataFrame(date_rows)
    n = len(dates)
    summary_rows: list[dict] = []

    def add(metric: str, value: object, detail: str = "") -> None:
        summary_rows.append({"metric": metric, "value": value, "detail": detail})

    add("decision_dates_full_panel", len(raw), "All canonical decision dates; not the coverage denominator.")
    add("common_history_start", common_start, "First date after every target has H60 history, every macro marker has H20 history, and paired slope has H20 history. PIT freshness is evaluated separately.")
    add("post_common_history_dates", n, "Coverage denominator for the common-history diagnostic.")
    for key, value in ready_dates.items():
        add("history_ready__" + key, value or "UNAVAILABLE", "First source date with required continuous lookback; before PIT freshness gating.")

    for window in WINDOWS:
        count = int(dates[f"complete_target_vector_h{window}"].sum())
        add(f"complete_target_vector_h{window}", count, f"{count / n:.4%} of common-history dates.")
        add(f"mean_available_blocks_h{window}", round(float(dates[f"available_blocks_h{window}"].mean()), 4), "Mean of eight blocks; paired block requires both members.")
    for window in (5, 20):
        count = int(dates[f"complete_input_vector_h{window}"].sum())
        add(f"complete_input_vector_h{window}", count, f"{count / n:.4%} of common-history dates; all ten targets at this horizon plus all macro coordinates.")
    model_count = int(dates["complete_model_input_all_windows"].sum())
    add("complete_model_input_all_windows", model_count, f"{model_count / n:.4%} of common-history dates; all ten targets at H1/H5/H20/H60 plus all macro coordinates.")

    # Per-source causes, restricted to the common-history period. Counts overlap
    # across dates and instruments; they are not additive waterfall exclusions.
    source_rows: list[dict] = []
    for iid in source_ids:
        freshness_counts = period[f"{iid}__freshness"].value_counts(dropna=False)
        source_item: dict[str, object] = {
            "instrument_id": iid,
            "history_ready_date": ready_dates.get(
                f"{iid}__h60", ready_dates.get(f"{iid}__h20")
            ),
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

    # Date-level diagnostics preserve overlapping causes so the owner can inspect
    # exact dates without exporting the full raw coordinate panel.
    date_path = output_dir / "coverage_diagnostic_dates.csv"
    source_path = output_dir / "coverage_diagnostic_by_source.csv"
    summary_path = output_dir / "coverage_diagnostic_summary.csv"
    report_path = output_dir / "coverage_diagnostic_report.md"
    dates.to_csv(date_path, index=False)
    pd.DataFrame(source_rows).to_csv(source_path, index=False)
    pd.DataFrame(summary_rows).to_csv(summary_path, index=False)

    report = [
        "# H6 Coverage Diagnostic",
        "",
        f"- Common-history start: {common_start}",
        f"- Full decision calendar: {len(raw):,}",
        f"- Common-history denominator: {n:,}",
        "",
        "The full decision calendar is not used as the coverage denominator. The common-history start is determined by the first continuous H60 history for all ten targets, H20 history for all four macro markers, and H20 paired US10Y-US5Y slope history. PIT freshness is then evaluated separately on every decision date.",
        "",
        "## Coverage",
        "",
    ]
    for row in summary_rows:
        if row["metric"].startswith(("complete_", "mean_available_blocks")):
            report.append(f"- {row['metric']}: {row['value']} ({row['detail']})")
    report += [
        "",
        "## Diagnostic files",
        "",
        "- coverage_diagnostic_summary.csv: denominator, common start, and aggregate coverage.",
        "- coverage_diagnostic_by_source.csv: freshness and window-status counts by source inside the common-history period.",
        "- coverage_diagnostic_dates.csv: date-level missing blocks, instruments, statuses, and macro coordinates. Causes overlap; do not sum them as a sequential waterfall.",
        "",
        "No imputation, forward-fill, calendar relaxation, model fitting, or OOS evaluation is performed.",
        "",
    ]
    report_path.write_text("\n".join(report), encoding="utf-8")
    return {
        "summary": summary_path,
        "by_source": source_path,
        "dates": date_path,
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
