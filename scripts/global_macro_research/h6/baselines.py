from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ..volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, PROCESSING_VERSION

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_baselines"

TARGETS = {
    "IMOEX": "IMOEX",
    "BTC": "BTCUSDT_SPOT",
    "ETH": "ETHUSDT_SPOT",
    "NASDAQ100": "NASDAQ100_INDEX",
    "SP500": "SP500_INDEX",
    "COPPER": "COPPER_FUT_YAHOO",
    "BRENT": "BRENT_FUT_YAHOO",
    "GOLD": "GOLD_FUT_YAHOO",
    "RGBI": "RGBI",
    "CNYRUB": "CNYRUB_TOM",
}
TARGET_IDS = tuple(TARGETS.values())

# Fixed EDA-approved external coordinate per target. Never selected from outcomes.
EXTERNAL_SOURCE = {
    "IMOEX": "SP500_INDEX",
    "RGBI": "CNYRUB_TOM",
    "CNYRUB_TOM": "BRENT_FUT_YAHOO",
    "SP500_INDEX": "VIX",
    "NASDAQ100_INDEX": "SP500_INDEX",
    "BTCUSDT_SPOT": "ETHUSDT_SPOT",
    "ETHUSDT_SPOT": "BTCUSDT_SPOT",
    "BRENT_FUT_YAHOO": "COPPER_FUT_YAHOO",
    "GOLD_FUT_YAHOO": "DXY",
    "COPPER_FUT_YAHOO": "BRENT_FUT_YAHOO",
}
SOURCE_IDS = tuple(sorted(set(EXTERNAL_SOURCE.values())))
LOAD_IDS = tuple(sorted(set(TARGET_IDS) | set(SOURCE_IDS)))
HORIZONS = (5, 20)
FEATURE_COLUMNS = (
    "own_return_h5",
    "own_return_h20",
    "own_rv63",
    "external_exact_interval_return",
)
K_NEIGHBORS = 50
MIN_TRAIN_ROWS = 252
RANDOM_SEED = 29
RANDOM_TOP_N = 5


@dataclass(frozen=True)
class InstrumentSeries:
    instrument_id: str
    dates: np.ndarray
    closes: np.ndarray
    segments: np.ndarray
    returns: np.ndarray


def _read_sqlite_series(path: Path) -> tuple[dict, dict[str, InstrumentSeries]]:
    """Read only required target/marker series; never mutate source databases."""
    if not path.exists():
        raise FileNotFoundError(f"Processed SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Expected processing version {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        placeholders = ",".join("?" for _ in LOAD_IDS)
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, close, status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            LOAD_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[str, dict[str, dict]] = {iid: {} for iid in LOAD_IDS}
    for raw in rows:
        row = dict(raw)
        if row["status"] != "USABLE" or row["close"] is None:
            continue
        # Retain the final source-candle record for a duplicate date.
        grouped[row["instrument_id"]][str(row["observation_date"])] = row

    missing = [iid for iid, values in grouped.items() if not values]
    if missing:
        raise RuntimeError(f"Required H6 target/source series missing from processed DB: {missing}")

    series: dict[str, InstrumentSeries] = {}
    for iid, by_date in grouped.items():
        records = [by_date[key] for key in sorted(by_date)]
        dates = np.asarray([r["observation_date"] for r in records], dtype="datetime64[D]")
        closes = np.asarray([r["close"] for r in records], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in records], dtype=int)
        returns = np.full(len(records), np.nan, dtype=float)
        if len(records) > 1:
            valid = (
                (segments[1:] == segments[:-1])
                & (closes[1:] > 0)
                & (closes[:-1] > 0)
            )
            idx = np.flatnonzero(valid) + 1
            returns[idx] = np.log(closes[idx] / closes[idx - 1])
        series[iid] = InstrumentSeries(iid, dates, closes, segments, returns)
    return metadata, series


