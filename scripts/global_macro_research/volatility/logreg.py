from __future__ import annotations

import argparse
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, brier_score_loss,
    confusion_matrix, log_loss, matthews_corrcoef,
    precision_score, recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_DECISION_DB = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h3_a_logreg"
ASSETS = {
    "IMOEX": "IMOEX", "BTC": "BTCUSDT_SPOT", "ETH": "ETHUSDT_SPOT",
    "NASDAQ100": "NASDAQ100_INDEX", "SP500": "SP500_INDEX",
    "COPPER": "COPPER_FUT_YAHOO", "BRENT": "BRENT_FUT_YAHOO",
    "GOLD": "GOLD_FUT_YAHOO", "RGBI": "RGBI", "CNYRUB": "CNYRUB_TOM",
}
ASSET_IDS = tuple(ASSETS.values())
HORIZONS = (5, 20)
NUMERIC_FEATURES = (
    "abs_return_1", "squared_return_1", "log_rv_5", "log_rv_20",
    "log_rv_63", "rv_ratio_5_20", "rv_ratio_20_63",
)
C_GRID = (0.01, 0.1, 1.0, 10.0)
EPSILON = 1e-12
PROCESSING_VERSION = "2026-12-09-fast-pass-v4"
VENDOR_STATUS = {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}


@dataclass
class InstrumentSeries:
    instrument_id: str
    dates: np.ndarray
    closes: np.ndarray
    segments: np.ndarray
    returns: np.ndarray
    statuses: np.ndarray


