from __future__ import annotations

from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
from scipy.signal import lfilter

from scripts.global_macro_research.volatility.data import (
    ASSET_IDS,
    ASSETS,
    DEFAULT_DB,
    DEFAULT_DECISION_DB,
    InstrumentSeries,
    load_decision_dates,
    load_processed,
)
from scripts.global_macro_research.volatility.h3b import EWMA_LAMBDA, _finite_segments

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "stage3_c4"
DEFAULT_JSON = DEFAULT_OUT / "stage3_c4_data_gate.json"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage3_c4_data_gate.md"

HORIZONS = (5, 20)
ACCEPTED_TARGET_STATUSES = {"OK", "VENDOR_CONTINUOUS_ASSUMPTION"}
POT_THRESHOLD_QUANTILE = 0.90
TAIL_PROBABILITY = 0.05
VENDOR_STATUS = {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}


def readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def metadata(conn: sqlite3.Connection) -> dict[str, str]:
    return {row["key"]: row["value"] for row in conn.execute("SELECT key,value FROM metadata")}


def build_c4_target_panel(
    series: dict[str, InstrumentSeries],
    decision_dates: np.ndarray,
) -> pd.DataFrame:
    """Build future cumulative log-return targets using the canonical H3-B PIT geometry."""
    records: list[dict] = []
    for iid in ASSET_IDS:
        s = series[iid]
        for decision_date in decision_dates:
            prior = int(np.searchsorted(s.dates, decision_date, side="left") - 1)
            future = int(np.searchsorted(s.dates, decision_date, side="left"))
            row: dict = {
                "decision_date": pd.Timestamp(decision_date),
                "instrument_id": iid,
                "source_close_date": pd.NaT,
                "feature_status": "OK",
            }
            for horizon in HORIZONS:
                row[f"target_return_h{horizon}"] = np.nan
                row[f"target_status_h{horizon}"] = "NO_PRIOR_ANCHOR"
                row[f"target_start_close_date_h{horizon}"] = pd.NaT
                row[f"target_end_close_date_h{horizon}"] = pd.NaT

            if prior < 0:
                row["feature_status"] = "NO_PRIOR_CLOSE"
                records.append(row)
                continue

            row["source_close_date"] = pd.Timestamp(s.dates[prior])
            for horizon in HORIZONS:
                end = future + horizon - 1
                if future >= len(s.dates) or end >= len(s.dates):
                    row[f"target_status_h{horizon}"] = "NO_FUTURE_HORIZON"
                    continue
                future_returns = s.returns[future : future + horizon]
                if len(future_returns) != horizon or not np.isfinite(future_returns).all():
                    row[f"target_status_h{horizon}"] = "CONTINUITY_BREAK_OR_INVALID_RETURN"
                    continue
                if s.segments[prior] != s.segments[end]:
                    row[f"target_status_h{horizon}"] = "CONTINUITY_BREAK"
                    continue
                row[f"target_return_h{horizon}"] = float(np.sum(future_returns))
                row[f"target_status_h{horizon}"] = (
                    "VENDOR_CONTINUOUS_ASSUMPTION" if iid in VENDOR_STATUS else "OK"
                )
                row[f"target_start_close_date_h{horizon}"] = pd.Timestamp(s.dates[prior])
                row[f"target_end_close_date_h{horizon}"] = pd.Timestamp(s.dates[end])
            records.append(row)

    panel = pd.DataFrame.from_records(records)
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    for horizon in HORIZONS:
        for column in (
            f"target_start_close_date_h{horizon}",
            f"target_end_close_date_h{horizon}",
        ):
            panel[column] = pd.to_datetime(panel[column])

    # Match the canonical H3-B rule: retain the first decision row after each new source close.
    panel = panel.sort_values(["instrument_id", "decision_date"])
    panel = panel.drop_duplicates(
        subset=["instrument_id", "source_close_date"], keep="first"
    ).reset_index(drop=True)
    return panel


def _pooled_initial_variance(
    series: dict[str, InstrumentSeries],
    cutoff: pd.Timestamp,
) -> float:
    """Reproduce H3-B's pooled initial-variance convention without fitting GARCH."""
    cutoff64 = np.datetime64(pd.Timestamp(cutoff).date(), "D")
    asset_variances: list[float] = []
    for iid in ASSET_IDS:
        s = series[iid]
        values = s.returns[s.dates < cutoff64]
        segments = _finite_segments(values)
        if segments:
            pooled_asset = np.concatenate(segments)
            if len(pooled_asset):
                asset_variances.append(float(np.mean(np.square(pooled_asset))))
    if not asset_variances:
        return np.nan
    return max(float(np.mean(asset_variances)), 1e-12)