def _load_decision_dates(path: Path, source_metadata: dict) -> np.ndarray:
    if not path.exists():
        raise FileNotFoundError(f"Decision-panel SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        expected = {
            "source_processing_version": source_metadata.get("processing_version"),
            "source_inventory_fingerprint": source_metadata.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": source_metadata.get("sample_upper_bound_inclusive"),
        }
        mismatches = {
            key: (metadata.get(key), value)
            for key, value in expected.items()
            if value is not None and metadata.get(key) != value
        }
        if mismatches:
            raise RuntimeError(f"Decision panel does not match processed database: {mismatches}")
        rows = conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        ).fetchall()
    finally:
        conn.close()
    if not rows:
        raise RuntimeError("Decision panel contains no decision_points")
    return np.asarray([r["decision_date"] for r in rows], dtype="datetime64[D]")


def _interval_return_map(series: InstrumentSeries) -> dict[tuple[str, str], float]:
    """Return lookup keyed by exact (start close date, end close date)."""
    result: dict[tuple[str, str], float] = {}
    for end_idx in range(1, len(series.dates)):
        value = series.returns[end_idx]
        if np.isfinite(value):
            key = (str(series.dates[end_idx - 1]), str(series.dates[end_idx]))
            result[key] = float(value)
    return result


def _past_window(series: InstrumentSeries, end_idx: int, window: int) -> np.ndarray | None:
    start = end_idx - window + 1
    if start < 1:
        return None
    values = series.returns[start : end_idx + 1]
    if len(values) != window or not np.isfinite(values).all():
        return None
    if not np.all(series.segments[start - 1 : end_idx + 1] == series.segments[end_idx]):
        return None
    return values


def _future_label(
    series: InstrumentSeries, future_idx: int, anchor_idx: int, horizon: int
) -> tuple[float, pd.Timestamp | pd.NaT, str]:
    end_idx = future_idx + horizon - 1
    if future_idx >= len(series.dates) or end_idx >= len(series.dates):
        return np.nan, pd.NaT, "NO_FUTURE_HORIZON"
    values = series.returns[future_idx : future_idx + horizon]
    end_date = pd.Timestamp(series.dates[end_idx])
    if len(values) != horizon or not np.isfinite(values).all():
        return np.nan, end_date, "CONTINUITY_BREAK_OR_INVALID_RETURN"
    if series.segments[anchor_idx] != series.segments[end_idx]:
        return np.nan, end_date, "CONTINUITY_BREAK"
    return float(values.sum()), end_date, "OK"


def build_feature_target_panel(
    series: dict[str, InstrumentSeries], decision_dates: np.ndarray
) -> pd.DataFrame:
    """Build the four-coordinate PIT matching vector and forward H5/H20 labels."""
    interval_maps = {iid: _interval_return_map(value) for iid, value in series.items()}
    records: list[dict] = []
    for target_id in TARGET_IDS:
        target = series[target_id]
        source_id = EXTERNAL_SOURCE[target_id]
        source_intervals = interval_maps[source_id]
        seen_source_dates: set[str] = set()
        for raw_decision in decision_dates:
            decision = np.datetime64(raw_decision, "D")
            prior = int(np.searchsorted(target.dates, decision, side="left") - 1)
            future = int(np.searchsorted(target.dates, decision, side="left"))
            row = {
                "decision_date": pd.Timestamp(decision),
                "instrument_id": target_id,
                "source_close_date": pd.NaT,
                "external_source_id": source_id,
                **{name: np.nan for name in FEATURE_COLUMNS},
            }
            for horizon in HORIZONS:
                row[f"future_return_h{horizon}"] = np.nan
                row[f"target_end_close_date_h{horizon}"] = pd.NaT
                row[f"target_status_h{horizon}"] = "NO_PRIOR_ANCHOR"

            if prior < 1:
                records.append(row)
                continue
            source_date = str(target.dates[prior])
            # Avoid overweighting repeated decision dates with the same stale close.
            if source_date in seen_source_dates:
                continue
            seen_source_dates.add(source_date)
            row["source_close_date"] = pd.Timestamp(target.dates[prior])

            own5 = _past_window(target, prior, 5)
            own20 = _past_window(target, prior, 20)
            own63 = _past_window(target, prior, 63)
            if own5 is not None:
                row["own_return_h5"] = float(own5.sum())
            if own20 is not None:
                row["own_return_h20"] = float(own20.sum())
            if own63 is not None:
                row["own_rv63"] = float(np.std(own63, ddof=1))

            # External return over the exact same latest close-to-close interval.
            interval_key = (str(target.dates[prior - 1]), str(target.dates[prior]))
            row["external_exact_interval_return"] = source_intervals.get(interval_key, np.nan)

            for horizon in HORIZONS:
                value, end_date, status = _future_label(target, future, prior, horizon)
                row[f"future_return_h{horizon}"] = value
                row[f"target_end_close_date_h{horizon}"] = end_date
                row[f"target_status_h{horizon}"] = status
            records.append(row)

    panel = pd.DataFrame.from_records(records)
    if panel.empty:
        raise RuntimeError("H6 baseline feature/target panel is empty")
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    for horizon in HORIZONS:
        panel[f"target_end_close_date_h{horizon}"] = pd.to_datetime(
            panel[f"target_end_close_date_h{horizon}"]
        )
    return panel.sort_values(["instrument_id", "decision_date"]).reset_index(drop=True)


