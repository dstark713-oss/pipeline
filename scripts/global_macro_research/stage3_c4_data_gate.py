from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_common import (
    ACCEPTED_TARGET_STATUSES,
    ASSET_IDS,
    DEFAULT_JSON,
    DEFAULT_REPORT,
    HORIZONS,
    POT_THRESHOLD_QUANTILE,
    add_causal_ewma_scales,
    build_c4_target_panel,
    build_fold_support,
    load_c4_inputs,
)

ROOT = Path(__file__).resolve().parents[2]
H3B_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h3_b_volatility_report.md"


def build(processed_db: Path, decision_panel_db: Path) -> dict:
    metadata, series, decision_dates = load_c4_inputs(processed_db, decision_panel_db)
    target_panel = build_c4_target_panel(series, decision_dates)
    panel = add_causal_ewma_scales(target_panel, series, decision_dates)
    folds, cell_summary = build_fold_support(panel, decision_dates)

    asset_coverage = {}
    for iid in ASSET_IDS:
        s = series[iid]
        asset_panel = panel.loc[panel["instrument_id"].eq(iid)]
        asset_coverage[iid] = {
            "usable_observations": int(len(s.dates)),
            "finite_returns": int(np.isfinite(s.returns).sum()),
            "first_usable_date": str(s.dates[0]) if len(s.dates) else None,
            "last_usable_date": str(s.dates[-1]) if len(s.dates) else None,
            "decision_rows_after_canonical_dedup": int(len(asset_panel)),
            "valid_h5_targets": int(asset_panel["target_status_h5"].isin(ACCEPTED_TARGET_STATUSES).sum()),
            "valid_h20_targets": int(asset_panel["target_status_h20"].isin(ACCEPTED_TARGET_STATUSES).sum()),
            "ewma_h5_scales": int(asset_panel["ewma_status_h5"].eq("OK").sum()),
            "ewma_h20_scales": int(asset_panel["ewma_status_h20"].eq("OK").sum()),
        }

    checks = {
        "all_ten_instruments_loaded": set(series) == set(ASSET_IDS),
        "decision_calendar_nonempty": len(decision_dates) > 0,
        "target_panel_nonempty": len(panel) > 0,
        "every_instrument_has_some_valid_h5_target": all(v["valid_h5_targets"] > 0 for v in asset_coverage.values()),
        "every_instrument_has_some_valid_h20_target": all(v["valid_h20_targets"] > 0 for v in asset_coverage.values()),
        "every_instrument_has_some_causal_ewma_h5_scale": all(v["ewma_h5_scales"] > 0 for v in asset_coverage.values()),
        "every_instrument_has_some_causal_ewma_h20_scale": all(v["ewma_h20_scales"] > 0 for v in asset_coverage.values()),
    }

    cell_rows = cell_summary.to_dict(orient="records")
    fold_rows = folds.to_dict(orient="records")
    for row in fold_rows:
        for key, value in list(row.items()):
            if pd.isna(value):
                row[key] = None
            elif isinstance(value, (pd.Timestamp, np.datetime64)):
                row[key] = pd.Timestamp(value).isoformat()
            elif isinstance(value, np.generic):
                row[key] = value.item()
    for row in cell_rows:
        for key, value in list(row.items()):
            if pd.isna(value):
                row[key] = None
            elif isinstance(value, np.generic):
                row[key] = value.item()

    h3b_audit = {
        "implementation": "scripts/global_macro_research/volatility/h3b.py",
        "ewma_lambda": 0.94,
        "ewma_recursion": "existing H3-B _ewma_forecast; per-instrument finite return segment",
        "ewma_initialization": "pooled mean of per-instrument mean squared returns, estimated before the monthly fold start",
        "garch_architecture": "one pooled omega/alpha/beta and pooled initial variance; separate instrument return sequences in likelihood/filter",
        "prior_unique_optimizer_fits": 144,
        "prior_optimizer_failures": 19,
        "prior_optimizer_failure_rate": 19 / 144,
        "source_report": str(H3B_REPORT.relative_to(ROOT)),
        "audit_scope": "source semantics and previously recorded fit statuses; this gate does not refit GARCH",
    }

    return {
        "gate_status": "PASS" if all(checks.values()) else "BLOCKED",
        "automatic_checks": checks,
        "processed_metadata": metadata,
        "decision_calendar": {
            "n": int(len(decision_dates)),
            "first": str(decision_dates[0]) if len(decision_dates) else None,
            "last": str(decision_dates[-1]) if len(decision_dates) else None,
            "decision_timestamp": "00:05 UTC",
            "feature_cutoff": "only completed observations strictly before decision date",
        },
        "universe": list(ASSET_IDS),
        "horizons": list(HORIZONS),
        "panel_rows": int(len(panel)),
        "asset_coverage": asset_coverage,
        "cell_summary": cell_rows,
        "monthly_fold_support": fold_rows,
        "pot_rule": {
            "threshold_quantile": POT_THRESHOLD_QUANTILE,
            "threshold_estimation": "separately within each monthly expanding training fold and asset/horizon",
            "exceedance_probability": "empirical count(L > u) / N_train, never hard-coded to 10%",
            "point_estimation": "not run by C4.0",
            "overlap_clusters": "counts clusters of exceedances with overlapping H-target intervals; not claimed to be statistically independent",
        },
        "h3b_implementation_audit": h3b_audit,
        "interpretation": [
            "PASS means structural data, target and causal EWMA scale coverage only; it is not model fit, statistical power approval or OOS evidence.",
            "The 90th-percentile threshold is calculated only from each fold's admissible training standardized losses.",
            "Training labels are admissible only when target_end_close_date is strictly earlier than the first decision date of the forecast month.",
            "Overlap-cluster counts quantify mechanical reuse of returns across overlapping H5/H20 labels; they do not prove independence of remaining clusters.",
            "No GARCH optimization, Student-t fitting, Quantile Regression, GPD fitting, bootstrap inference or OOS model comparison is run by this gate.",
            "Cells with insufficient data remain visible as INSUFFICIENT_DATA; one model/asset/horizon failure does not silently remove an instrument or block unrelated cells.",
        ],
    }