def load_processed(path: Path) -> tuple[dict, dict[str, InstrumentSeries], np.ndarray]:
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
        placeholders = ",".join("?" for _ in ASSET_IDS)
        available = {
            row[0] for row in conn.execute(
                f"SELECT DISTINCT instrument_id FROM observations WHERE instrument_id IN ({placeholders})",
                ASSET_IDS,
            )
        }
        missing = sorted(set(ASSET_IDS) - available)
        if missing:
            raise RuntimeError(f"Tradable instruments missing from processed DB: {missing}")
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, close, status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            ASSET_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[str, list] = {iid: [] for iid in ASSET_IDS}
    for row in rows:
        grouped[row["instrument_id"]].append(dict(row))

    series: dict[str, InstrumentSeries] = {}
    all_dates = []
    for iid in ASSET_IDS:
        raw = grouped[iid]
        all_dates.extend(r["observation_date"] for r in raw)
        usable = [r for r in raw if r["status"] == "USABLE" and r["close"] is not None]
        dates = np.asarray([r["observation_date"] for r in usable], dtype="datetime64[D]")
        closes = np.asarray([r["close"] for r in usable], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
        returns = np.full(len(usable), np.nan, dtype=float)
        if len(usable) > 1:
            same_segment = segments[1:] == segments[:-1]
            positive = (closes[1:] > 0) & (closes[:-1] > 0)
            valid = same_segment & positive
            idx = np.flatnonzero(valid) + 1
            returns[idx] = np.log(closes[idx] / closes[idx - 1])
        series[iid] = InstrumentSeries(
            iid, dates, closes, segments, returns,
            np.asarray([r["status"] for r in usable], dtype=object),
        )
    decision_dates = np.unique(np.asarray(all_dates, dtype="datetime64[D]"))
    return metadata, series, decision_dates



def load_decision_dates(path: Path, processed_metadata: dict) -> np.ndarray:
    """Use the canonical PIT decision calendar and reject a stale/mismatched panel."""
    if not path.exists():
        raise FileNotFoundError(f"Decision panel SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        expected = {
            "source_processing_version": processed_metadata.get("processing_version"),
            "source_inventory_fingerprint": processed_metadata.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": processed_metadata.get("sample_upper_bound_inclusive"),
        }
        mismatches = {
            key: (metadata.get(key), value)
            for key, value in expected.items()
            if value is not None and metadata.get(key) != value
        }
        if mismatches:
            raise RuntimeError(f"Decision panel does not match processed database: {mismatches}")
        rows = conn.execute("SELECT decision_date FROM decision_points ORDER BY decision_date").fetchall()
    finally:
        conn.close()
    if not rows:
        raise RuntimeError("Decision panel contains no decision_points")
    return np.asarray([row["decision_date"] for row in rows], dtype="datetime64[D]")


def _window_rv(returns: np.ndarray, end_index: int, window: int) -> float | None:
    start = end_index - window + 1
    if start < 1:
        return None
    values = returns[start : end_index + 1]
    if len(values) != window or not np.isfinite(values).all():
        return None
    return float(np.dot(values, values))


def build_feature_target_panel(
    series: dict[str, InstrumentSeries], decision_dates: np.ndarray
) -> pd.DataFrame:
    """Build PIT features and forward labels from close paths, never cumulative returns."""
    records = []
    for iid in ASSET_IDS:
        s = series[iid]
        for decision_date in decision_dates:
            prior = int(np.searchsorted(s.dates, decision_date, side="left") - 1)
            future = int(np.searchsorted(s.dates, decision_date, side="left"))
            base = {
                "decision_date": pd.Timestamp(decision_date),
                "instrument_id": iid,
                "feature_status": "OK",
                "target_status_h5": "OK",
                "target_status_h20": "OK",
                "source_close_date": None,
                "target_start_close_date_h5": None,
                "target_end_close_date_h5": None,
                "target_start_close_date_h20": None,
                "target_end_close_date_h20": None,
            }
            for h in HORIZONS:
                base[f"rv_past_{h}"] = np.nan
                base[f"rv_future_{h}"] = np.nan
                base[f"target_{h}"] = np.nan
            for name in NUMERIC_FEATURES:
                base[name] = np.nan

            if prior < 0:
                base["feature_status"] = "NO_PRIOR_CLOSE"
                for h in HORIZONS:
                    base[f"target_status_h{h}"] = "NO_PRIOR_ANCHOR"
                records.append(base)
                continue

            base["source_close_date"] = pd.Timestamp(s.dates[prior])
            for h in HORIZONS:
                base[f"rv_past_{h}"] = _window_rv(s.returns, prior, h)
            rv5 = _window_rv(s.returns, prior, 5)
            rv20 = _window_rv(s.returns, prior, 20)
            rv63 = _window_rv(s.returns, prior, 63)
            if rv5 is None or rv20 is None or rv63 is None:
                base["feature_status"] = "INSUFFICIENT_OR_BROKEN_63_RETURN_HISTORY"
            else:
                last_return = float(s.returns[prior])
                base.update({
                    "abs_return_1": abs(last_return),
                    "squared_return_1": last_return * last_return,
                    "log_rv_5": float(np.log(rv5 + EPSILON)),
                    "log_rv_20": float(np.log(rv20 + EPSILON)),
                    "log_rv_63": float(np.log(rv63 + EPSILON)),
                    "rv_ratio_5_20": float(np.log((rv5 + EPSILON) / (rv20 + EPSILON))),
                    "rv_ratio_20_63": float(np.log((rv20 + EPSILON) / (rv63 + EPSILON))),
                })

            for h in HORIZONS:
                end = future + h - 1
                if future >= len(s.dates) or end >= len(s.dates):
                    base[f"target_status_h{h}"] = "NO_FUTURE_HORIZON"
                    continue
                future_returns = s.returns[future : future + h]
                if len(future_returns) != h or not np.isfinite(future_returns).all():
                    base[f"target_status_h{h}"] = "CONTINUITY_BREAK_OR_INVALID_RETURN"
                    continue
                if s.segments[prior] != s.segments[end]:
                    base[f"target_status_h{h}"] = "CONTINUITY_BREAK"
                    continue
                rv_future = float(np.dot(future_returns, future_returns))
                rv_past = base[f"rv_past_{h}"]
                if rv_past is None or not np.isfinite(rv_past):
                    base[f"target_status_h{h}"] = "INSUFFICIENT_PAST_TARGET_WINDOW"
                    continue
                base[f"rv_future_{h}"] = rv_future
                base[f"target_{h}"] = int(rv_future > rv_past)
                base[f"target_start_close_date_h{h}"] = pd.Timestamp(s.dates[prior])
                base[f"target_end_close_date_h{h}"] = pd.Timestamp(s.dates[end])
                if iid in VENDOR_STATUS:
                    base[f"target_status_h{h}"] = "VENDOR_CONTINUOUS_ASSUMPTION"
            records.append(base)

    panel = pd.DataFrame.from_records(records)
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    # A market may be closed for several calendar decision dates. The same last-known
    # close then produces an identical feature/target interval. Keep only the first
    # decision state after each new close so stale repeats do not overweight that asset.
    panel = panel.sort_values(["instrument_id", "decision_date"])
    panel = panel.drop_duplicates(subset=["instrument_id", "source_close_date"], keep="first")
    panel = panel.reset_index(drop=True)
    for h in HORIZONS:
        for col in (f"target_start_close_date_h{h}", f"target_end_close_date_h{h}"):
            panel[col] = pd.to_datetime(panel[col])
    return panel


def _make_pipeline(c_value: float) -> Pipeline:
    transformer = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), list(NUMERIC_FEATURES)),
            ("instrument", OneHotEncoder(handle_unknown="ignore", drop="first"), ["instrument_id"]),
        ],
        remainder="drop",
    )
    return Pipeline([
        ("preprocess", transformer),
        ("model", LogisticRegression(
            C=float(c_value), solver="lbfgs", fit_intercept=True,
            class_weight=None, max_iter=2000, random_state=17,
        )),
    ])