def robust_scale_train_test(
    x_train: np.ndarray, x_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Median/IQR scaling fitted on training data only."""
    train = np.asarray(x_train, dtype=float)
    test = np.asarray(x_test, dtype=float)
    if train.ndim != 2 or test.ndim != 2 or train.shape[1] != test.shape[1]:
        raise ValueError("Train/test feature matrices must be 2D with equal columns")
    center = np.median(train, axis=0)
    q25, q75 = np.quantile(train, [0.25, 0.75], axis=0)
    scale = q75 - q25
    fallback = np.std(train, axis=0, ddof=1) if len(train) > 1 else np.ones(train.shape[1])
    scale = np.where(scale > 1e-12, scale, fallback)
    scale = np.where(scale > 1e-12, scale, 1.0)
    return (train - center) / scale, (test - center) / scale


def nearest_neighbor_indices(
    x_train: np.ndarray, x_query: np.ndarray, k: int = K_NEIGHBORS
) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic Euclidean k-NN; query is excluded from train by fold construction."""
    train = np.asarray(x_train, dtype=float)
    query = np.asarray(x_query, dtype=float).reshape(-1)
    if train.ndim != 2 or train.shape[1] != len(query):
        raise ValueError("Feature dimensions do not match")
    if k < 1 or len(train) < k:
        raise ValueError(f"Need at least k={k} training rows, got {len(train)}")
    distances = np.sqrt(np.sum(np.square(train - query), axis=1))
    # Stable ties resolve chronologically because train is sorted by decision_date.
    indices = np.argsort(distances, kind="stable")[:k]
    return indices, distances[indices]


def _quintile_labels(values: np.ndarray, train_cutoffs: np.ndarray) -> np.ndarray:
    return np.searchsorted(np.asarray(train_cutoffs, dtype=float), values, side="right").astype(int)


def run_matching_walk_forward(
    panel: pd.DataFrame,
    k_neighbors: int = K_NEIGHBORS,
    min_train_rows: int = MIN_TRAIN_ROWS,
) -> pd.DataFrame:
    """Monthly expanding-origin matching; every training label ends before fold start."""
    predictions: list[dict] = []
    features = list(FEATURE_COLUMNS)

    for target_id, ticker_panel in panel.groupby("instrument_id", sort=True):
        ticker_panel = ticker_panel.sort_values("decision_date").copy()
        ticker_panel["fold_month"] = ticker_panel.decision_date.dt.to_period("M")
        for horizon in HORIZONS:
            target_col = f"future_return_h{horizon}"
            end_col = f"target_end_close_date_h{horizon}"
            valid = (
                np.isfinite(ticker_panel[features].to_numpy(dtype=float)).all(axis=1)
                & np.isfinite(ticker_panel[target_col].to_numpy(dtype=float))
                & ticker_panel[end_col].notna().to_numpy()
            )
            usable = ticker_panel.loc[valid].copy()
            if usable.empty:
                continue
            for month in sorted(usable.fold_month.unique()):
                test = usable.loc[usable.fold_month.eq(month)].copy()
                if test.empty:
                    continue
                cutoff = pd.Timestamp(test.decision_date.min())
                train = usable.loc[
                    usable.decision_date.lt(cutoff) & usable[end_col].lt(cutoff)
                ].copy()
                if len(train) < max(min_train_rows, k_neighbors):
                    continue

                x_train_raw = train[features].to_numpy(dtype=float)
                x_test_raw = test[features].to_numpy(dtype=float)
                x_train, x_test = robust_scale_train_test(x_train_raw, x_test_raw)
                y_train = train[target_col].to_numpy(dtype=float)
                cutoffs = np.quantile(y_train, [0.2, 0.4, 0.6, 0.8])
                train_classes = _quintile_labels(y_train, cutoffs)

                for row_idx, (_, test_row) in enumerate(test.iterrows()):
                    neighbor_idx, distances = nearest_neighbor_indices(
                        x_train, x_test[row_idx], k_neighbors
                    )
                    neighbor_returns = y_train[neighbor_idx]
                    neighbor_classes = train_classes[neighbor_idx]
                    probabilities = np.bincount(
                        neighbor_classes, minlength=5
                    ).astype(float) / float(k_neighbors)
                    p_up = float(np.mean(neighbor_returns > 0.0))
                    p_down = float(np.mean(neighbor_returns <= 0.0))
                    actual = float(test_row[target_col])
                    actual_class = int(_quintile_labels(np.asarray([actual]), cutoffs)[0])
                    result = {
                        "instrument_id": target_id,
                        "horizon": horizon,
                        "decision_date": test_row.decision_date,
                        "source_close_date": test_row.source_close_date,
                        "target_end_close_date": test_row[end_col],
                        "actual_return": actual,
                        "actual_direction": int(actual > 0.0),
                        "actual_quintile": actual_class,
                        "predicted_median_return": float(np.median(neighbor_returns)),
                        "predicted_p_up": p_up,
                        "predicted_p_non_positive": p_down,
                        "predicted_quintile": int(np.argmax(probabilities)),
                        "neighbor_count": int(k_neighbors),
                        "mean_neighbor_distance": float(np.mean(distances)),
                        "train_n": int(len(train)),
                        "train_max_target_end_date": pd.Timestamp(train[end_col].max()),
                        "fold_month": str(month),
                    }
                    for q in range(5):
                        result[f"p_quintile_{q}"] = float(probabilities[q])
                    predictions.append(result)

    result = pd.DataFrame(predictions)
    if result.empty:
        # Preserve diagnostics even when strict feature coverage or history leaves
        # no inferentially usable OOS origins.
        return pd.DataFrame(columns=[
            "instrument_id", "horizon", "decision_date", "source_close_date",
            "target_end_close_date", "actual_return", "actual_direction",
            "actual_quintile", "predicted_median_return", "predicted_p_up",
            "predicted_p_non_positive", "predicted_quintile", "neighbor_count",
            "mean_neighbor_distance", "train_n", "train_max_target_end_date",
            "fold_month", *[f"p_quintile_{q}" for q in range(5)],
        ])
    for column in (
        "decision_date", "source_close_date", "target_end_close_date",
        "train_max_target_end_date",
    ):
        result[column] = pd.to_datetime(result[column])
    if not (result["train_max_target_end_date"] < result["decision_date"]).all():
        raise AssertionError("Training target leakage: a train label reaches the OOS origin")
    return result.sort_values(
        ["instrument_id", "horizon", "decision_date"]
    ).reset_index(drop=True)


def evaluate_matching(predictions: pd.DataFrame) -> pd.DataFrame:
    """Descriptive OOS metrics; no significance tests or model-survival claims."""
    if predictions.empty:
        return pd.DataFrame(columns=[
            "instrument_id", "horizon", "n_oos", "median_return_mae",
            "median_return_rmse", "direction_brier",
            "direction_accuracy_at_0_5", "quintile_log_loss",
            "quintile_accuracy", "mean_neighbor_distance", "mean_train_n",
        ])
    rows: list[dict] = []
    for (ticker, horizon), group in predictions.groupby(
        ["instrument_id", "horizon"], sort=True
    ):
        y = group.actual_return.to_numpy(dtype=float)
        median = group.predicted_median_return.to_numpy(dtype=float)
        p_up = np.clip(group.predicted_p_up.to_numpy(dtype=float), 1e-12, 1 - 1e-12)
        direction = group.actual_direction.to_numpy(dtype=int)
        q_probs = np.clip(
            group[[f"p_quintile_{q}" for q in range(5)]].to_numpy(dtype=float),
            1e-12, 1.0,
        )
        q_probs = q_probs / q_probs.sum(axis=1, keepdims=True)
        q_actual = group.actual_quintile.to_numpy(dtype=int)
        q_pred = group.predicted_quintile.to_numpy(dtype=int)
        rows.append({
            "instrument_id": ticker,
            "horizon": int(horizon),
            "n_oos": int(len(group)),
            "median_return_mae": float(np.mean(np.abs(y - median))),
            "median_return_rmse": float(np.sqrt(np.mean(np.square(y - median)))),
            "direction_brier": float(np.mean(np.square(p_up - direction))),
            "direction_accuracy_at_0_5": float(
                np.mean((p_up >= 0.5) == (direction == 1))
            ),
            "quintile_log_loss": float(
                -np.mean(np.log(q_probs[np.arange(len(q_actual)), q_actual]))
            ),
            "quintile_accuracy": float(np.mean(q_pred == q_actual)),
            "mean_neighbor_distance": float(group.mean_neighbor_distance.mean()),
            "mean_train_n": float(group.train_n.mean()),
        })
    return pd.DataFrame(rows)


def build_random_top5_benchmark(
    panel: pd.DataFrame, seed: int = RANDOM_SEED, top_n: int = RANDOM_TOP_N
) -> pd.DataFrame:
    """One reproducible random cross-sectional TOP-N draw per date/horizon.

    Eligibility uses only a target close available by the decision date, never features or future-label availability.
    Missing realized outcomes among selected names remain missing in the audit row.
    """
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    # Random selection is independent of the matching feature set. Eligibility
    # requires only a usable target close known at the decision date.
    eligible_panel = panel.loc[panel["source_close_date"].notna()].copy()
    for horizon in HORIZONS:
        target_col = f"future_return_h{horizon}"
        for decision, group in eligible_panel.groupby("decision_date", sort=True):
            group = group.sort_values("instrument_id")
            if len(group) < top_n:
                continue
            selected_positions = rng.choice(len(group), size=top_n, replace=False)
            selected = group.iloc[np.sort(selected_positions)]
            realized = selected[target_col].dropna().to_numpy(dtype=float)
            rows.append({
                "decision_date": pd.Timestamp(decision),
                "horizon": horizon,
                "eligible_tickers_at_decision": int(len(group)),
                "selected_tickers": ";".join(selected.instrument_id.astype(str)),
                "random_top_n": int(top_n),
                "realized_n": int(len(realized)),
                "mean_selected_future_return": (
                    float(np.mean(realized)) if len(realized) else np.nan
                ),
                "median_selected_future_return": (
                    float(np.median(realized)) if len(realized) else np.nan
                ),
            })
    return pd.DataFrame(rows)

def write_report(
    path: Path,
    panel: pd.DataFrame,
    predictions: pd.DataFrame,
    metrics: pd.DataFrame,
    random_benchmark: pd.DataFrame,
    k_neighbors: int,
    min_train_rows: int,
) -> None:
    lines = [
        "# H6 Phase 1 — Matching and random TOP-5 baselines",
        "",
        "**Status:** execution report generated by the local run script.",
        "",
        "## Frozen implementation",
        "",
        f"- Targets: {len(TARGET_IDS)} instruments; horizons H5/H20; per-ticker matching.",
        f"- Matching vector: {', '.join(FEATURE_COLUMNS)}.",
        "- External coordinate: one fixed EDA-approved source per target, exact same one-observation close-to-close interval; no forward-fill.",
        "- Distance: Euclidean after train-only median/IQR scaling.",
        f"- Neighbors: fixed k={k_neighbors}; folds require at least {min_train_rows} eligible training rows.",
        "- Walk-forward: monthly expanding folds; every training target end is strictly before the first OOS decision date in the fold.",
        "- Conditional outputs: median return, empirical up/down probabilities and train-fold quintile probabilities.",
        "- Random TOP-5: one deterministic draw per decision date/horizon from the target universe with a usable target close known by decision date; matching-feature availability and future-label availability do not affect selection.",
        "",
        "## Availability",
        "",
        f"- Feature/label panel rows: {len(panel):,}.",
        f"- Matching OOS forecasts: {len(predictions):,}.",
        f"- Random TOP-5 date/horizon draws: {len(random_benchmark):,}.",
        "",
        "## Matching OOS metrics",
        "",
        metrics.to_string(index=False) if not metrics.empty else "No metric rows.",
        "",
        "Metrics are descriptive. No hypothesis tests, multiplicity correction, portfolio metrics, or survival verdicts are produced in this phase.",
        "",
        "## Interpretation boundary",
        "",
        "Random TOP-5 is a chance reference, not a separately trained model and not a statistical test. Matching is one conditional historical-analogue model, not several variants. OOS metrics do not establish an investable strategy.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_baselines(
    input_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUTPUT,
    k_neighbors: int = K_NEIGHBORS,
    min_train_rows: int = MIN_TRAIN_ROWS,
    random_seed: int = RANDOM_SEED,
) -> dict[str, Path]:
    metadata, series = _read_sqlite_series(input_db)
    decision_dates = _load_decision_dates(decision_panel_db, metadata)
    panel = build_feature_target_panel(series, decision_dates)
    predictions = run_matching_walk_forward(
        panel, k_neighbors=k_neighbors, min_train_rows=min_train_rows
    )
    metrics = evaluate_matching(predictions)
    random_benchmark = build_random_top5_benchmark(
        panel, seed=random_seed, top_n=RANDOM_TOP_N
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "predictions": output_dir / "matching_oos_predictions.csv",
        "metrics": output_dir / "matching_metrics.csv",
        "random": output_dir / "random_top5_benchmark.csv",
        "panel_diagnostics": output_dir / "feature_availability.csv",
        "metadata": output_dir / "run_metadata.json",
        "report": output_dir / "report.md",
    }
    predictions.to_csv(paths["predictions"], index=False)
    metrics.to_csv(paths["metrics"], index=False)
    random_benchmark.to_csv(paths["random"], index=False)

    panel = panel.copy()
    panel["matching_vector_valid"] = np.isfinite(
        panel[list(FEATURE_COLUMNS)].to_numpy(dtype=float)
    ).all(axis=1)
    availability = panel.groupby("instrument_id").agg(
        panel_rows=("decision_date", "size"),
        valid_matching_rows=("matching_vector_valid", "sum"),
    ).reset_index()
    availability.to_csv(paths["panel_diagnostics"], index=False)

    run_metadata = {
        "stage": "H6_PHASE1_BASELINES",
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "targets": list(TARGET_IDS),
        "external_source_map": EXTERNAL_SOURCE,
        "horizons": list(HORIZONS),
        "features": list(FEATURE_COLUMNS),
        "k_neighbors": int(k_neighbors),
        "min_train_rows": int(min_train_rows),
        "random_top_n": RANDOM_TOP_N,
        "random_seed": int(random_seed),
        "decision_date_count": int(len(decision_dates)),
        "panel_rows": int(len(panel)),
        "matching_oos_rows": int(len(predictions)),
        "random_benchmark_rows": int(len(random_benchmark)),
        "inference": "DESCRIPTIVE_ONLY_NO_HYPOTHESIS_TESTS",
    }
    paths["metadata"].write_text(
        json.dumps(run_metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    write_report(
        paths["report"], panel, predictions, metrics, random_benchmark,
        k_neighbors, min_train_rows,
    )
    return paths
