from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from f1_future_attrition import build_security_date_panel
from f2_pit_selection import run as run_f2
from f5_inference_sensitivity import run as run_f5

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_PRIMARY_DAILY = ROOT / "data/interim/dm001/daily_statistics.csv"
DEFAULT_MACHINE = ROOT / "data/interim/dm001/falsifications"
DEFAULT_DOCS = ROOT / "docs/research/hypothesis_research/results/dm001/falsifications"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run approved DM-001 falsifications F1, F2 and F5."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--membership", type=Path, default=DEFAULT_MEMBERSHIP)
    parser.add_argument("--primary-daily", type=Path, default=DEFAULT_PRIMARY_DAILY)
    parser.add_argument("--machine-dir", type=Path, default=DEFAULT_MACHINE)
    parser.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS)
    parser.add_argument("--bootstrap-reps", type=int, default=2000)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.bootstrap_reps < 100:
        raise ValueError("--bootstrap-reps must be at least 100 for F5 intervals.")
    args.machine_dir.mkdir(parents=True, exist_ok=True)
    args.docs_dir.mkdir(parents=True, exist_ok=True)

    panel, source_meta = build_security_date_panel(
        args.db, args.membership, args.machine_dir
    )
    primary_daily = pd.read_csv(
        args.primary_daily, parse_dates=["tradedate"]
    )
    f2 = run_f2(panel, args.docs_dir, args.machine_dir, primary_daily)
    f5 = run_f5(
        args.primary_daily, args.docs_dir, args.machine_dir,
        bootstrap_reps=args.bootstrap_reps,
    )
    # Compact human-readable report; all detailed tables remain machine outputs in data/.
    coverage = (
        panel.groupby(["formation_window", "future_horizon", "signal_quintile"])["future_observed"]
        .mean().unstack("signal_quintile")
    )
    coverage_rows = []
    for (window, horizon), row in coverage.iterrows():
        q1 = row.get(1, float("nan"))
        q5 = row.get(5, float("nan"))
        coverage_rows.append(
            f"| {int(window)} | {int(horizon)} | {q1:.3%} | {q5:.3%} | {(q5-q1):+.3%} |"
        )

    f2_focus = f2.loc[
        (f2["formation_window"] == 240) & (f2["future_horizon"] == 60)
    ]
    f5_hac = f5.loc[f5["method"] == "HAC"]
    f5_counts = (
        f5_hac.groupby("multiplier")
        .agg(tests=("p_value", "count"), significant=("q_value", lambda x: int((x < 0.05).sum())))
        .reset_index()
    )
    f5_lines = [
        f"| {row.multiplier:g}x | {int(row.tests)} | {int(row.significant)} |"
        for row in f5_counts.itertuples(index=False)
    ]
    report = [
        "# DM-001 — Falsification review run",
        "",
        f"Run timestamp (UTC): {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Scope",
        "- F1: future-price/outcome attrition by signal quintile and decile, period, and membership status at horizon end.",
        "- F2: dependence on PIT TOP50 value-rank bands (top 10, ranks 11–25, ranks 26–50). No sector labeling or manual ticker classification.",
        "- F5: inference sensitivity to longer HAC bandwidths and circular block-bootstrap lengths.",
        "- F3 and F4 are deferred and are not part of this run.",
        "",
        "## F1 — outcome coverage by signal quintile",
        "",
        "| Formation | Horizon | Q1 coverage | Q5 coverage | Q5 − Q1 |",
        "|---:|---:|---:|---:|---:|",
        *coverage_rows,
        "",
        "The table is descriptive. Detailed period, signal-decile, source-row absence, invalid-close, and membership cross-tabs are in the machine outputs. Missing future outcomes are not imputed. Membership exit is not treated as proof of delisting or as the cause of missing prices.",
        "",
        "## F2 — PIT selection strata (240-session formation / 60-session horizon)",
        "",
        "| PIT VALUE rank band | Metric | Mean | q-value | Valid dates | Mean coverage |",
        "|---|---|---:|---:|---:|---:|",
        *[
            f"| {r.pit_rank_band} | {r.metric} | {r.mean:.6g} | {r.q_value:.4g} | {int(r.n_dates)} | {r.mean_daily_coverage:.2%} |"
            for r in f2_focus.itertuples(index=False)
        ],
        "",
        "PIT rank bands are based only on trailing VALUE available in the membership snapshot. F2's 72-test secondary family is BH-adjusted jointly. Small/early cohorts and coverage differences remain relevant to interpretation.",
        "",
        "## F5 — inference sensitivity",
        "",
        "| HAC bandwidth | Tests | q < 0.05 |",
        "|---:|---:|---:|",
        *f5_lines,
        "",
        "F5 bootstrap confidence intervals use the same calendar-date series with missing dates retained, 2,000 repetitions by default, and three predeclared block lengths (1.0x, 1.5x, 2.0x the base length). Detailed estimates and intervals are stored in the machine output. q-values are recalculated within each HAC bandwidth's 24-test family.",
        "",
        "## Interpretation boundary",
        "",
        "This run tests applicability and statistical inference only. It does not validate out-of-sample prediction, an alpha factor, a trading strategy, or net profitability. F3 remains deferred because no reliable historical PIT sector/capitalization source is specified; manual classification of historical tickers is explicitly excluded. F4 remains deferred because broad-period diagnostics have already been reviewed; rolling temporal analysis is conditional on a concrete unresolved question from F1/F2/F5.",
        "",
    ]
    (args.docs_dir / "DM001_FALSIFICATION_REPORT.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "hypothesis": "DM-001",
        "falsifications": ["F1_future_outcome_attrition", "F2_PIT_selection", "F5_inference_sensitivity"],
        "source": source_meta,
        "F1_panel_rows": int(len(panel)),
        "F2_summary_rows": int(len(f2)),
        "F5_sensitivity_rows": int(len(f5)),
        "F5_bootstrap_repetitions": int(args.bootstrap_reps),
        "report": "DM001_FALSIFICATION_REPORT.md",
        "F3_status": "deferred; no historical PIT sector/capitalization data source; no manual ticker classification",
        "F4_status": "deferred; broad-period temporal diagnostics already reviewed; rolling analysis only if later evidence requires it",
    }
    (args.machine_dir / "falsification_run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    print("DM-001 falsifications F1, F2 and F5 completed.")
    print(f"F1 instrument-date rows: {len(panel):,}")
    print(f"F2 summary rows: {len(f2):,}")
    print(f"F5 sensitivity rows: {len(f5):,}")
    print(f"Machine outputs: {args.machine_dir}")
    print(f"Research outputs: {args.docs_dir}")


if __name__ == "__main__":
    main()
