from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.config import ADJUSTED_DB_PATH, PANEL_PATH
from scripts.experiments.stock_picking.data import load_panel, load_price_history
from scripts.experiments.stock_picking.features import build_features
from scripts.experiments.stock_picking.model_training import FEATURE_FAMILIES, _make_model
from scripts.experiments.stock_picking.targets import build_targets

HORIZON = 20
TOP_N = 10
RIDGE_ALPHA = 1000.0
MIN_TRAIN_ROWS = 100


def _latest_adjusted_date(database: Path) -> pd.Timestamp:
    if not database.exists():
        raise FileNotFoundError(f"Adjusted database not found: {database}")
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        row = conn.execute(
            "SELECT MAX(tradedate) FROM adjusted_daily_bars WHERE boardid IN ('TQBR', 'EQBR')"
        ).fetchone()
    if not row or not row[0]:
        raise RuntimeError("Adjusted database has no TQBR/EQBR trading dates.")
    return pd.Timestamp(row[0]).normalize()


def _rank_candidates(frame: pd.DataFrame, score_column: str, top_n: int = TOP_N) -> list[dict]:
    ranked = frame[["secid", score_column]].copy()
    ranked["secid"] = ranked["secid"].astype(str).str.upper()
    ranked[score_column] = pd.to_numeric(ranked[score_column], errors="coerce")
    ranked = ranked.replace([np.inf, -np.inf], np.nan).dropna()
    ranked = ranked.sort_values(
        [score_column, "secid"], ascending=[False, True], kind="mergesort"
    ).head(top_n).reset_index(drop=True)
    ranked.insert(0, "rank", np.arange(1, len(ranked) + 1))
    ranked = ranked.rename(columns={score_column: "score"})
    return [
        {"rank": int(row.rank), "secid": str(row.secid), "score": float(row.score)}
        for row in ranked.itertuples(index=False)
    ]


def _model_version(training: pd.DataFrame, signal_date: pd.Timestamp, feature_columns: list[str]) -> str:
    fingerprint_columns = [
        "formation_date", "secid", *feature_columns, "target_future_percentile"
    ]
    ordered = training[fingerprint_columns].sort_values(
        ["formation_date", "secid"]
    ).reset_index(drop=True)
    digest = hashlib.sha256(
        pd.util.hash_pandas_object(ordered, index=False).values.tobytes()
        + f"|target=B|h={HORIZON}|ridge_alpha={RIDGE_ALPHA}|{signal_date.date()}".encode()
    ).hexdigest()
    return f"ridge-b-h20-{digest[:12]}"