def _sample_weights(frame: pd.DataFrame, mode: str) -> np.ndarray:
    if mode == "natural_rows":
        return np.ones(len(frame), dtype=float)
    counts = frame.groupby("instrument_id")["instrument_id"].transform("count").to_numpy(float)
    weights = 1.0 / counts
    return weights / weights.mean()


def _fit(frame: pd.DataFrame, c_value: float, weight_mode: str) -> Pipeline:
    model = _make_pipeline(c_value)
    model.fit(
        frame[[*NUMERIC_FEATURES, "instrument_id"]],
        frame["target"].astype(int),
        model__sample_weight=_sample_weights(frame, weight_mode),
    )
    return model


def _purged_training(
    frame: pd.DataFrame, validation_start: pd.Timestamp, rolling_years: int | None = None
) -> pd.DataFrame:
    mask = (
        (frame["decision_date"] < validation_start)
        & (frame["target_end_close_date"] < validation_start)
    )
    if rolling_years is not None:
        mask &= frame["decision_date"] >= validation_start - pd.DateOffset(years=rolling_years)
    return frame.loc[mask].copy()


def _score_probability(y: np.ndarray, p: np.ndarray, weights: np.ndarray) -> float:
    return float(np.average((p - y) ** 2, weights=weights))


def _select_c(
    train: pd.DataFrame, weight_mode: str, rolling_years: int | None, min_train_rows: int
) -> tuple[float, str]:
    """Select C on one contiguous, three-month chronological validation block."""
    months = sorted(train["decision_date"].dt.to_period("M").unique())
    if len(months) < 4:
        return 1.0, "C_SELECTION_FALLBACK_TOO_FEW_MONTHS"
    validation_months = months[-3:]
    validation_start = validation_months[0].start_time
    validation = train.loc[
        train["decision_date"].dt.to_period("M").isin(validation_months)
    ].copy()
    subtrain = _purged_training(train, validation_start, rolling_years)
    if len(subtrain) < min_train_rows or subtrain["target"].nunique() < 2:
        return 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INNER_TRAIN"
    if len(validation) == 0 or validation["target"].nunique() < 2:
        return 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INNER_VALIDATION"
    scores: dict[float, float] = {}
    for c_value in C_GRID:
        try:
            model = _fit(subtrain, c_value, weight_mode)
            p = model.predict_proba(validation[[*NUMERIC_FEATURES, "instrument_id"]])[:, 1]
            scores[c_value] = _score_probability(
                validation["target"].to_numpy(int), p,
                _sample_weights(validation, weight_mode),
            )
        except (ValueError, FloatingPointError):
            continue
    if not scores:
        return 1.0, "C_SELECTION_FALLBACK_NO_VALID_INNER_FIT"
    selected = min(scores, key=lambda c: (scores[c], c))
    return float(selected), "THREE_MONTH_CHRONOLOGICAL_VALIDATION_BRIER"


