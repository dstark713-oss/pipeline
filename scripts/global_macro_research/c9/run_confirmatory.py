from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .component_eda import load_component_database
from .config import (
    DEFAULT_DECISION_DB, DEFAULT_PROCESSED_DB,
    ELIGIBLE_FEATURE_STATUSES, ELIGIBLE_PIT_STATUS, TARGET_IDS,
)
from .features import FEATURE_VERSION, FEATURES_BY_CELL
from .inference import evaluate_predictions
from .inputs import load_inputs
from .model import (
    MATCHED_BASELINE_BY_CELL, MODEL_PARAMS, MIN_TRAIN_OBSERVATIONS,
    build_matched_baseline_features,
)
from sklearn import __version__ as sklearn_version
from scipy import __version__ as scipy_version
from .walk_forward import build_cell_datasets, run_monthly_walk_forward

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_FEATURE_DB = ROOT / "data" / "gm_dataset" / "c9" / "features" / "c9_features_labels.sqlite"
DEFAULT_COMPONENT_DB = ROOT / "data" / "gm_dataset" / "c9" / "components" / "c9_components.sqlite"
DEFAULT_OUTPUT_DIR = ROOT / "data" / "gm_dataset" / "c9" / "confirmatory"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "c9" / "confirmatory_report.md"


def _read_feature_database(path: Path) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    if not path.exists():
        raise FileNotFoundError(f"C9.3 feature/label database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata").fetchall())
        features = pd.read_sql_query("SELECT * FROM features", conn)
        labels = pd.read_sql_query("SELECT * FROM labels", conn)
    finally:
        conn.close()
    return metadata, features, labels


def _source_fingerprint() -> str:
    paths = [
        Path(__file__),
        Path(__file__).with_name("model.py"),
        Path(__file__).with_name("walk_forward.py"),
        Path(__file__).with_name("inference.py"),
        Path(__file__).with_name("features.py"),
        Path(__file__).with_name("labels.py"),
        Path(__file__).with_name("inputs.py"),
        Path(__file__).with_name("config.py"),
    ]
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.name.encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _full_target_return_series(panel: pd.DataFrame) -> pd.DataFrame:
    """Return full PIT-eligible target intervals, without factor common-match loss."""
    rows = []
    for target in TARGET_IDS:
        frame = panel.loc[panel["instrument_id"].eq(target)].copy()
        if frame.empty:
            raise RuntimeError(f"Target absent from canonical decision panel: {target}")
        simple = pd.to_numeric(frame["feature_return"], errors="coerce")
        simple_values = simple.to_numpy(dtype=np.float64, na_value=np.nan)
        valid_price = pd.Series(
            np.isfinite(simple_values) & (simple_values > -1.0),
            index=frame.index,
        )
        frame["target_return"] = np.nan
        frame.loc[valid_price, "target_return"] = np.log1p(simple_values[valid_price.to_numpy()])
        frame["feature_age_days"] = pd.to_numeric(frame["feature_age_days"], errors="coerce")
        frame["feature_change_interval_days"] = pd.to_numeric(
            frame["feature_change_interval_days"], errors="coerce"
        )
        valid = (
            frame["feature_status"].isin(ELIGIBLE_FEATURE_STATUSES)
            & frame["pit_eligibility"].eq(ELIGIBLE_PIT_STATUS)
            & frame["feature_change_start_date"].notna()
            & frame["feature_change_end_date"].notna()
            & frame["feature_change_interval_days"].gt(0)
            & frame["feature_age_days"].notna()
            & frame["feature_age_days"].ge(0)
            & frame["source_observation_date"].notna()
            & frame["source_observation_date"].astype(str).eq(
                frame["feature_change_end_date"].astype(str)
            )
            & frame["decision_date"].astype(str).gt(
                frame["feature_change_end_date"].astype(str)
            )
            & frame["target_return"].notna()
            & np.isfinite(frame["target_return"])
        )
        frame = frame.loc[valid].copy()
        interval_days = (
            pd.to_datetime(frame["feature_change_end_date"])
            - pd.to_datetime(frame["feature_change_start_date"])
        ).dt.days
        age_days = (
            pd.to_datetime(frame["decision_date"])
            - pd.to_datetime(frame["source_observation_date"])
        ).dt.days
        frame = frame.loc[
            frame["feature_change_interval_days"].eq(interval_days)
            & frame["feature_age_days"].eq(age_days)
        ].copy()
        frame = frame.sort_values([
            "decision_date", "feature_change_end_date", "feature_change_start_date"
        ]).drop_duplicates(
            ["feature_change_start_date", "feature_change_end_date"], keep="first"
        )
        for row in frame.itertuples(index=False):
            rows.append({
                "target_id": target,
                "interval_start_date": str(row.feature_change_start_date),
                "interval_end_date": str(row.feature_change_end_date),
                "available_decision_date": str(row.decision_date),
                "target_return": float(row.target_return),
            })
    result = pd.DataFrame(rows)
    if result.empty:
        raise RuntimeError("Canonical panel contains no eligible full target return history.")
    return result.sort_values(
        ["target_id", "interval_end_date", "interval_start_date"]
    ).reset_index(drop=True)