def generate_signals(
    panel_path: Path = PANEL_PATH,
    adjusted_db_path: Path = ADJUSTED_DB_PATH,
) -> dict:
    """Build current RS/Ridge TOP10 from the latest completed PIT panel session."""
    panel = load_panel(panel_path)
    panel_latest = pd.Timestamp(panel["tradedate"].max()).normalize()
    database_latest = _latest_adjusted_date(adjusted_db_path)
    if panel_latest != database_latest:
        raise RuntimeError(
            "PIT panel and adjusted database are out of sync: "
            f"panel={panel_latest.date()}, adjusted_db={database_latest.date()}. "
            "Refresh/rebuild the dataset before generating a signal."
        )

    current_secids = sorted(
        panel.loc[panel["tradedate"].eq(panel_latest), "secid"].astype(str).str.upper().unique()
    )
    tickers = sorted(panel["secid"].astype(str).str.upper().unique().tolist())
    start = pd.Timestamp(panel["tradedate"].min()) - pd.Timedelta(days=600)
    close, calendar = load_price_history(adjusted_db_path, tickers, start, panel_latest)
    if panel_latest not in calendar or panel_latest not in close.index:
        raise RuntimeError("Latest PIT panel date is absent from adjusted-price calendar.")
    latest_prices = close.loc[panel_latest].reindex(current_secids)
    if latest_prices.notna().sum() < TOP_N:
        raise RuntimeError(
            f"Only {int(latest_prices.notna().sum())} current PIT securities have a valid adjusted close "
            f"on {panel_latest.date()}."
        )

    features = build_features(panel, close, calendar)
    feature_columns = [column for family in FEATURE_FAMILIES.values() for column in family]
    reference_column = "reference_rs_240_60_rank"
    required_columns = ["formation_date", "secid", *feature_columns, reference_column]
    missing = set(required_columns) - set(features.columns)
    if missing:
        raise ValueError(f"Feature builder omitted required columns: {sorted(missing)}")

    current = features.loc[
        pd.to_datetime(features["formation_date"]).eq(panel_latest)
    ].copy()
    current["secid"] = current["secid"].astype(str).str.upper()
    current[feature_columns + [reference_column]] = current[
        feature_columns + [reference_column]
    ].replace([np.inf, -np.inf], np.nan)
    current_complete = current.dropna(subset=feature_columns + [reference_column]).copy()
    if current_complete["secid"].duplicated().any():
        raise ValueError("Current feature cohort contains duplicate SECIDs.")

    rs_candidates = _rank_candidates(current_complete, reference_column)

    targets = build_targets(panel, close, calendar, (HORIZON,))
    targets["formation_date"] = pd.to_datetime(targets["formation_date"])
    targets["endpoint_date"] = pd.to_datetime(targets["endpoint_date"])
    targets["secid"] = targets["secid"].astype(str).str.upper()
    feature_frame = features[required_columns].copy()
    feature_frame["formation_date"] = pd.to_datetime(feature_frame["formation_date"])
    feature_frame["secid"] = feature_frame["secid"].astype(str).str.upper()
    training = targets.merge(
        feature_frame, on=["formation_date", "secid"], how="inner", validate="one_to_one"
    )
    training[feature_columns + [reference_column, "target_future_percentile"]] = training[
        feature_columns + [reference_column, "target_future_percentile"]
    ].replace([np.inf, -np.inf], np.nan)
    training = training.dropna(
        subset=feature_columns + [reference_column, "target_future_percentile", "endpoint_date"]
    )
    training = training.loc[training["endpoint_date"] < panel_latest].copy()
    training = training.sort_values(["formation_date", "secid"]).reset_index(drop=True)

    ridge_status = "HEALTHY"
    ridge_candidates: list[dict] = []
    ridge_diagnostics: dict = {
        "target": "B",
        "horizon": HORIZON,
        "algorithm": "Ridge",
        "alpha": RIDGE_ALPHA,
        "feature_columns": feature_columns,
        "candidate_count": int(len(current_complete)),
        "training_rows": int(len(training)),
    }
    if len(training) < MIN_TRAIN_ROWS:
        ridge_status = "BLOCKED"
        ridge_diagnostics["reason"] = (
            f"Insufficient matured training rows: {len(training)} < {MIN_TRAIN_ROWS}."
        )
    elif len(current_complete) < TOP_N:
        ridge_status = "BLOCKED"
        ridge_diagnostics["reason"] = (
            f"Only {len(current_complete)} complete-case current candidates; TOP{TOP_N} unavailable."
        )
    else:
        model = _make_model("ridge", "regression")
        x_train = training[feature_columns].to_numpy(dtype="float64")
        y_train = training["target_future_percentile"].to_numpy(dtype="float64")
        x_current = current_complete[feature_columns].to_numpy(dtype="float64")
        if not (np.isfinite(x_train).all() and np.isfinite(y_train).all() and np.isfinite(x_current).all()):
            raise ValueError("Non-finite values remain in Ridge training or inference arrays.")
        model.fit(x_train, y_train)
        predictions = np.asarray(model.predict(x_current), dtype="float64")
        if not np.isfinite(predictions).all():
            raise ValueError("Ridge produced non-finite current predictions.")
        scored = current_complete[["secid"]].copy()
        scored["ridge_prediction"] = predictions
        ridge_candidates = _rank_candidates(scored, "ridge_prediction")
        ridge_diagnostics.update({
            "model_version": _model_version(training, panel_latest, feature_columns),
            "training_start": str(training["formation_date"].min().date()),
            "training_end": str(training["formation_date"].max().date()),
            "training_last_label_endpoint": str(training["endpoint_date"].max().date()),
            "prediction_min": float(np.min(predictions)),
            "prediction_max": float(np.max(predictions)),
            "prediction_std": float(np.std(predictions, ddof=0)),
            "training_target_mean": float(np.mean(y_train)),
            "training_target_std": float(np.std(y_train, ddof=0)),
            "training_policy": (
                "Refit each run on all complete-case Target B H20 labels whose endpoint "
                "is strictly earlier than the current signal date."
            ),
        })
        if len(ridge_candidates) < TOP_N or np.std(predictions, ddof=0) <= 1e-12:
            ridge_status = "BLOCKED"
            ridge_candidates = []
            ridge_diagnostics["reason"] = "Ridge ranking is degenerate or has fewer than ten candidates."

    return {
        "as_of_date": str(panel_latest.date()),
        "data_through": str(panel_latest.date()),
        "shared": {
            "panel_path": str(panel_path),
            "adjusted_db_path": str(adjusted_db_path),
            "panel_rows": int(len(panel)),
            "panel_dates": int(panel["tradedate"].nunique()),
            "panel_securities": int(panel["secid"].nunique()),
            "latest_cohort_size": int(len(current_secids)),
            "latest_valid_adjusted_closes": int(latest_prices.notna().sum()),
            "feature_complete_candidates": int(len(current_complete)),
            "database_latest_date": str(database_latest.date()),
        },
        "rs": {
            "status": "HEALTHY" if len(rs_candidates) == TOP_N else "BLOCKED",
            "source_version": "frozen_rs_240_60_rank_v1",
            "candidates": rs_candidates,
            "diagnostics": {
                "definition": "Cumulative adjusted log return from t-240 to t-60, ranked within the formation-date PIT TOP50 cohort.",
                "candidate_count": int(len(current_complete)),
                "selected_count": int(len(rs_candidates)),
            },
        },
        "ridge": {
            "status": ridge_status,
            "source_version": ridge_diagnostics.get("model_version", "ridge_b_h20_unavailable"),
            "candidates": ridge_candidates,
            "diagnostics": ridge_diagnostics,
        },
    }
