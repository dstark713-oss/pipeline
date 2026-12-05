"""Run the frozen Trend × Volatility panel-state statistical test."""
import argparse
from pathlib import Path
import pandas as pd

from .config import DEFAULT_DB, DEFAULT_MEMBERSHIP, DEFAULT_OUTPUT, DEFAULT_REPORT
from .data import load_inputs
from .features import _panel_return_series
from .regime_gate import build_panel_state, run_trend_volatility_test, write_outputs


def parse_args():
    parser = argparse.ArgumentParser(
        description="Test the pre-registered Trend × Volatility panel-state hypothesis; no portfolio simulation."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--membership", type=Path, default=DEFAULT_MEMBERSHIP)
    parser.add_argument("--target-input", type=Path, default=DEFAULT_OUTPUT / "target_dataset.parquet")
    parser.add_argument("--feature-input", type=Path, default=DEFAULT_OUTPUT / "feature_matrix.parquet")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT / "trend_volatility")
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-replicates", type=int, default=1000)
    return parser.parse_args()


def main():
    args = parse_args()
    for path in (args.target_input, args.feature_input):
        if not path.exists():
            raise FileNotFoundError(f"Required Stage 1/2 artifact not found: {path}")
    if args.bootstrap_replicates < 100:
        raise ValueError("--bootstrap-replicates must be >=100; frozen default is 1000.")

    print("[1/4] Reading existing Stage 1/2 targets and volatility features.", flush=True)
    targets = pd.read_parquet(args.target_input)
    features = pd.read_parquet(args.feature_input)
    if "v20_60" not in features:
        raise ValueError("Stage 1/2 feature matrix has no v20_60 column.")
    print("[2/4] Loading established read-only PIT membership and adjusted prices.", flush=True)
    membership, prices, returns, calendar = load_inputs(args.db, args.membership)
    panel_returns = _panel_return_series(membership, returns).reindex(calendar)
    ratio = features.assign(date=pd.to_datetime(features.date)).set_index("date")["v20_60"].reindex(calendar)
    states = build_panel_state(panel_returns, ratio)
    print("[3/4] Running the single H=20 inference test and block-bootstrap sensitivities.", flush=True)
    result = run_trend_volatility_test(states, targets, args.bootstrap_replicates)
    report = write_outputs(
        result,
        args.output_dir,
        args.report_dir / "TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md",
    )
    print(
        f"[4/4] Complete. Statistical gate: "
        f"{'PASS' if result['metadata']['statistical_gate_pass'] else 'FAIL'}.",
        flush=True,
    )
    print(f"Push human-readable report: {report}", flush=True)


if __name__ == "__main__":
    main()