def _buy_hold_summary(target_series: pd.DataFrame, predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for target in TARGET_IDS:
        target_predictions = predictions.loc[predictions["target_id"].eq(target)]
        if target_predictions.empty:
            rows.append({
                "target_id": target, "oos_start": None, "oos_end": None,
                "interval_n": 0, "continuity_breaks": 0, "status": "NO_OOS_PREDICTIONS",
                "cumulative_return": np.nan, "cagr": np.nan, "max_drawdown": np.nan,
            })
            continue
        start = pd.to_datetime(target_predictions["decision_date"]).min()
        end = pd.to_datetime(target_predictions["decision_date"]).max()
        series = target_series.loc[target_series["target_id"].eq(target)].copy()
        series["_start"] = pd.to_datetime(series["interval_start_date"])
        series["_end"] = pd.to_datetime(series["interval_end_date"])
        series = series.loc[series["_end"].gt(start) & series["_end"].le(end)].sort_values("_end")
        values = pd.to_numeric(series["target_return"], errors="coerce").to_numpy(dtype=np.float64)
        values = values[np.isfinite(values)]
        interval_n = int(len(series))
        continuity_breaks = int(
            (series["_start"].iloc[1:].to_numpy() != series["_end"].iloc[:-1].to_numpy()).sum()
        ) if interval_n > 1 else 0
        if not interval_n:
            cumulative = cagr = mdd = np.nan
            status = "NO_ELIGIBLE_INTERVALS"
        elif continuity_breaks:
            cumulative = cagr = mdd = np.nan
            status = "INCOMPLETE_TARGET_SERIES"
        elif len(values) != interval_n:
            cumulative = cagr = mdd = np.nan
            status = "NONFINITE_TARGET_RETURN"
        else:
            path = np.exp(np.cumsum(values))
            cumulative = float(path[-1] - 1.0)
            elapsed_days = max((end - start).days, 1)
            cagr = float(path[-1] ** (365.25 / elapsed_days) - 1.0) if path[-1] > 0 else np.nan
            wealth = np.concatenate(([1.0], path))
            peaks = np.maximum.accumulate(wealth)
            drawdowns = wealth / peaks - 1.0
            mdd = float(np.min(drawdowns))
            status = "OK"
        rows.append({
            "target_id": target, "oos_start": start.date().isoformat(),
            "oos_end": end.date().isoformat(), "interval_n": interval_n,
            "continuity_breaks": continuity_breaks, "status": status,
            "cumulative_return": cumulative, "cagr": cagr, "max_drawdown": mdd,
        })
    return pd.DataFrame(rows)

def _render_report(
    metadata: dict, predictions: pd.DataFrame, inference: pd.DataFrame,
    stability: pd.DataFrame, buy_hold: pd.DataFrame, runtime_seconds: float,
    phase_timings: dict,
) -> str:
    lines = [
        "# C9.4 — Confirmatory Walk-Forward Report", "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Source component fingerprint: {metadata['source_input_fingerprint']}",
        f"- Canonical decision-panel fingerprint: {metadata['canonical_decision_panel_fingerprint']}",
        f"- C9.3 feature version: {FEATURE_VERSION}",
        f"- C9.3 feature DB fingerprint: {metadata['feature_db_fingerprint']}",
        f"- Implementation fingerprint: {metadata['implementation_fingerprint']}",
        f"- OOS prediction rows: {len(predictions):,}",
        f"- Runtime seconds: {runtime_seconds:.3f}",
        "- Hyperparameter / feature search: PROHIBITED",
        "- Fold scheme: monthly expanding; training labels purged by future_end_date < test-month start",
        f"- Minimum purged training observations: {MIN_TRAIN_OBSERVATIONS}",
        "- Preprocessing: RobustScaler median/IQR fit on training fold only",
        "- Matched baseline: Level-1 Stage-4 own-return blocks and sigma_60 from the ten-feature Stage-2 pool; cross-security LOO and PIT-liquidity features are not defined for standalone macro targets",
        "- Primary paired difference: baseline log loss minus C9 component log loss; positive favours C9",
        "- Inference: Newey-West/Bartlett HAC with lag H-1 on canonical common-interval sequence positions (gaps are not compressed); Holm FWER 5% over fixed eight-cell family",
    ]
    lines.extend(["", "## Matched baseline vectors", "",
        "| Target | Stream | H | Feature count | Frozen baseline features |",
        "|---|---|---:|---:|---|"])
    for cell, names in MATCHED_BASELINE_BY_CELL.items():
        target, stream, horizon = cell
        lines.append(
            f"| {target} | {stream} | H{horizon} | {len(names)} | {'; '.join(names)} |"
        )
    lines.extend(["", "## Cell results", "",
        "| Target | Stream | H | OOS N | C9 Log Loss | Baseline Log Loss | Relative Improvement | C9 Brier | Base Brier | C9 AUC | Base AUC | HAC p | Holm p | Verdict |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
    for row in inference.to_dict("records"):
        def fmt(value):
            return "NA" if pd.isna(value) else f"{value:.6g}"
        lines.append(
            f"| {row['target_id']} | {row['stream']} | H{row['horizon']} | {row['oos_n']} "
            f"| {fmt(row['c9_log_loss'])} | {fmt(row['baseline_log_loss'])} "
            f"| {fmt(row['relative_log_loss_improvement'])} | {fmt(row['brier_score'])} "
            f"| {fmt(row['baseline_brier_score'])} | {fmt(row['roc_auc'])} "
            f"| {fmt(row['baseline_roc_auc'])} | {fmt(row['raw_p_value'])} "
            f"| {fmt(row['holm_adjusted_p'])} | {row['verdict']} |"
        )
    lines.extend(["", "## Verdict reasons", ""])
    for row in inference.to_dict("records"):
        lines.append(f"- **{row['target_id']} / {row['stream']} / H{row['horizon']}:** {row['verdict_reason']}")
    lines.extend(["", "## Chronological stability", "",
        "| Target | Stream | H | Block | N | Sequence Start | Sequence End | Missing Positions | Positive | Negative | Relative Improvement | Relative Deterioration |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for row in stability.to_dict("records"):
        lines.append(
            f"| {row['target_id']} | {row['stream']} | H{row['horizon']} | {row['block']} "
            f"| {row['n']} | {row['sequence_start']} | {row['sequence_end']} "
            f"| {row['missing_sequence_positions']} | {row['positive']} | {row['negative']} "
            f"| {row['relative_improvement']:.6g} | {row['relative_deterioration']:.6g} |"
        )
    lines.extend(["", "## Buy & Hold economic reference", "",
        "Buy & Hold uses the full PIT-eligible original target interval series from the canonical decision panel, not factor-common matched component rows. It includes returns ending strictly after the first OOS decision date and no later than the final OOS decision date. It is not a classifier and is not compared by Log Loss.",
        "", "| Target | OOS Start | OOS End | Intervals | Gaps | Status | Cumulative Return | CAGR | Maximum Drawdown |",
        "|---|---|---|---:|---:|---|---:|---:|---:|"])
    for row in buy_hold.to_dict("records"):
        lines.append(
            f"| {row['target_id']} | {row['oos_start']} | {row['oos_end']} "
            f"| {row['interval_n']} | {row['continuity_breaks']} | {row['status']} "
            f"| {row['cumulative_return']:.6g} | {row['cagr']:.6g} | {row['max_drawdown']:.6g} |"
        )
    lines.extend(["", "## Registered decision gates", "",
        "- OOS support >= 500 predictions per cell.",
        "- Four chronological blocks, >= 100 predictions and >= 25 observations of each class in every block.",
        "- Relative Log Loss improvement >= 2%.",
        "- Holm-adjusted p < 0.05 across all eight cells.",
        "- Improvement in >= 3 of 4 chronological blocks.",
        "- No block deterioration > 10%, including the latest block.",
        "- Any non-converged model fit is a technical failure, not silently accepted.",
        "- Only SURVIVED or KILLED verdicts are emitted. Technical failures are not interpreted as evidence that the effect is absent.",
        "", "## Interpretation boundary", "",
        "- The matched baseline is an own-target-series Logistic Regression using the own-return blocks and sigma_60 from the Level-1 Stage-4 / Stage-2 feature pool. Features use the full PIT-eligible target series, including target-only intervals such as BTC weekends, with availability-date cutoffs and continuity resets. It does not use C9 factor/residual outcomes as feature inputs.",
        "- Stage-4 cross-security beta/residual features require a PIT leave-one-out constituent benchmark and PIT liquidity rank is not defined for standalone macro targets; neither is replaced with an invented proxy. Stage-2 cross-sectional TOP50 ranks are not reproduced because no comparable macro TOP50 cohort exists; raw operators are used with train-only RobustScaler. The pool also has no direct downside-asymmetry coordinate, so BTC RESIDUAL uses the closest own-return block and sigma_60 coordinates.",
        "- The component and matched models use identical labels, exact origin dates, monthly folds, purging, feature counts, fixed LR parameters and train-only RobustScaler.",
        "- OOS association does not establish causality, tradability, portfolio utility or a Selector allocation.",
        "- This runner is the confirmatory C9.4 execution. It must only be invoked after owner synthetic PASS and explicit OOS authorization.",
        "", "## Runtime profile", "",
        "| Phase | Seconds |",
        "|---|---:|",
    ])
    for name, seconds in phase_timings.items():
        lines.append(f"| {name} | {seconds:.3f} |")
    return "\n".join(lines)


def run_confirmatory(
    feature_db: Path = DEFAULT_FEATURE_DB,
    component_db: Path = DEFAULT_COMPONENT_DB,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    report_path: Path = DEFAULT_REPORT,
    processed_db: Path = DEFAULT_PROCESSED_DB,
    decision_db: Path = DEFAULT_DECISION_DB,
    authorized: bool = False,
) -> dict:
    if not authorized:
        raise PermissionError(
            "C9.4 real-data WF is gated. Run synthetic tests and pass --confirm-oos explicitly."
        )
    started = time.perf_counter()
    phase_timings = {}
    phase_start = time.perf_counter()
    feature_metadata, component_features, labels = _read_feature_database(feature_db)
    phase_timings["feature_database_load"] = time.perf_counter() - phase_start
    phase_start = time.perf_counter()
    component_metadata, components = load_component_database(component_db)
    phase_timings["component_database_load"] = time.perf_counter() - phase_start
    phase_start = time.perf_counter()
    _, decision_metadata, canonical_panel, panel_fingerprint = load_inputs(
        processed_db, decision_db
    )
    target_series = _full_target_return_series(canonical_panel)
    phase_timings["full_target_series_load"] = time.perf_counter() - phase_start
    if feature_metadata.get("feature_version") != FEATURE_VERSION:
        raise RuntimeError("C9.3 feature version mismatch.")
    if feature_metadata.get("source_input_fingerprint") != component_metadata.get("input_fingerprint"):
        raise RuntimeError("C9.3 feature DB and component DB fingerprints do not match.")

    phase_start = time.perf_counter()
    baseline_features = build_matched_baseline_features(components, target_series)
    datasets = build_cell_datasets(component_features, labels, baseline_features, components)
    phase_timings["feature_construction_and_alignment"] = time.perf_counter() - phase_start
    feature_db_hash = hashlib.sha256(feature_db.read_bytes()).hexdigest()
    fold_months = sorted({
        month
        for frame in datasets.values()
        for month in frame["decision_date"].dt.to_period("M").astype(str).unique()
    })
    manifest = {
        "source_component_fingerprint": str(component_metadata.get("input_fingerprint", "")),
        "canonical_decision_panel_fingerprint": panel_fingerprint,
        "decision_panel_version": str(decision_metadata.get("panel_version", "")),
        "feature_db_fingerprint": feature_db_hash,
        "feature_version": FEATURE_VERSION,
        "component_feature_vectors": {
            "|".join(map(str, key)): list(value) for key, value in FEATURES_BY_CELL.items()
        },
        "matched_baseline_vectors": {
            "|".join(map(str, key)): list(value) for key, value in MATCHED_BASELINE_BY_CELL.items()
        },
        "model_params": MODEL_PARAMS,
        "minimum_train_observations": MIN_TRAIN_OBSERVATIONS,
        "fold_scheme": "monthly_expanding",
        "purge": "decision_date < month_start AND future_end_date < month_start",
        "implementation_fingerprint": _source_fingerprint(),
        "fold_months": fold_months,
        "runtime_environment": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn_version,
            "scipy": scipy_version,
        },
    }
    phase_start = time.perf_counter()
    predictions = run_monthly_walk_forward(
        datasets, output_dir / "checkpoints", manifest
    )
    phase_timings["monthly_walk_forward_and_checkpoint_io"] = time.perf_counter() - phase_start
    phase_start = time.perf_counter()
    inference, stability = evaluate_predictions(predictions)
    buy_hold = _buy_hold_summary(target_series, predictions)
    phase_timings["inference_and_buy_hold"] = time.perf_counter() - phase_start
    runtime_seconds = time.perf_counter() - started

    output_dir.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    inference.to_csv(output_dir / "cell_inference.csv", index=False)
    stability.to_csv(output_dir / "stability_blocks.csv", index=False)
    buy_hold.to_csv(output_dir / "buy_hold.csv", index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_metadata = {
        "source_input_fingerprint": manifest["source_component_fingerprint"],
        "canonical_decision_panel_fingerprint": panel_fingerprint,
        "feature_db_fingerprint": feature_db_hash,
        "implementation_fingerprint": manifest["implementation_fingerprint"],
    }
    phase_timings["total_elapsed"] = runtime_seconds
    (output_dir / "runtime_profile.json").write_text(
        json.dumps(phase_timings, indent=2, sort_keys=True), encoding="utf-8"
    )
    report_path.write_text(
        _render_report(
            report_metadata, predictions, inference, stability, buy_hold,
            runtime_seconds, phase_timings,
        ),
        encoding="utf-8",
    )
    return {
        "prediction_rows": int(len(predictions)),
        "cell_verdicts": inference[["target_id", "stream", "horizon", "verdict"]].to_dict("records"),
        "output_dir": str(output_dir),
        "report": str(report_path),
        "runtime_seconds": runtime_seconds,
        "phase_timings": phase_timings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the gated C9.4 confirmatory walk-forward.")
    parser.add_argument("--features", type=Path, default=DEFAULT_FEATURE_DB)
    parser.add_argument("--components", type=Path, default=DEFAULT_COMPONENT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument(
        "--confirm-oos", action="store_true",
        help="Explicitly authorize the real-data confirmatory WF after synthetic PASS.",
    )
    args = parser.parse_args()
    if not args.confirm_oos:
        parser.error("real-data C9.4 WF is gated; add --confirm-oos only after synthetic PASS")
    print(json.dumps(
        run_confirmatory(
            args.features, args.components, args.output_dir, args.report,
            args.processed_db, args.decision_db, authorized=True,
        ),
        indent=2,
    ))


if __name__ == "__main__":
    main()