def _ewma_variance_path(
    returns: np.ndarray,
    initial_variance: float,
    decay: float = EWMA_LAMBDA,
) -> np.ndarray:
    """Causal EWMA next-variance path, identical to H3-B recursion on each finite segment."""
    values = np.asarray(returns, dtype=float)
    output = np.full(len(values), np.nan, dtype=float)
    if not np.isfinite(initial_variance) or initial_variance <= 0:
        return output
    valid = np.isfinite(values)
    edges = np.diff(np.r_[False, valid, False].astype(int))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    for start, end in zip(starts, ends):
        squared = np.square(values[start:end])
        output[start:end] = lfilter(
            [1.0 - decay],
            [1.0, -decay],
            squared,
            zi=[decay * max(initial_variance, 1e-12)],
        )[0]
    return output


def add_causal_ewma_scales(
    panel: pd.DataFrame,
    series: dict[str, InstrumentSeries],
    decision_dates: np.ndarray,
) -> pd.DataFrame:
    """Attach H5/H20 scales using the H3-B EWMA and a train-only monthly-fold seed.

    The pooled seed is calculated before the first decision date of each month.
    The recursion at each origin uses only that instrument's returns through its
    last source close available before the decision timestamp.
    """
    result = panel.copy()
    for horizon in HORIZONS:
        result[f"ewma_daily_variance_h{horizon}"] = np.nan
        result[f"ewma_horizon_variance_h{horizon}"] = np.nan
        result[f"ewma_scale_h{horizon}"] = np.nan
        result[f"standardized_loss_h{horizon}"] = np.nan
        result[f"ewma_status_h{horizon}"] = "NO_SCALE"

    decision_frame = pd.DataFrame({"decision_date": pd.to_datetime(decision_dates)})
    decision_frame["month"] = decision_frame["decision_date"].dt.to_period("M")
    month_starts = decision_frame.groupby("month")["decision_date"].min().to_dict()
    result["month"] = result["decision_date"].dt.to_period("M")

    for month, month_rows in result.groupby("month", sort=True):
        fold_start = pd.Timestamp(month_starts[month])
        initial_variance = _pooled_initial_variance(series, fold_start)
        if not np.isfinite(initial_variance):
            continue

        for iid, asset_rows in month_rows.groupby("instrument_id", sort=False):
            s = series[iid]
            variance_path = _ewma_variance_path(s.returns, initial_variance)
            last_valid = np.maximum.accumulate(
                np.where(np.isfinite(variance_path), np.arange(len(variance_path)), -1)
            )
            for row_index, row in asset_rows.iterrows():
                if pd.isna(row["source_close_date"]):
                    continue
                prior = int(np.searchsorted(
                    s.dates,
                    np.datetime64(pd.Timestamp(row["source_close_date"]).date(), "D"),
                    side="right",
                ) - 1)
                if prior < 0:
                    continue
                variance_index = int(last_valid[prior])
                if variance_index < 0:
                    continue
                daily_variance = float(variance_path[variance_index])
                if not np.isfinite(daily_variance) or daily_variance <= 0:
                    continue
                for horizon in HORIZONS:
                    target = row[f"target_return_h{horizon}"]
                    horizon_variance = float(horizon * daily_variance)
                    scale = float(np.sqrt(horizon_variance))
                    result.at[row_index, f"ewma_daily_variance_h{horizon}"] = daily_variance
                    result.at[row_index, f"ewma_horizon_variance_h{horizon}"] = horizon_variance
                    result.at[row_index, f"ewma_scale_h{horizon}"] = scale
                    if np.isfinite(target) and scale > 0:
                        result.at[row_index, f"standardized_loss_h{horizon}"] = -float(target) / scale
                    result.at[row_index, f"ewma_status_h{horizon}"] = "OK"

    return result.drop(columns=["month"])


def _overlap_cluster_count(frame: pd.DataFrame, horizon: int) -> int:
    """Count clusters of exceedances whose forward target intervals overlap.

    This is a conservative mechanical-overlap diagnostic, not a claim that the
    remaining clusters are statistically independent.
    """
    start_col = f"target_start_close_date_h{horizon}"
    end_col = f"target_end_close_date_h{horizon}"
    valid = frame[[start_col, end_col]].dropna().sort_values(start_col)
    if valid.empty:
        return 0
    clusters = 0
    cluster_end = pd.Timestamp.min
    for start, end in valid.itertuples(index=False, name=None):
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        if clusters == 0 or start > cluster_end:
            clusters += 1
            cluster_end = end
        elif end > cluster_end:
            cluster_end = end
    return clusters


