from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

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
    f2 = run_f2(panel, args.docs_dir, args.machine_dir)
    f5 = run_f5(
        args.primary_daily, args.docs_dir, args.machine_dir,
        bootstrap_reps=args.bootstrap_reps,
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