def _metrics(frame: pd.DataFrame) -> dict:
    y = frame["actual_class"].to_numpy(int)
    p = np.clip(frame["prob_increase"].to_numpy(float), 1e-8, 1 - 1e-8)
    pred = (p >= 0.5).astype(int)
    cm = confusion_matrix(y, pred, labels=[0, 1])
    bins = np.linspace(0.0, 1.0, 11)
    calibration_error = 0.0
    for left, right in zip(bins[:-1], bins[1:]):
        mask = (p >= left) & (p < right if right < 1.0 else p <= right)
        if mask.any():
            calibration_error += float(mask.mean()) * abs(float(y[mask].mean()) - float(p[mask].mean()))
    p_rank = pd.Series(p).rank(method="average").to_numpy(float)
    y_rank = pd.Series(y).rank(method="average").to_numpy(float)
    association_rho = float(np.corrcoef(p_rank, y_rank)[0, 1]) if np.std(p_rank) and np.std(y_rank) else np.nan
    return {
        "n": int(len(frame)),
        "positive_rate": float(np.mean(y)),
        "mean_probability": float(np.mean(p)),
        "calibration_error_10bin": float(calibration_error),
        "association_spearman_rho": association_rho,
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, p, labels=[0, 1])),
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)) if len(np.unique(y)) == 2 else np.nan,
        "mcc": float(matthews_corrcoef(y, pred)) if len(np.unique(y)) == 2 else np.nan,
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "tn": int(cm[0, 0]), "fp": int(cm[0, 1]),
        "fn": int(cm[1, 0]), "tp": int(cm[1, 1]),
    }


def _block_bootstrap_intervals(
    frame: pd.DataFrame, repetitions: int = 300,
    block_days: int = 40, seed: int = 17,
) -> dict[str, tuple[float, float]]:
    metric_names = ("brier", "log_loss", "balanced_accuracy", "mcc")
    ordered = frame.sort_values("decision_date").reset_index(drop=True)
    date_codes, unique_dates = pd.factorize(ordered["decision_date"], sort=True)
    n_dates = len(unique_dates)
    if n_dates < max(30, block_days * 2):
        return {name: (np.nan, np.nan) for name in metric_names}
    groups = [np.flatnonzero(date_codes == i) for i in range(n_dates)]
    y_all = ordered["actual_class"].to_numpy(int)
    p_all = np.clip(ordered["prob_increase"].to_numpy(float), 1e-8, 1 - 1e-8)
    rng = np.random.default_rng(seed)
    values = {name: [] for name in metric_names}
    blocks_needed = int(np.ceil(n_dates / block_days))
    offsets = np.arange(block_days)
    for _ in range(repetitions):
        date_indices = np.concatenate([
            (int(rng.integers(0, n_dates)) + offsets) % n_dates
            for _ in range(blocks_needed)
        ])[:n_dates]
        row_indices = np.concatenate([groups[i] for i in date_indices])
        y = y_all[row_indices]
        p = p_all[row_indices]
        pred = p >= 0.5
        brier = float(np.mean((p - y) ** 2))
        logloss = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
        positives = y == 1
        negatives = ~positives
        tpr = float(np.mean(pred[positives])) if positives.any() else np.nan
        tnr = float(np.mean(~pred[negatives])) if negatives.any() else np.nan
        balanced = float((tpr + tnr) / 2.0) if positives.any() and negatives.any() else np.nan
        tp = int(np.sum(pred & positives)); fp = int(np.sum(pred & negatives))
        fn = int(np.sum((~pred) & positives)); tn = int(np.sum((~pred) & negatives))
        denom = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        mcc = float((tp * tn - fp * fn) / denom) if denom and positives.any() and negatives.any() else np.nan
        for name, value in zip(metric_names, (brier, logloss, balanced, mcc)):
            if np.isfinite(value):
                values[name].append(value)
    return {
        name: tuple(np.quantile(sample, [0.025, 0.975]).astype(float)) if sample else (np.nan, np.nan)
        for name, sample in values.items()
    }