def build_fold_support(
    panel: pd.DataFrame,
    decision_dates: np.ndarray,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize train-only 90% POT threshold support at each monthly expanding origin."""
    decisions = pd.DataFrame({"decision_date": pd.to_datetime(decision_dates)})
    decisions["month"] = decisions["decision_date"].dt.to_period("M")
    fold_starts = decisions.groupby("month")["decision_date"].min().to_dict()
    fold_rows: list[dict] = []

    for month, fold_start in sorted(fold_starts.items(), key=lambda item: item[1]):
        fold_start = pd.Timestamp(fold_start)
        for iid in ASSET_IDS:
            asset = panel.loc[panel["instrument_id"].eq(iid)]
            for horizon in HORIZONS:
                status_col = f"target_status_h{horizon}"
                end_col = f"target_end_close_date_h{horizon}"
                loss_col = f"standardized_loss_h{horizon}"
                test_n = int(asset["decision_date"].dt.to_period("M").eq(month).sum())
                train = asset.loc[
                    asset[status_col].isin(ACCEPTED_TARGET_STATUSES)
                    & asset[end_col].notna()
                    & (asset[end_col] < fold_start)
                    & np.isfinite(asset[loss_col])
                ].copy()
                row = {
                    "fold_month": str(month),
                    "fold_start": fold_start,
                    "instrument_id": iid,
                    "horizon": horizon,
                    "test_decision_rows": test_n,
                    "train_rows": int(len(train)),
                    "threshold_quantile": POT_THRESHOLD_QUANTILE,
                    "threshold_u": np.nan,
                    "train_exceedances": 0,
                    "train_exceedance_probability": np.nan,
                    "overlap_cluster_count": 0,
                    "largest_calendar_year_share": np.nan,
                    "train_target_end_max": pd.NaT,
                }
                if not train.empty:
                    losses = train[loss_col].to_numpy(float)
                    threshold = float(np.quantile(losses, POT_THRESHOLD_QUANTILE))
                    exceed = train.loc[train[loss_col] > threshold].copy()
                    row["threshold_u"] = threshold
                    row["train_exceedances"] = int(len(exceed))
                    row["train_exceedance_probability"] = float(len(exceed) / len(train))
                    row["overlap_cluster_count"] = _overlap_cluster_count(exceed, horizon)
                    if not exceed.empty:
                        year_counts = exceed[end_col].dt.year.value_counts()
                        row["largest_calendar_year_share"] = float(year_counts.max() / len(exceed))
                    row["train_target_end_max"] = train[end_col].max()
                fold_rows.append(row)

    folds = pd.DataFrame(fold_rows)
    summaries: list[dict] = []
    for (iid, horizon), group in folds.groupby(["instrument_id", "horizon"], sort=False):
        usable = group.loc[group["train_rows"].gt(0)]
        last = usable.iloc[-1] if not usable.empty else None
        cell_panel = panel.loc[panel["instrument_id"].eq(iid)]
        status_col = f"target_status_h{horizon}"
        scale_col = f"ewma_status_h{horizon}"
        summaries.append({
            "instrument_id": iid,
            "horizon": int(horizon),
            "valid_target_rows_full_panel": int(cell_panel[status_col].isin(ACCEPTED_TARGET_STATUSES).sum()),
            "ewma_scale_rows": int(cell_panel[scale_col].eq("OK").sum()),
            "standardized_target_rows": int(np.isfinite(cell_panel[f"standardized_loss_h{horizon}"]).sum()),
            "monthly_folds": int(len(group)),
            "folds_with_train_rows": int(len(usable)),
            "median_train_rows": float(usable["train_rows"].median()) if not usable.empty else np.nan,
            "last_fold_train_rows": int(last["train_rows"]) if last is not None else 0,
            "last_fold_exceedances": int(last["train_exceedances"]) if last is not None else 0,
            "last_fold_overlap_clusters": int(last["overlap_cluster_count"]) if last is not None else 0,
            "median_fold_exceedances": float(usable["train_exceedances"].median()) if not usable.empty else np.nan,
            "median_fold_overlap_clusters": float(usable["overlap_cluster_count"].median()) if not usable.empty else np.nan,
            "max_largest_year_share": float(usable["largest_calendar_year_share"].max()) if not usable.empty else np.nan,
            "cell_status": "DATA_AVAILABLE_REVIEW_REQUIRED" if not usable.empty else "INSUFFICIENT_DATA",
        })
    return folds, pd.DataFrame(summaries)


def load_c4_inputs(
    processed_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
) -> tuple[dict, dict[str, InstrumentSeries], np.ndarray]:
    metadata, series, _ = load_processed(processed_db)
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    return metadata, series, decision_dates
