from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from contextlib import closing
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_p5_common import (
    BLOCK_SIZE, DEFAULT_PANEL, DEFAULT_PROCESSED, FEATURE_SIZE, MAX_FEATURE_AGE_DAYS,
    MIN_BLOCKS, PAIRS, REQUIRED, TARGET_SIZE, build_blocks, build_pair_intervals,
    holm_adjust, load_series, metadata, readonly, rowwise_corr, slope_with_intercept,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_GATE = ROOT / "data/gm_dataset/stage2_batch5/stage2_p5_data_gate.json"
OUT = ROOT / "data/gm_dataset/stage2_batch5/p5"
REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_p5_results.md"
SHIFT_REPS = 9999
SHIFT_SEED = 29
ALPHA = 0.05
EXPECTED_GATE_STATUS = "PASS"


def json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, np.generic):
        return json_safe(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value


def load_inputs(processed_path: Path, panel_path: Path):
    with closing(readonly(processed_path)) as conn:
        pm = metadata(conn)
        ids = {r[0] for r in conn.execute("SELECT instrument_id FROM instruments")}
        missing = sorted(set(REQUIRED) - ids)
        if missing:
            raise RuntimeError(f"Required P5 instruments missing: {missing}")
        series = {iid: load_series(conn, iid) for iid in REQUIRED}
    with closing(readonly(panel_path)) as conn:
        dm = metadata(conn)
        decisions = [
            r[0] for r in conn.execute(
                "SELECT decision_date FROM decision_points ORDER BY decision_date"
            )
        ]
    if not decisions:
        raise RuntimeError("Decision calendar is empty.")
    if pm.get("processing_version") != dm.get("source_processing_version"):
        raise RuntimeError("Processed/panel processing_version mismatch.")
    for key in ("sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if not pm.get(key) or pm.get(key) != dm.get(key):
            raise RuntimeError(f"Processed/panel lineage mismatch: {key}.")
    return pm, dm, series, decisions


def validate_gate(gate_path: Path, processed_meta: dict, panel_meta: dict) -> dict:
    if not gate_path.exists():
        raise RuntimeError(f"P5 Data Gate JSON not found: {gate_path}")
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    if gate.get("gate_status") != EXPECTED_GATE_STATUS:
        raise RuntimeError(f"P5 Data Gate must be PASS; current status={gate.get('gate_status')!r}.")
    if gate.get("required_instruments") != list(REQUIRED):
        raise RuntimeError("P5 Data Gate instrument universe differs from frozen scope.")
    if gate.get("automatic_checks") is None or not all(gate["automatic_checks"].values()):
        raise RuntimeError("P5 Data Gate automatic checks are missing or failed.")
    gate_pm, gate_dm = gate.get("processed_metadata", {}), gate.get("decision_panel_metadata", {})
    for key in ("processing_version", "sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if gate_pm.get(key) != processed_meta.get(key):
            raise RuntimeError(f"P5 Data Gate processed lineage differs from current database: {key}.")
    for key in ("source_processing_version", "sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if gate_dm.get(key) != panel_meta.get(key):
            raise RuntimeError(f"P5 Data Gate decision-panel lineage differs from current database: {key}.")
    return gate


def _segment_arrays(pair_rows: list[dict]) -> list[tuple[int, np.ndarray, np.ndarray]]:
    by_segment: dict[int, list[dict]] = {}
    for row in pair_rows:
        by_segment.setdefault(int(row["segment_id"]), []).append(row)
    result = []
    for segment_id, rows in sorted(by_segment.items()):
        rows.sort(key=lambda r: (r["start"], r["end"]))
        if len(rows) < 2 * BLOCK_SIZE:
            continue
        x = np.asarray([r["left_return"] for r in rows], dtype=float)
        y = np.asarray([r["right_return"] for r in rows], dtype=float)
        result.append((segment_id, x, y))
    return result


def circular_shift_null(
    pair_rows: list[dict],
    observed_beta: float,
    repetitions: int = SHIFT_REPS,
    seed: int = SHIFT_SEED,
) -> tuple[np.ndarray, list[dict]]:
    """Random circular shifts within continuous segments; exclude the wrap-crossing block."""
    segments = _segment_arrays(pair_rows)
    if not segments:
        return np.asarray([], dtype=float), []

    rng = np.random.default_rng(seed)
    null_slopes = np.full(repetitions, np.nan, dtype=float)
    shift_records: list[dict] = []

    for rep in range(repetitions):
        x_feature_parts, y_feature_parts = [], []
        x_target_parts, y_target_parts = [], []
        offsets = []
        for segment_id, x, y in segments:
            n = len(x)
            # Both the shift and its complement must be >= 80 observations.
            shift = int(rng.integers(BLOCK_SIZE, n - BLOCK_SIZE + 1))
            offsets.append(f"{segment_id}:{shift}")
            y_shifted = np.roll(y, shift)
            n_blocks = n // BLOCK_SIZE
            usable = np.ones(n_blocks, dtype=bool)

            # np.roll introduces a single discontinuity at the shift position.
            # Exclude the complete 80-observation block containing both sides.
            block_pos, within = divmod(shift, BLOCK_SIZE)
            if within != 0 and block_pos < n_blocks:
                usable[block_pos] = False

            usable_idx = np.flatnonzero(usable)
            if not len(usable_idx):
                continue
            x_blocks = x[:n_blocks * BLOCK_SIZE].reshape(n_blocks, BLOCK_SIZE)[usable_idx]
            y_blocks = y_shifted[:n_blocks * BLOCK_SIZE].reshape(n_blocks, BLOCK_SIZE)[usable_idx]
            x_feature_parts.append(x_blocks[:, :FEATURE_SIZE])
            y_feature_parts.append(y_blocks[:, :FEATURE_SIZE])
            x_target_parts.append(x_blocks[:, FEATURE_SIZE:FEATURE_SIZE + TARGET_SIZE])
            y_target_parts.append(y_blocks[:, FEATURE_SIZE:FEATURE_SIZE + TARGET_SIZE])

        valid_block_n = 0
        beta = np.nan
        if x_feature_parts:
            x_feature = np.vstack(x_feature_parts)
            y_feature = np.vstack(y_feature_parts)
            x_target = np.vstack(x_target_parts)
            y_target = np.vstack(y_target_parts)

            feature_corr = rowwise_corr(x_feature, y_feature)
            target_corr = rowwise_corr(x_target, y_target)
            feature_z = np.arctanh(np.clip(feature_corr, -1.0 + 1e-12, 1.0 - 1e-12))
            target_z = np.arctanh(np.clip(target_corr, -1.0 + 1e-12, 1.0 - 1e-12))
            valid = np.isfinite(feature_z) & np.isfinite(target_z)
            valid_block_n = int(valid.sum())
            beta = slope_with_intercept(feature_z[valid], target_z[valid])
        null_slopes[rep] = beta
        shift_records.append({
            "replication": rep + 1,
            "slope": beta,
            "valid_block_n": valid_block_n,
            "segment_offsets": ";".join(offsets),
        })

    return null_slopes, shift_records


def analyse_pair(pair_id: str, pair_rows: list[dict], repetitions: int = SHIFT_REPS) -> tuple[dict, list[dict], list[dict]]:
    blocks, block_meta = build_blocks(pair_rows, pair_id)
    if len(blocks) < MIN_BLOCKS:
        return ({
            "pair_id": pair_id, "pair_verdict": "INSUFFICIENT",
            "reason": f"valid_nonoverlapping_blocks<{MIN_BLOCKS}",
            "block_n": len(blocks), "observed_beta": np.nan,
            "complete_blocks_before_valid_corr_filter": block_meta["complete_blocks_before_valid_corr_filter"],
            "block_metadata": block_meta,
            "shift_valid_repetitions": 0, "shift_p_raw": np.nan,
            "shift_p_holm": 1.0,
        }, blocks, [])

    x = np.asarray([r["feature_fisher_z"] for r in blocks], dtype=float)
    y = np.asarray([r["target_fisher_z"] for r in blocks], dtype=float)
    observed_beta = slope_with_intercept(x, y)
    if not np.isfinite(observed_beta):
        return ({
            "pair_id": pair_id, "pair_verdict": "INSUFFICIENT",
            "reason": "observed_regression_slope_not_estimable",
            "block_n": len(blocks), "observed_beta": np.nan,
            "complete_blocks_before_valid_corr_filter": block_meta["complete_blocks_before_valid_corr_filter"],
            "block_metadata": block_meta,
            "shift_valid_repetitions": 0, "shift_p_raw": np.nan,
            "shift_p_holm": 1.0,
        }, blocks, [])

    null, null_rows = circular_shift_null(
        pair_rows, observed_beta, repetitions=repetitions, seed=SHIFT_SEED
    )
    valid_null_n = int(np.isfinite(null).sum())
    if valid_null_n != repetitions:
        return ({
            "pair_id": pair_id, "pair_verdict": "INSUFFICIENT",
            "reason": "one_or_more_of_9999_predeclared_shift_statistics_not_estimable",
            "block_n": len(blocks), "observed_beta": observed_beta,
            "complete_blocks_before_valid_corr_filter": block_meta["complete_blocks_before_valid_corr_filter"],
            "block_metadata": block_meta,
            "shift_valid_repetitions": valid_null_n, "shift_p_raw": np.nan,
            "shift_p_holm": 1.0,
        }, blocks, null_rows)
    p_raw = float((1 + np.count_nonzero(null >= observed_beta)) / (1 + repetitions))
    return ({
        "pair_id": pair_id, "pair_verdict": "PENDING_HOLM",
        "reason": "awaiting_familywise_holm_adjustment",
        "block_n": len(blocks), "observed_beta": observed_beta,
        "complete_blocks_before_valid_corr_filter": block_meta["complete_blocks_before_valid_corr_filter"],
        "block_metadata": block_meta,
        "shift_valid_repetitions": len(null), "shift_p_raw": p_raw,
        "shift_p_holm": np.nan,
        "null_beta_mean": float(np.mean(null)),
        "null_beta_q95": float(np.quantile(null, 0.95)),
        "null_beta_q99": float(np.quantile(null, 0.99)),
        "shift_seed": SHIFT_SEED,
    }, blocks, null_rows)


def run(processed_path: Path = DEFAULT_PROCESSED,
        panel_path: Path = DEFAULT_PANEL,
        gate_path: Path = DEFAULT_GATE,
        repetitions: int = SHIFT_REPS) -> dict[str, Any]:
    if repetitions != SHIFT_REPS:
        raise ValueError(f"Frozen design requires exactly {SHIFT_REPS} circular shifts.")
    processed_meta, panel_meta, series, decisions = load_inputs(processed_path, panel_path)
    gate = validate_gate(gate_path, processed_meta, panel_meta)

    summaries, all_blocks, all_null = [], [], []
    pair_interval_metadata = {}
    for pair_id, (left_id, right_id) in PAIRS.items():
        pair_rows, interval_meta = build_pair_intervals(
            series[left_id], series[right_id], decisions,
            max_age_days=MAX_FEATURE_AGE_DAYS,
        )
        pair_interval_metadata[pair_id] = interval_meta
        summary, blocks, null_rows = analyse_pair(pair_id, pair_rows, repetitions)
        eligible_segments = _segment_arrays(pair_rows)
        summary.update({
            "left_instrument": left_id, "right_instrument": right_id,
            "fresh_common_interval_n": len(pair_rows),
            "continuous_segment_n": interval_meta["continuous_segments"],
            "freshness_exclusions": interval_meta["freshness_exclusions"],
            "shift_eligible_segment_n": len(eligible_segments),
            "segments_excluded_shift_too_short": interval_meta["continuous_segments"] - len(eligible_segments),
        })
        summaries.append(summary)
        all_blocks.extend(blocks)
        for row in null_rows:
            all_null.append({"pair_id": pair_id, **row})

    # Keep the confirmatory family fixed at seven. An INSUFFICIENT pair receives
    # p=1 for familywise adjustment rather than silently shrinking the family.
    p_values = {
        row["pair_id"]: (row["shift_p_raw"] if np.isfinite(row["shift_p_raw"]) else 1.0)
        for row in summaries
    }
    adjusted = holm_adjust(p_values)
    for row in summaries:
        row["shift_p_holm"] = adjusted[row["pair_id"]]
        if row["pair_verdict"] == "INSUFFICIENT":
            continue
        if row["observed_beta"] > 0 and row["shift_p_holm"] < ALPHA:
            row["pair_verdict"] = "SURVIVED"
            row["reason"] = "positive_slope_and_holm_adjusted_circular_shift_p<0.05"
        else:
            row["pair_verdict"] = "KILLED"
            row["reason"] = "positive_slope_or_holm_adjusted_circular_shift_significance_failed"

    return {
        "specification": "docs/research/global_macro_trading/designs/stage2_p5_frozen_design.md",
        "gate_status": gate["gate_status"],
        "processed_metadata": processed_meta,
        "decision_panel_metadata": panel_meta,
        "shift_repetitions": repetitions,
        "shift_seed": SHIFT_SEED,
        "holm_family_size": len(PAIRS),
        "holm_alpha": ALPHA,
        "pairs": summaries,
        "pair_interval_metadata": pair_interval_metadata,
        "block_rows": all_blocks,
        "null_rows": all_null,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "# Stage 2 / Batch 5 — P5 pairwise dependence results", "",
        "**Empirical status:** generated by the local P5 run; pair verdicts are reported individually.", "",
        "This experiment tests only whether past 60-observation pairwise dependence is positively associated with the next 20-observation dependence. It does not test money, trading, portfolio outcomes, or Selector utility.", "",
        "## Frozen protocol", "",
        "- Seven fixed pairs; one primary target: future H20 pairwise correlation.",
        "- Non-overlapping blocks: first 60 common returns form the past feature; final 20 form the future target.",
        "- Segments shorter than 160 common intervals are excluded from both observed and shifted samples.",
        "- Circular-shift null: 9,999 random relative shifts, minimum shift and complement 80 observations; wrap-crossing block excluded.",
        "- Empirical one-sided p-value from circular-shift slopes; Holm correction across exactly seven pairs at 5%.",
        "- Conditional dependence omitted; no H5, MSE, MDE, portfolio metrics, or strategy test.", "",
        "## Pair results", "",
    ]
    for row in result["pairs"]:
        lines += [
            f"### {row['pair_id']} — {row['pair_verdict']}", "",
            f"- Instruments: {row.get('left_instrument')} / {row.get('right_instrument')}",
            f"- Fresh exact common intervals: {row.get('fresh_common_interval_n', 0)}",
            f"- Continuous segments: {row.get('continuous_segment_n', 0)}",
            f"- Shift-eligible segments: {row.get('shift_eligible_segment_n', 0)}",
            f"- Valid non-overlapping blocks: {row.get('block_n', 0)}",
            f"- Blocks rejected because target was not yet available at feature time: {row.get('block_metadata', {}).get('blocks_rejected_target_not_future_at_feature_availability', 0)}",
            f"- Observed slope: {row.get('observed_beta')}",
            f"- Circular-shift repetitions: {row.get('shift_valid_repetitions', 0)}",
            f"- Raw empirical p-value: {row.get('shift_p_raw')}",
            f"- Holm-adjusted p-value: {row.get('shift_p_holm')}",
            f"- Verdict reason: {row.get('reason')}", "",
        ]
    lines += [
        "## Interpretation boundary", "",
        "SURVIVED means only that the positive past-to-future dependence slope exceeds the predeclared circular-shift null after Holm correction. It is not proof of causality, economic value, tradability, or out-of-sample deployment performance.",
        "The block design prevents return observations from being reused across feature and target blocks. The circular-shift null preserves each instrument's temporal ordering except at an explicitly excluded wrap block, while disrupting their original alignment. Remaining non-stationarity and structural confounding are not eliminated.", "",
        f"Generated at: {result['generated_at_utc']}", "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="P5 non-overlap dependence persistence experiment")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--gate-json", type=Path, default=DEFAULT_GATE)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    parser.add_argument("--report", type=Path, default=REPORT)
    parser.add_argument("--shift-repetitions", type=int, default=SHIFT_REPS)
    args = parser.parse_args()
    if args.shift_repetitions != SHIFT_REPS:
        raise ValueError(f"Frozen design requires exactly {SHIFT_REPS} circular shifts.")
    result = run(args.processed_db, args.decision_panel_db, args.gate_json, args.shift_repetitions)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(result["block_rows"]).to_csv(args.out_dir / "pair_blocks.csv", index=False)
    pd.DataFrame(result["null_rows"]).to_csv(args.out_dir / "circular_shift_null.csv", index=False)
    pd.DataFrame(result["pairs"]).to_csv(args.out_dir / "pair_summary.csv", index=False)
    metadata_out = {k: v for k, v in result.items() if k not in {"block_rows", "null_rows", "pairs"}}
    metadata_out["pair_verdicts"] = result["pairs"]
    (args.out_dir / "run_metadata.json").write_text(
        json.dumps(json_safe(metadata_out), indent=2, default=str, allow_nan=False), encoding="utf-8"
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render_report(result), encoding="utf-8")
    print("P5 experiment complete.")
    print(f"Report: {args.report}")
    print(f"Outputs: {args.out_dir}")
    for row in result["pairs"]:
        print(
            f"{row['pair_id']}: {row['pair_verdict']} | "
            f"blocks={row.get('block_n', 0)} | "
            f"beta={row.get('observed_beta')} | "
            f"p_holm={row.get('shift_p_holm')}"
        )


if __name__ == "__main__":
    main()