def render_report(result: dict) -> str:
    lines = [
        "# Stage 3 / C4.0 — Marginal Tail Risk Data Gate",
        "",
        f"**Gate status: {result['gate_status']}**",
        "",
        "Structural readiness and train-only tail-support diagnostics for all ten instruments × H5/H20.",
        "",
        "## Automatic checks",
        "",
    ]
    lines.extend(
        f"- {name}: {'PASS' if passed else 'FAIL'}"
        for name, passed in result["automatic_checks"].items()
    )
    lines += [
        "",
        "## H3-B implementation audit",
        "",
        f"- EWMA lambda: {result['h3b_implementation_audit']['ewma_lambda']}",
        f"- GARCH architecture: {result['h3b_implementation_audit']['garch_architecture']}",
        f"- Previously recorded unique GARCH optimizer fits: {result['h3b_implementation_audit']['prior_unique_optimizer_fits']}",
        f"- Previously recorded optimizer failures: {result['h3b_implementation_audit']['prior_optimizer_failures']} ({result['h3b_implementation_audit']['prior_optimizer_failure_rate']:.1%})",
        f"- Source: {result['h3b_implementation_audit']['source_report']}",
        "- This is a review of the prior H3-B record, not a new GARCH refit.",
        "",
        "## Instrument coverage",
        "",
        "| Instrument | Usable observations | H5 targets | H20 targets | H5 EWMA scales | H20 EWMA scales |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for iid in result["universe"]:
        item = result["asset_coverage"][iid]
        lines.append(
            f"| {iid} | {item['usable_observations']} | {item['valid_h5_targets']} | "
            f"{item['valid_h20_targets']} | {item['ewma_h5_scales']} | {item['ewma_h20_scales']} |"
        )
    lines += [
        "",
        "## Per-instrument / horizon feasibility",
        "",
        "| Instrument | H | Valid targets | EWMA scales | Standardized rows | Folds with train | Last train N | Last 90% exceedances | Last overlap clusters | Max year share | Status |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for item in result["cell_summary"]:
        def fmt(value, digits=3):
            return "—" if value is None else (f"{value:.{digits}f}" if isinstance(value, float) else str(value))
        lines.append(
            f"| {item['instrument_id']} | H{item['horizon']} | {item['valid_target_rows_full_panel']} | "
            f"{item['ewma_scale_rows']} | {item['standardized_target_rows']} | "
            f"{item['folds_with_train_rows']} | {item['last_fold_train_rows']} | "
            f"{item['last_fold_exceedances']} | {item['last_fold_overlap_clusters']} | "
            f"{fmt(item['max_largest_year_share'])} | {item['cell_status']} |"
        )
    lines += [
        "",
        "## Method and limitations",
        "",
        "- The forward target is the cumulative sum of the next H usable log returns, using the same decision/anchor/continuity geometry as H3-B.",
        "- EWMA(0.94) uses the existing H3-B recursion. Its pooled initial variance is estimated strictly before each monthly fold start; each origin's recursion stops at its last source close available before that origin.",
        "- For every monthly fold, the POT 90th-percentile threshold is calculated from admissible train rows only; all labels must have target-end dates strictly before the fold start.",
        "- The overlap-cluster count groups exceedances whose forward target intervals overlap. It is a mechanical-overlap diagnostic, not a statistical independence test.",
        "- No minimum independent-event count has been invented in C4.0. The report exposes counts for owner review before any model-specific sufficiency threshold is frozen.",
        "- Vendor-continuous assumptions remain for Brent, Gold and Copper.",
        "",
        "## Decision",
        "",
        "- PASS authorizes the next implementation phase after owner review; it does not authorize OOS model fitting or claim statistical sufficiency.",
        "- INSUFFICIENT_DATA is retained per asset × horizon; no instrument is silently dropped.",
        "- No model is fitted and no OOS comparison is performed.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="C4.0 read-only data and tail-support gate")
    parser.add_argument("--processed-db", type=Path, default=Path("data/gm_dataset/global_macro_processed.sqlite"))
    parser.add_argument("--decision-panel-db", type=Path, default=Path("data/gm_dataset/global_macro_decision_panel.sqlite"))
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    result = build(args.processed_db, args.decision_panel_db)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render_report(result), encoding="utf-8")
    print(f"C4.0 Data Gate: {result['gate_status']}")
    print(f"Report: {args.report}")
    print(f"JSON: {args.json}")


if __name__ == "__main__":
    main()