def _permutation_pvalue(
    frame: pd.DataFrame, permutations: int = 499, min_shift: int = 40, seed: int = 17
) -> float:
    """Circular-shift test of temporal alignment; no forecast baseline is fitted."""
    ordered = frame.sort_values("decision_date")
    p = ordered["prob_increase"].to_numpy(float)
    y = ordered["actual_class"].to_numpy(int)
    n = len(y)
    if n < 2 * min_shift + 20 or np.std(p) == 0 or np.std(y) == 0:
        return np.nan
    p_rank = pd.Series(p).rank(method="average").to_numpy(float)
    y_rank = pd.Series(y).rank(method="average").to_numpy(float)
    observed = float(np.corrcoef(p_rank, y_rank)[0, 1])
    rng = np.random.default_rng(seed)
    exceed = 0
    for _ in range(permutations):
        shift = int(rng.integers(min_shift, n - min_shift))
        statistic = float(np.corrcoef(np.roll(p_rank, shift), y_rank)[0, 1])
        if statistic >= observed:
            exceed += 1
    return (exceed + 1) / (permutations + 1)


def _holm(p_values: Iterable[float], family_size: int = 20) -> list[float]:
    values = np.asarray(list(p_values), dtype=float)
    out = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    if not len(valid):
        return out.tolist()
    order = valid[np.argsort(values[valid])]
    m = max(int(family_size), len(order))
    adjusted = np.maximum.accumulate([(m - i) * values[idx] for i, idx in enumerate(order)])
    for idx, value in zip(order, adjusted):
        out[idx] = min(1.0, float(value))
    return out.tolist()


def run_experiment(
    input_db: Path = DEFAULT_DB, output_dir: Path = DEFAULT_OUT,
    min_train_years: int = 3, rolling_years: int = 5,
    min_train_rows: int = 500, bootstrap_repetitions: int = 300,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
) -> dict:
    metadata, series, _ = load_processed(input_db)
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    panel = build_feature_target_panel(series, decision_dates)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel_path = output_dir / "feature_target_panel.csv"
    panel.to_csv(panel_path, index=False)

    all_predictions = []
    fold_rows = []
    coverage_rows = []
    for horizon in HORIZONS:
        status_col = f"target_status_h{horizon}"
        end_col = f"target_end_close_date_h{horizon}"
        start_col = f"target_start_close_date_h{horizon}"
        frame = panel.loc[
            (panel["feature_status"] == "OK")
            & panel[status_col].isin(["OK", "VENDOR_CONTINUOUS_ASSUMPTION"])
            & panel[f"target_{horizon}"].notna()
        ].copy()
        frame = frame.rename(columns={
            f"target_{horizon}": "target",
            end_col: "target_end_close_date",
            start_col: "target_start_close_date",
        })
        frame["target"] = frame["target"].astype(int)
        for iid in ASSET_IDS:
            sub = frame[frame["instrument_id"] == iid]
            raw_sub = panel[panel["instrument_id"] == iid]
            feature_counts = raw_sub["feature_status"].value_counts().to_dict()
            target_counts = raw_sub[status_col].value_counts().to_dict()
            coverage_rows.append({
                "horizon": horizon, "instrument_id": iid,
                "decision_rows": int(len(raw_sub)),
                "feature_valid_rows": int((raw_sub["feature_status"] == "OK").sum()),
                "target_valid_rows": int(raw_sub[status_col].isin(["OK", "VENDOR_CONTINUOUS_ASSUMPTION"]).sum()),
                "model_eligible_rows": int(len(sub)),
                "feature_status_counts": json.dumps(feature_counts, ensure_ascii=False, sort_keys=True),
                "target_status_counts": json.dumps(target_counts, ensure_ascii=False, sort_keys=True),
                "first_valid_date": sub["decision_date"].min().date().isoformat() if len(sub) else None,
                "last_valid_date": sub["decision_date"].max().date().isoformat() if len(sub) else None,
                "positive_rate": float(sub["target"].mean()) if len(sub) else np.nan,
            })
        first_dates = frame.groupby("instrument_id")["decision_date"].min()
        if len(first_dates) < len(ASSET_IDS):
            raise RuntimeError(f"H{horizon}: at least one instrument has no valid examples")
        first_oos = max(first_dates) + pd.DateOffset(years=min_train_years)
        first_month = first_oos.to_period("M").start_time
        last_month = frame["decision_date"].max().to_period("M")
        months = pd.period_range(first_month.to_period("M"), last_month, freq="M")
        initial_train = _purged_training(frame, months[0].start_time, None)
        if len(initial_train) < min_train_rows or initial_train["target"].nunique() < 2:
            selected_c, c_status = 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INITIAL_TRAIN"
        else:
            selected_c, c_status = _select_c(initial_train, "equal_asset", None, min_train_rows)

        for month in months:
            test_start = month.start_time
            test_end = (month + 1).start_time
            test = frame.loc[
                (frame["decision_date"] >= test_start)
                & (frame["decision_date"] < test_end)
            ].copy()
            for wf_scheme, rolling in (("expanding", None), ("rolling_5y", rolling_years)):
                for weight_mode in ("equal_asset", "natural_rows"):
                    train = _purged_training(frame, test_start, rolling)
                    if len(train) < min_train_rows or train["target"].nunique() < 2 or test.empty:
                        fold_rows.append({
                            "horizon": horizon, "wf_scheme": wf_scheme,
                            "weight_scheme": weight_mode, "fold_month": str(month),
                            "train_rows": len(train), "test_rows": len(test),
                            "fold_status": "SKIPPED_INSUFFICIENT_TRAIN_OR_TEST",
                        })
                        continue
                    try:
                        model = _fit(train, selected_c, weight_mode)
                        probabilities = model.predict_proba(
                            test[[*NUMERIC_FEATURES, "instrument_id"]]
                        )[:, 1]
                    except (ValueError, FloatingPointError) as exc:
                        fold_rows.append({
                            "horizon": horizon, "wf_scheme": wf_scheme,
                            "weight_scheme": weight_mode, "fold_month": str(month),
                            "train_rows": len(train), "test_rows": len(test),
                            "fold_status": f"MODEL_FIT_FAILED:{type(exc).__name__}",
                        })
                        continue
                    prediction = test[[
                        "decision_date", "instrument_id", "target", f"rv_past_{horizon}",
                        f"rv_future_{horizon}", "target_start_close_date", "target_end_close_date",
                        "feature_status", status_col,
                    ]].copy()
                    prediction = prediction.rename(columns={
                        "target": "actual_class",
                        f"rv_past_{horizon}": "rv_past",
                        f"rv_future_{horizon}": "rv_future",
                        status_col: "target_status",
                    })
                    prediction["horizon"] = horizon
                    prediction["wf_scheme"] = wf_scheme
                    prediction["weight_scheme"] = weight_mode
                    prediction["prob_increase"] = probabilities
                    prediction["predicted_class"] = (probabilities >= 0.5).astype(int)
                    prediction["selected_C"] = selected_c
                    prediction["C_selection_status"] = c_status
                    prediction["fold_month"] = str(month)
                    prediction["vendor_assumption"] = prediction["target_status"].eq("VENDOR_CONTINUOUS_ASSUMPTION")
                    all_predictions.append(prediction)
                    fold_rows.append({
                        "horizon": horizon, "wf_scheme": wf_scheme,
                        "weight_scheme": weight_mode, "fold_month": str(month),
                        "train_rows": len(train), "test_rows": len(test),
                        "train_start": train["decision_date"].min().date().isoformat(),
                        "train_end_decision_date": train["decision_date"].max().date().isoformat(),
                        "test_start": test_start.date().isoformat(),
                        "test_end_exclusive": test_end.date().isoformat(),
                        "selected_C": selected_c, "C_selection_status": c_status,
                        "fold_status": "OK",
                    })

    predictions = pd.concat(all_predictions, ignore_index=True) if all_predictions else pd.DataFrame()
    folds = pd.DataFrame(fold_rows)
    coverage = pd.DataFrame(coverage_rows)
    predictions_path = output_dir / "oos_predictions.csv"
    folds_path = output_dir / "folds.csv"
    coverage_path = output_dir / "coverage.csv"
    predictions.to_csv(predictions_path, index=False)
    folds.to_csv(folds_path, index=False)
    coverage.to_csv(coverage_path, index=False)

    metric_rows = []
    if not predictions.empty:
        group_cols = ["horizon", "wf_scheme", "weight_scheme"]
        for keys, group in predictions.groupby(group_cols):
            horizon, wf_scheme, weight_mode = keys
            for iid in [*ASSET_IDS, "ALL"]:
                subset = group if iid == "ALL" else group[group["instrument_id"] == iid]
                if subset.empty:
                    continue
                values = _metrics(subset)
                intervals = _block_bootstrap_intervals(
                    subset, repetitions=bootstrap_repetitions,
                    seed=17 + int(horizon) + len(str(iid)),
                )
                for metric, (lo, hi) in intervals.items():
                    values[f"{metric}_ci95_low"] = lo
                    values[f"{metric}_ci95_high"] = hi
                values.update({
                    "horizon": int(horizon), "wf_scheme": wf_scheme,
                    "weight_scheme": weight_mode, "instrument_id": iid,
                })
                if wf_scheme == "expanding" and weight_mode == "equal_asset" and iid not in ("ALL", "MACRO_AVERAGE"):
                    values["association_permutation_p"] = _permutation_pvalue(subset)
                else:
                    values["association_permutation_p"] = np.nan
                metric_rows.append(values)

    metrics = pd.DataFrame(metric_rows)
    if not metrics.empty:
        macro_rows = []
        metric_columns = [
            "positive_rate", "mean_probability", "calibration_error_10bin",
            "association_spearman_rho", "brier", "log_loss", "accuracy",
            "balanced_accuracy", "mcc", "precision", "recall",
        ]
        for (horizon, wf_scheme, weight_mode), group in metrics[metrics["instrument_id"] != "ALL"].groupby(
            ["horizon", "wf_scheme", "weight_scheme"]
        ):
            row = {
                "horizon": horizon, "wf_scheme": wf_scheme,
                "weight_scheme": weight_mode, "instrument_id": "MACRO_AVERAGE",
                "n": int(group["n"].sum()),
            }
            for col in metric_columns:
                row[col] = float(group[col].mean())
            for col in ("tn", "fp", "fn", "tp"):
                row[col] = int(group[col].sum())
            for col in [c for c in group.columns if c.endswith("_ci95_low") or c.endswith("_ci95_high")]:
                row[col] = np.nan
            row["association_permutation_p"] = np.nan
            row["association_p_holm_20"] = np.nan
            macro_rows.append(row)
        metrics = pd.concat([metrics, pd.DataFrame(macro_rows)], ignore_index=True)
    primary_mask = (
        (metrics["wf_scheme"] == "expanding")
        & (metrics["weight_scheme"] == "equal_asset")
        & (~metrics["instrument_id"].isin(["ALL", "MACRO_AVERAGE"]))
    ) if not metrics.empty else []
    if not metrics.empty:
        primary = metrics.loc[primary_mask].copy()
        primary = primary.sort_values(["horizon", "instrument_id"]).reset_index()
        primary["association_p_holm_20"] = _holm(primary["association_permutation_p"].tolist())
        metrics["association_p_holm_20"] = np.nan
        for _, row in primary.iterrows():
            mask = (
                (metrics["horizon"] == row["horizon"])
                & (metrics["instrument_id"] == row["instrument_id"])
                & (metrics["wf_scheme"] == "expanding")
                & (metrics["weight_scheme"] == "equal_asset")
            )
            metrics.loc[mask, "association_p_holm_20"] = row["association_p_holm_20"]
    metrics_path = output_dir / "metrics.csv"
    metrics.to_csv(metrics_path, index=False)

    run_metadata = {
        "experiment": "H3-A pooled Logistic Regression",
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "assets": list(ASSET_IDS), "horizons": list(HORIZONS),
        "features": list(NUMERIC_FEATURES), "epsilon_for_log_rv": EPSILON,
        "model": "L2 LogisticRegression, lbfgs, instrument one-hot, train-only StandardScaler",
        "C_grid": list(C_GRID), "class_weight": None,
        "target": "1 iff future sum of H squared daily log returns > trailing H sum; equality=0",
        "decision_calendar": "canonical decision_points from global_macro_decision_panel.sqlite, validated against processed database fingerprint/version; repeated stale rows deduplicated by instrument and last-known close date, keeping the first decision state",
        "decision_panel_db": str(decision_panel_db),
        "min_train_years": min_train_years, "rolling_years": rolling_years,
        "oos_fold": "monthly; refit monthly; expanding primary; rolling_5y robustness",
        "purge": "training target_end_close_date must be strictly before validation/test start date",
        "inner_validation": "one contiguous last-three-month validation block inside the initial pre-OOS expanding/equal-weight train; chronological; purged; selected C frozen for the full OOS experiment and reused across WF/weight robustness variants",
        "weight_schemes": ["equal_asset", "natural_rows"],
        "missing_features": "no imputation; rows lacking complete 63-return history are excluded and counted in panel",
        "baseline": "none, per explicit experiment design decision",
        "state_diagnostics": "not included in this initial H3-A pass; PIT state definition remains a separate diagnostic",
        "neutral_zone": "not included; no neutral-zone threshold was approved",
        "primary_metrics": ["Brier Score", "Log Loss"],
        "diagnostics": [
            "Balanced Accuracy", "MCC", "Accuracy", "Precision", "Recall",
            "confusion counts", "positive rate", "10-bin calibration error",
            "mean forecast probability",
        ],
        "uncertainty": f"{bootstrap_repetitions}-rep moving circular block bootstrap, 40 decision-state dates per block",
        "multiple_testing": "circular-shift Spearman association permutation test on primary expanding/equal-weight forecasts; 499 permutations; Holm correction across the full 20 instrument-horizon family",
        "random_seed": 17,
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
    }
    metadata_path = output_dir / "run_metadata.json"
    metadata_path.write_text(json.dumps(run_metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "panel_rows": int(len(panel)), "oos_prediction_rows": int(len(predictions)),
        "fold_rows": int(len(folds)), "metric_rows": int(len(metrics)),
        "outputs": [str(p) for p in (panel_path, predictions_path, folds_path, coverage_path, metrics_path, metadata_path)],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pooled H3-A Logistic Regression walk-forward experiment.")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--min-train-years", type=int, default=3)
    parser.add_argument("--rolling-years", type=int, default=5)
    parser.add_argument("--min-train-rows", type=int, default=500)
    parser.add_argument("--bootstrap-repetitions", type=int, default=300)
    args = parser.parse_args()
    result = run_experiment(
        args.input_db, args.output_dir, args.min_train_years,
        args.rolling_years, args.min_train_rows, args.bootstrap_repetitions,
        args.decision_panel_db,
    )
    print("H3-A LOGISTIC REGRESSION COMPLETE")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
