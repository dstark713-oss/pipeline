from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import time
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PANEL_DB = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_H3B_PREDICTIONS = ROOT / "data" / "gm_dataset" / "h3_b_volatility" / "oos_predictions.csv"
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "selector_oracle"
DEFAULT_REPORT = (
    ROOT / "docs" / "research" / "global_macro_trading" / "reports"
    / "selector" / "selector_stage_ii_oracle_report.md"
)
ASSET_IDS = (
    "IMOEX", "BTCUSDT_SPOT", "ETHUSDT_SPOT", "NASDAQ100_INDEX", "SP500_INDEX",
    "COPPER_FUT_YAHOO", "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "RGBI", "CNYRUB_TOM",
)
VENDOR_IDS = {"COPPER_FUT_YAHOO", "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO"}
HORIZONS = (5, 20)
ACCEPTED_STATUSES = {"OK", "VENDOR_CONTINUOUS_ASSUMPTION"}
EPSILON = 1e-12
EWMA_MODEL = "EWMA_0_94"
LAMBDA_GRID = (0.25, 0.5, 1.0, 2.0)
ES_ALPHA = 0.05
SEED = 29
BOOTSTRAP_REPETITIONS = 2000


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_forward_targets(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Decision panel SQLite not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(forward_targets)")
        }
        required = {
            "decision_date", "instrument_id", "horizon_observations", "target_status",
            "target_start_close_date", "target_end_close_date",
            "target_anchor_age_days", "target_interval_calendar_days", "target_return",
        }
        missing = sorted(required - columns)
        if missing:
            raise RuntimeError(f"forward_targets schema missing columns: {missing}")
        rows = conn.execute(
            """SELECT decision_date, instrument_id, horizon_observations,
                      target_status, target_start_close_date, target_end_close_date,
                      target_anchor_age_days, target_interval_calendar_days, target_return
               FROM forward_targets
               WHERE instrument_id IN ({})
                 AND horizon_observations IN (?, ?)
               ORDER BY decision_date, instrument_id, horizon_observations""".format(
                   ",".join("?" for _ in ASSET_IDS)
               ),
            (*ASSET_IDS, *HORIZONS),
        ).fetchall()
        metadata_table = {
            row["name"] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        metadata = {}
        if "metadata" in metadata_table:
            metadata = dict(conn.execute("SELECT key, value FROM metadata"))
    finally:
        conn.close()
    frame = pd.DataFrame([dict(row) for row in rows])
    if frame.empty:
        raise RuntimeError("forward_targets returned no rows for the registered universe/horizons")
    frame["decision_date"] = pd.to_datetime(frame["decision_date"], errors="coerce")
    for col in ("target_start_close_date", "target_end_close_date"):
        frame[col] = pd.to_datetime(frame[col], errors="coerce")
    frame["target_return"] = pd.to_numeric(frame["target_return"], errors="coerce")
    frame["target_interval_calendar_days"] = pd.to_numeric(
        frame["target_interval_calendar_days"], errors="coerce"
    )
    if frame.duplicated(["decision_date", "instrument_id", "horizon_observations"]).any():
        raise RuntimeError("forward_targets violates its declared composite key")
    frame["r_log"] = np.where(
        frame["target_return"].gt(-1),
        np.log1p(frame["target_return"]),
        np.nan,
    )
    frame["u10"] = frame["instrument_id"].isin(ASSET_IDS)
    frame["u7"] = frame["u10"] & ~frame["instrument_id"].isin(VENDOR_IDS)
    return frame, metadata


def load_ewma_forecasts(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            "H3-B OOS predictions are required for T4: "
            f"{path}. Run the existing H3-B walk-forward experiment first."
        )
    frame = pd.read_csv(path)
    required = {
        "decision_date", "instrument_id", "horizon", "wf_scheme", "model",
        "forecast_rv", "forecast_status",
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        raise RuntimeError(f"H3-B predictions missing columns: {missing}")
    frame = frame.loc[
        frame["model"].eq(EWMA_MODEL)
        & frame["wf_scheme"].eq("expanding")
        & frame["forecast_status"].eq("OK")
    ].copy()
    frame["decision_date"] = pd.to_datetime(frame["decision_date"], errors="coerce")
    frame["horizon"] = pd.to_numeric(frame["horizon"], errors="coerce").astype("Int64")
    frame["forecast_rv"] = pd.to_numeric(frame["forecast_rv"], errors="coerce")
    frame = frame.loc[
        frame["instrument_id"].isin(ASSET_IDS)
        & frame["horizon"].isin(HORIZONS)
        & frame["forecast_rv"].gt(0)
    ]
    key = ["decision_date", "instrument_id", "horizon"]
    if frame.duplicated(key).any():
        # A duplicate OOS key is ambiguous provenance; do not silently choose a row.
        raise RuntimeError("H3-B expanding EWMA forecasts contain duplicate join keys")
    return frame[key + ["forecast_rv"]].rename(
        columns={"horizon": "horizon_observations"}
    )


def build_target_panel(
    targets: pd.DataFrame,
    ewma: pd.DataFrame | None = None,
    epsilon: float = EPSILON,
) -> pd.DataFrame:
    frame = targets.copy()
    frame["valid_target"] = (
        frame["target_status"].isin(ACCEPTED_STATUSES)
        & frame["r_log"].notna()
        & np.isfinite(frame["r_log"])
    )
    frame["t1_direction"] = np.where(
        frame["valid_target"], (frame["r_log"] > 0).astype(float), np.nan
    )
    frame["t3_log_return"] = frame["r_log"].where(frame["valid_target"])
    # Perfect-foresight score is explicitly named to prevent confusing it
    # with a forecast or a deployable T3 model output.
    frame["oracle_hindsight_score"] = frame["r_log"].where(frame["valid_target"])

    frame["t2_tercile"] = np.nan
    eligible = frame.loc[frame["valid_target"]].groupby(
        ["decision_date", "horizon_observations"], sort=False
    )
    for _, group in eligible:
        # Average ranks preserve ties; tied observations are never broken by ticker order.
        ranks = group["r_log"].rank(method="average", pct=True)
        labels = pd.cut(
            ranks,
            bins=[-np.inf, 1 / 3, 2 / 3, np.inf],
            labels=[0, 1, 2],
            include_lowest=True,
        )
        frame.loc[group.index, "t2_tercile"] = labels.astype(float)

    frame["sigma_hat"] = np.nan
    if ewma is not None:
        frame = frame.merge(
            ewma,
            on=["decision_date", "instrument_id", "horizon_observations"],
            how="left",
            validate="one_to_one",
        )
        frame["sigma_hat"] = np.sqrt(frame["forecast_rv"].clip(lower=epsilon))
        frame["t4a_return_per_vol"] = (
            frame["r_log"] / frame["sigma_hat"].clip(lower=epsilon)
        ).where(frame["valid_target"] & frame["sigma_hat"].notna())

        # Gaussian lower-tail ES as a positive loss scale. For fixed alpha this
        # is a constant multiple of sigma, so its ranking duplicates T4a.
        try:
            from scipy.stats import norm
            z = float(norm.ppf(ES_ALPHA))
            tail_mean = float(norm.pdf(z) / ES_ALPHA)
        except ImportError as exc:
            raise RuntimeError("scipy is required for Gaussian ES scaling") from exc
        es_scale = frame["sigma_hat"] * tail_mean
        frame["t4b_return_per_gaussian_es"] = (
            frame["r_log"] / es_scale.clip(lower=epsilon)
        ).where(frame["valid_target"] & es_scale.notna())
        for lam in LAMBDA_GRID:
            col = f"t4c_lambda_{lam:g}"
            frame[col] = (
                frame["r_log"] - lam * frame["sigma_hat"]
            ).where(frame["valid_target"] & frame["sigma_hat"].notna())
        frame["t4_risk_source"] = np.where(
            frame["sigma_hat"].notna(), "H3B_EWMA_0_94_EXPANDING_OOS", "MISSING_H3B_OOS"
        )
    else:
        for col in ("t4a_return_per_vol", "t4b_return_per_gaussian_es"):
            frame[col] = np.nan
        for lam in LAMBDA_GRID:
            frame[f"t4c_lambda_{lam:g}"] = np.nan
        frame["t4_risk_source"] = "NOT_SUPPLIED"

    frame["exact_zero_return"] = frame["valid_target"] & frame["r_log"].eq(0)
    return frame


def _rank_metrics(group: pd.DataFrame, score_col: str) -> dict:
    valid = group.loc[group["valid_target"] & group[score_col].notna()].copy()
    if valid.empty:
        return {"n": 0}
    # score is interpreted as higher-is-better; target return is the realized outcome.
    ranked = valid.sort_values(score_col, ascending=False, kind="mergesort")
    cross_section_mean = float(valid["r_log"].mean())
    matched_hindsight_top1 = float(valid["r_log"].max())
    selected_top1 = float(ranked.iloc[0]["r_log"])
    return {
        "n": int(len(valid)),
        "top1_realized_log_return": selected_top1,
        "top3_mean_realized_log_return": float(ranked.head(3)["r_log"].mean()),
        "cross_section_mean_log_return": cross_section_mean,
        "top_minus_mean_log_return": float(selected_top1 - cross_section_mean),
        "matched_hindsight_top1_return": matched_hindsight_top1,
        "matched_hindsight_top_minus_mean_log_return": float(
            matched_hindsight_top1 - cross_section_mean
        ),
        "selection_regret_vs_matched_hindsight": float(matched_hindsight_top1 - selected_top1),
        "top_minus_bottom_log_return": float(
            ranked.head(1)["r_log"].mean() - ranked.tail(1)["r_log"].mean()
        ),
        "selected_top1_negative": bool(selected_top1 < 0),
        "all_candidates_negative": bool(valid["r_log"].lt(0).all()),
    }


def _oracle_date_metrics(panel: pd.DataFrame, score_cols: Iterable[str]) -> pd.DataFrame:
    rows = []
    grouped = panel.groupby(
        ["universe", "horizon_observations", "decision_date"], sort=True
    )
    total = grouped.ngroups
    started = time.perf_counter()
    for index, ((universe, horizon, date), all_group) in enumerate(grouped, start=1):
        for score_col in score_cols:
            group = all_group.loc[all_group[score_col].notna()]
            metrics = _rank_metrics(group, score_col)
            rows.append({
                "universe": universe, "horizon": int(horizon),
                "decision_date": date, "score": score_col, **metrics,
            })
        if index == 1 or index % 250 == 0 or index == total:
            print(
                f"[Oracle]    date metrics {index:,}/{total:,} groups "
                f"({time.perf_counter() - started:.1f}s)",
                flush=True,
            )
    return pd.DataFrame(rows)


def _moving_block_ci(values: np.ndarray, block_length: int, repetitions: int, seed: int) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        return {"n_dates": 0, "mean": np.nan, "ci_low": np.nan, "ci_high": np.nan}
    if len(x) < 2:
        return {"n_dates": len(x), "mean": float(np.mean(x)), "ci_low": np.nan, "ci_high": np.nan}
    block_length = max(1, min(int(block_length), len(x)))
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(len(x) / block_length))
    estimates = np.empty(repetitions, dtype=float)
    offsets = np.arange(block_length, dtype=np.int64)
    # Vectorize block construction in bounded chunks. This preserves the
    # circular moving-block bootstrap while avoiding millions of Python loops.
    chunk_size = 256
    for first in range(0, repetitions, chunk_size):
        last = min(first + chunk_size, repetitions)
        block_starts = rng.integers(0, len(x), size=(last - first, n_blocks))
        indices = (block_starts[:, :, None] + offsets) % len(x)
        sampled = x[indices.reshape(last - first, -1)[:, :len(x)]]
        estimates[first:last] = sampled.mean(axis=1)
    return {
        "n_dates": int(len(x)), "mean": float(np.mean(x)),
        "ci_low": float(np.quantile(estimates, 0.025)),
        "ci_high": float(np.quantile(estimates, 0.975)),
        "block_length_dates": int(block_length),
        "bootstrap_repetitions": int(repetitions),
    }


def _rank_agreement(panel: pd.DataFrame, score_cols: list[str]) -> pd.DataFrame:
    rows = []
    grouped = panel.groupby(
        ["universe", "horizon_observations", "decision_date"], sort=True
    )
    total = grouped.ngroups
    started = time.perf_counter()
    for index, ((universe, horizon, date), group) in enumerate(grouped, start=1):
        for i, left in enumerate(score_cols):
            for right in score_cols[i + 1:]:
                pair = group.loc[group[left].notna() & group[right].notna(), [left, right]]
                if len(pair) < 3:
                    continue
                rows.append({
                    "universe": universe, "horizon": int(horizon), "decision_date": date,
                    "left": left, "right": right,
                    "spearman": pair[left].corr(pair[right], method="spearman"),
                    "kendall": pair[left].corr(pair[right], method="kendall"),
                    "n": int(len(pair)),
                })
        if index == 1 or index % 250 == 0 or index == total:
            print(
                f"[Oracle]    rank agreement {index:,}/{total:,} groups "
                f"({time.perf_counter() - started:.1f}s)",
                flush=True,
            )
    return pd.DataFrame(rows)


def _calendar_overlap_days(group: pd.DataFrame, horizon: int) -> int:
    durations = pd.to_numeric(
        group["target_interval_calendar_days"], errors="coerce"
    ).dropna()
    if durations.empty:
        return int(horizon)
    # Use a conservative upper-tail calendar duration so the block covers
    # most realized target-window overlap, not merely H calendar dates.
    return max(int(horizon), int(math.ceil(durations.quantile(0.90))))


def _non_overlapping_summary(
    frame: pd.DataFrame, panel: pd.DataFrame
) -> pd.DataFrame:
    rows = []
    for (universe, horizon, score), group in frame.groupby(
        ["universe", "horizon", "score"], sort=True
    ):
        group = group.sort_values("decision_date").drop_duplicates("decision_date")
        group = group.loc[group["n"].gt(0)]
        source = panel.loc[
            panel["universe"].eq(universe)
            & panel["horizon_observations"].eq(horizon)
        ]
        stride_days = _calendar_overlap_days(source, int(horizon))
        selected_dates = []
        last_date = None
        for date in group["decision_date"]:
            if last_date is None or (date - last_date).days >= stride_days:
                selected_dates.append(date)
                last_date = date
        selected = group.loc[group["decision_date"].isin(selected_dates)]
        selected = selected.loc[selected["n"].gt(0)]
        values = selected["top_minus_mean_log_return"].dropna().to_numpy(float)
        matched_headroom = selected["matched_hindsight_top_minus_mean_log_return"].dropna().to_numpy(float)
        regret = selected["selection_regret_vs_matched_hindsight"].dropna().to_numpy(float)
        rows.append({
            "universe": universe, "horizon": int(horizon), "score": score,
            "calendar_stride_days": stride_days,
            "n_origins": int(len(values)),
            "mean_top_minus_mean_log_return": float(np.mean(values)) if len(values) else np.nan,
            "mean_matched_hindsight_headroom": float(np.mean(matched_headroom)) if len(matched_headroom) else np.nan,
            "mean_selection_regret": float(np.mean(regret)) if len(regret) else np.nan,
        })
    return pd.DataFrame(rows)


def _target_class_diagnostics(panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (universe, horizon, date), group in panel.groupby(
        ["universe", "horizon_observations", "decision_date"], sort=True
    ):
        valid = group.loc[group["valid_target"]].copy()
        if valid.empty:
            continue
        top = valid.loc[valid["t2_tercile"].eq(2), "r_log"]
        bottom = valid.loc[valid["t2_tercile"].eq(0), "r_log"]
        rows.append({
            "universe": universe, "horizon": int(horizon), "decision_date": date,
            "n_valid": int(len(valid)),
            "t1_positive_fraction": float(valid["t1_direction"].mean()),
            "t1_negative_or_zero_fraction": float(valid["t1_direction"].eq(0).mean()),
            "t1_exact_zero_count": int(valid["exact_zero_return"].sum()),
            "t2_top_tercile_n": int(len(top)),
            "t2_bottom_tercile_n": int(len(bottom)),
            "t2_top_tercile_mean_return": float(top.mean()) if len(top) else np.nan,
            "t2_bottom_tercile_mean_return": float(bottom.mean()) if len(bottom) else np.nan,
            "t2_top_minus_bottom_return": float(top.mean() - bottom.mean())
                if len(top) and len(bottom) else np.nan,
            "best_realized_return": float(valid["r_log"].max()),
            "all_instruments_negative": bool(valid["r_log"].lt(0).all()),
        })
    return pd.DataFrame(rows)

def _coverage_diagnostics(panel: pd.DataFrame) -> pd.DataFrame:
    """Decompose target and H3-B availability without mixing denominators."""
    grouped = panel.groupby(
        ["universe", "instrument_id", "horizon_observations"], dropna=False, sort=True
    )
    out = grouped.agg(
        rows=("decision_date", "size"),
        valid_targets=("valid_target", "sum"),
        h3b_forecasts_available=("sigma_hat", lambda x: int(x.notna().sum())),
        exact_zero_returns=("exact_zero_return", "sum"),
        mean_calendar_days=("target_interval_calendar_days", "mean"),
        median_calendar_days=("target_interval_calendar_days", "median"),
        vendor_assumption_rows=("target_status", lambda x: int(x.eq("VENDOR_CONTINUOUS_ASSUMPTION").sum())),
    ).reset_index()
    eligible = (
        panel.assign(t4_eligible=panel["valid_target"] & panel["sigma_hat"].notna())
        .groupby(["universe", "instrument_id", "horizon_observations"], sort=True)["t4_eligible"]
        .sum().rename("t4_eligible_targets").reset_index()
    )
    out = out.merge(
        eligible, on=["universe", "instrument_id", "horizon_observations"], validate="one_to_one"
    )
    out["valid_target_pct_of_rows"] = 100 * out["valid_targets"] / out["rows"].replace(0, np.nan)
    out["h3b_pct_of_valid_targets"] = (
        100 * out["t4_eligible_targets"] / out["valid_targets"].replace(0, np.nan)
    )
    out["valid_targets_without_h3b"] = out["valid_targets"] - out["t4_eligible_targets"]
    out["h3b_forecasts_outside_valid_targets"] = (
        out["h3b_forecasts_available"] - out["t4_eligible_targets"]
    )
    return out


def _coverage_by_year(panel: pd.DataFrame) -> pd.DataFrame:
    """Expose whether H3-B availability is concentrated in later calendar periods."""
    frame = panel.copy()
    frame["decision_year"] = pd.to_datetime(frame["decision_date"], errors="coerce").dt.year
    frame["t4_eligible"] = frame["valid_target"] & frame["sigma_hat"].notna()
    result = frame.groupby(
        ["universe", "horizon_observations", "decision_year"], dropna=False, sort=True
    ).agg(
        rows=("decision_date", "size"),
        valid_targets=("valid_target", "sum"),
        h3b_forecasts_available=("sigma_hat", lambda x: int(x.notna().sum())),
        t4_eligible_targets=("t4_eligible", "sum"),
    ).reset_index()
    result["target_coverage_pct"] = (
        100 * result["valid_targets"] / result["rows"].replace(0, np.nan)
    )
    result["t4_pct_of_valid_targets"] = (
        100 * result["t4_eligible_targets"] / result["valid_targets"].replace(0, np.nan)
    )
    return result


def _t3_distribution(panel: pd.DataFrame) -> pd.DataFrame:
    """Descriptive distribution of the regression target; no hindsight ranking."""
    rows = []
    for (universe, horizon), all_rows in panel.groupby(
        ["universe", "horizon_observations"], sort=True
    ):
        group = all_rows.loc[all_rows["valid_target"]]
        x = group["r_log"].dropna()
        simple = group["target_return"].dropna()
        invalid_log = (
            all_rows["target_status"].isin(ACCEPTED_STATUSES)
            & pd.to_numeric(all_rows["target_return"], errors="coerce").le(-1)
        )
        rows.append({
            "universe": universe, "horizon": int(horizon), "n": int(len(x)),
            "mean_log_return": float(x.mean()) if len(x) else np.nan,
            "median_log_return": float(x.median()) if len(x) else np.nan,
            "std_log_return": float(x.std()) if len(x) else np.nan,
            "q01_log_return": float(x.quantile(.01)) if len(x) else np.nan,
            "q05_log_return": float(x.quantile(.05)) if len(x) else np.nan,
            "q25_log_return": float(x.quantile(.25)) if len(x) else np.nan,
            "q75_log_return": float(x.quantile(.75)) if len(x) else np.nan,
            "q95_log_return": float(x.quantile(.95)) if len(x) else np.nan,
            "q99_log_return": float(x.quantile(.99)) if len(x) else np.nan,
            "min_log_return": float(x.min()) if len(x) else np.nan,
            "max_log_return": float(x.max()) if len(x) else np.nan,
            "mean_simple_return": float(simple.mean()) if len(simple) else np.nan,
            "median_simple_return": float(simple.median()) if len(simple) else np.nan,
            "positive_share_pct": float(100 * x.gt(0).mean()) if len(x) else np.nan,
            "nonpositive_gross_wealth_rows": int(invalid_log.sum()),
        })
    return pd.DataFrame(rows)


def _paired_target_bootstrap(
    baseline: np.ndarray,
    candidate: np.ndarray,
    block_length: int,
    repetitions: int,
    seed: int,
) -> list[dict]:
    """Paired circular moving-block inference for return, loss rate and lower-tail ES."""
    left = np.asarray(baseline, dtype=float)
    right = np.asarray(candidate, dtype=float)
    mask = np.isfinite(left) & np.isfinite(right)
    left, right = left[mask], right[mask]
    if len(left) < 2:
        return []
    block_length = max(1, min(int(block_length), len(left)))
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(len(left) / block_length))
    offsets = np.arange(block_length, dtype=np.int64)
    reps = np.empty((repetitions, 3), dtype=float)

    def metrics(x: np.ndarray) -> tuple[float, float, float]:
        q05 = float(np.quantile(x, 0.05))
        es05 = float(x[x <= q05].mean())
        return float(x.mean()), float(100 * np.mean(x < 0)), es05

    observed_left = metrics(left)
    observed_right = metrics(right)
    observed = np.asarray(observed_right) - np.asarray(observed_left)
    chunk_size = 128
    for first in range(0, repetitions, chunk_size):
        last = min(first + chunk_size, repetitions)
        starts = rng.integers(0, len(left), size=(last - first, n_blocks))
        idx = (starts[:, :, None] + offsets) % len(left)
        idx = idx.reshape(last - first, -1)[:, :len(left)]
        for j, sample_idx in enumerate(idx, start=first):
            reps[j] = np.asarray(metrics(right[sample_idx])) - np.asarray(metrics(left[sample_idx]))

    names = ("mean_log_return_diff", "loss_share_pct_diff", "es05_log_return_diff")
    rows = []
    for col, name in enumerate(names):
        boot = reps[:, col]
        low, high = np.quantile(boot, [0.025, 0.975])
        centered = boot - observed[col]
        extreme = int(np.sum(np.abs(centered) >= abs(observed[col])))
        p_value = float((extreme + 1) / (repetitions + 1))
        rows.append({
            "metric": name,
            "baseline": observed_left[col],
            "candidate": observed_right[col],
            "difference_candidate_minus_t2": float(observed[col]),
            "ci_low": float(low),
            "ci_high": float(high),
            "p_value": p_value,
            "n_dates": int(len(left)),
            "block_length_dates": int(block_length),
            "bootstrap_repetitions": int(repetitions),
        })
    return rows


def _holm_adjust(values: pd.Series) -> pd.Series:
    p = pd.to_numeric(values, errors="coerce")
    out = pd.Series(np.nan, index=p.index, dtype=float)
    valid = p.dropna().sort_values()
    m = len(valid)
    running = 0.0
    for rank, (idx, value) in enumerate(valid.items()):
        adjusted = min(1.0, (m - rank) * float(value))
        running = max(running, adjusted)
        out.loc[idx] = running
    return out


def finalize_stage_ii_target_decision(
    output_dir: Path = DEFAULT_OUT,
    report_path: Path = DEFAULT_REPORT,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> tuple[Path, pd.DataFrame, pd.DataFrame]:
    """One-command final Stage II comparison using only the saved Oracle panel."""
    panel_path = output_dir / "oracle_target_panel.csv"
    if not panel_path.exists():
        raise FileNotFoundError(
            f"Saved Oracle panel not found: {panel_path}. The full Oracle has already "
            "to have been run once; this finalizer will not reload SQLite or H3-B."
        )
    print("[Oracle] Final Stage II: loading saved row-level panel...", flush=True)
    panel = pd.read_csv(panel_path, parse_dates=["decision_date"])
    required = {
        "universe", "instrument_id", "horizon_observations", "decision_date",
        "valid_target", "r_log", "sigma_hat", "t4a_return_per_vol",
        "target_interval_calendar_days", *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID],
    }
    missing = sorted(required - set(panel.columns))
    if missing:
        raise RuntimeError(f"Saved Oracle panel lacks final-decision fields: {missing}")

    score_cols = ["t4a_return_per_vol", *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID]]
    summary_rows: list[dict] = []
    inference_rows: list[dict] = []
    group_keys = ["universe", "horizon_observations", "decision_date"]
    combinations = list(panel.groupby(["universe", "horizon_observations"], sort=True))
    for combo_index, ((universe, horizon), source) in enumerate(combinations, start=1):
        daily: dict[str, list[tuple[pd.Timestamp, float]]] = {"T2_REALIZED_TOP_TERCILE": []}
        daily.update({score: [] for score in score_cols})
        eligible_counts = []
        for date, raw in source.groupby("decision_date", sort=True):
            group = raw.loc[
                raw["valid_target"].astype(bool)
                & raw["sigma_hat"].notna()
                & raw["r_log"].notna()
            ].copy()
            if len(group) < 3:
                continue
            eligible_counts.append(len(group))
            # T2 is the hindsight top-tercile reference on this exact common
            # H3-B-covered cross-section. Ties remain together.
            ranks = group["r_log"].rank(method="average", pct=True)
            t2 = group.loc[ranks.gt(2 / 3), "r_log"]
            if t2.empty:
                # Preserve all ties at the maximum rather than breaking them by row order.
                t2 = group.loc[ranks.eq(ranks.max()), "r_log"]
            daily["T2_REALIZED_TOP_TERCILE"].append((date, float(t2.mean())))
            for score in score_cols:
                score_ranks = group[score].rank(method="average", pct=True)
                selected = group.loc[score_ranks.gt(2 / 3), "r_log"]
                if selected.empty:
                    selected = group.loc[score_ranks.eq(score_ranks.max()), "r_log"]
                daily[score].append((date, float(selected.mean())))

        baseline_pairs = daily["T2_REALIZED_TOP_TERCILE"]
        if not baseline_pairs:
            continue
        baseline_dates = [x[0] for x in baseline_pairs]
        baseline_values = np.asarray([x[1] for x in baseline_pairs], dtype=float)
        block_length = _calendar_overlap_days(source, int(horizon))

        def summarize(values: np.ndarray) -> dict:
            q05 = float(np.quantile(values, 0.05))
            return {
                "mean_log_return": float(values.mean()),
                "median_log_return": float(np.median(values)),
                "std_log_return": float(values.std(ddof=1)) if len(values) > 1 else np.nan,
                "loss_share_pct": float(100 * np.mean(values < 0)),
                "p05_log_return": q05,
                "es05_log_return": float(values[values <= q05].mean()),
                "downside_deviation": float(np.sqrt(np.mean(np.minimum(values, 0) ** 2))),
                "worst_date_log_return": float(values.min()),
            }

        base_summary = summarize(baseline_values)
        summary_rows.append({
            "universe": universe, "horizon": int(horizon),
            "method": "T2_REALIZED_TOP_TERCILE",
            "n_dates": len(baseline_values),
            "mean_eligible_instruments": float(np.mean(eligible_counts)),
            **base_summary,
        })
        for score_index, score in enumerate(score_cols, start=1):
            pairs = daily[score]
            by_date = {date: value for date, value in pairs}
            common_dates = [date for date in baseline_dates if date in by_date]
            if len(common_dates) != len(baseline_dates):
                raise RuntimeError(
                    f"Unexpected missing common dates for {universe} H{horizon} {score}"
                )
            candidate_values = np.asarray([by_date[date] for date in common_dates], dtype=float)
            candidate_summary = summarize(candidate_values)
            summary_rows.append({
                "universe": universe, "horizon": int(horizon), "method": score,
                "n_dates": len(candidate_values),
                "mean_eligible_instruments": float(np.mean(eligible_counts)),
                **candidate_summary,
            })
            paired = _paired_target_bootstrap(
                baseline_values, candidate_values, block_length,
                bootstrap_repetitions,
                SEED + combo_index * 100 + score_index * 10,
            )
            for row in paired:
                inference_rows.append({
                    "universe": universe, "horizon": int(horizon),
                    **row, "candidate": score,
                })
        print(
            f"[Oracle] Final paired comparison {combo_index}/{len(combinations)}: "
            f"{universe} H{horizon}, {len(baseline_values):,} common dates",
            flush=True,
        )

    summary = pd.DataFrame(summary_rows)
    inference = pd.DataFrame(inference_rows)
    if summary.empty or inference.empty:
        raise RuntimeError("No common H3-B-covered dates with at least three instruments.")
    if not set(inference["candidate"].dropna()).issubset(set(score_cols)):
        raise RuntimeError(
            "Paired inference candidate labels are corrupted; expected T4 score identifiers."
        )
    expected_rows = len(combinations) * len(score_cols) * 3
    if len(inference) != expected_rows:
        raise RuntimeError(
            f"Incomplete paired inference: expected {expected_rows} rows, got {len(inference)}."
        )
    # Holm correction is applied separately to each endpoint across the full
    # U10/U7 × H5/H20 × T4 candidate family.
    inference["p_holm"] = inference.groupby("metric", group_keys=False)["p_value"].apply(_holm_adjust)
    summary.to_csv(output_dir / "oracle_target_decision_summary.csv", index=False)
    inference.to_csv(output_dir / "oracle_target_paired_inference.csv", index=False)

    risk_qualified = []
    for candidate in score_cols:
        subset = inference.loc[inference["candidate"].eq(candidate)]
        expected_cells = {
            (u, h) for u in ("U10", "U7") for h in HORIZONS
        }
        candidate_cells = set(zip(subset["universe"], subset["horizon"].astype(int)))
        if candidate_cells != expected_cells:
            continue
        passes = True
        for row_key in expected_cells:
            cell = subset.loc[
                subset["universe"].eq(row_key[0]) & subset["horizon"].eq(row_key[1])
            ].set_index("metric")
            mean_row = cell.loc["mean_log_return_diff"]
            es_row = cell.loc["es05_log_return_diff"]
            # T2 is a hindsight ranking ceiling. A risk overlay may be retained
            # only when its ES improves significantly and expectancy is not
            # significantly worse; it never replaces T2 as the ranking target.
            es_improves = (
                es_row["difference_candidate_minus_t2"] > 0
                and es_row["p_holm"] < 0.05
            )
            expectancy_not_significantly_worse = (
                mean_row["difference_candidate_minus_t2"] >= 0
                or mean_row["p_holm"] >= 0.05
            )
            passes = passes and es_improves and expectancy_not_significantly_worse
        if passes:
            risk_qualified.append(candidate)

    if risk_qualified:
        es_means = inference.loc[
            inference["candidate"].isin(risk_qualified)
            & inference["metric"].eq("es05_log_return_diff")
        ].groupby("candidate")["difference_candidate_minus_t2"].mean()
        overlay = str(es_means.idxmax())
        decision = (
            f"**Primary target: T2. Retained risk overlay: {overlay}.** Its 5% "
            "lower-tail expected shortfall improves significantly in every "
            "U10/U7 × H5/H20 cell after Holm correction, while no cell shows a "
            "statistically significant expectancy deterioration. Absence of a "
            "significant decline is not a formal non-inferiority/equivalence result. "
            "This is an auxiliary risk transformation, not a replacement for T2."
        )
    else:
        overlay = "NONE"
        decision = (
            "**Primary target: T2, cross-sectional ranking/tercile target.** "
            "No T4 risk transformation clears the predeclared risk-overlay gate: "
            "a Holm-significant improvement in 5% lower-tail expected shortfall "
            "in every U10/U7 × H5/H20 cell without statistically significant "
            "expectancy deterioration. T3 remains the continuous return-magnitude "
            "auxiliary target; T1 remains a direction auxiliary label. T4 remains "
            "available as a separate risk input, but no tested T4 score is promoted "
            "as the default overlay."
        )
    winner = f"T2 + {overlay}"
    report_path = _validate_report_path(report_path)
    existing = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    marker = "## 9. Final target decision"
    if marker in existing:
        existing = existing.split(marker, 1)[0].rstrip()
    summary_view = summary[[
        "universe", "horizon", "method", "n_dates", "mean_log_return",
        "loss_share_pct", "p05_log_return", "es05_log_return",
        "downside_deviation", "worst_date_log_return",
    ]]
    inference_view = inference[[
        "universe", "horizon", "candidate", "metric",
        "difference_candidate_minus_t2", "ci_low", "ci_high", "p_value", "p_holm",
    ]]
    section = [
        marker, "",
        "This is the final Stage II hindsight comparison. It reads only the saved row-level Oracle panel; it does not reload SQLite, recompute H3-B, fit a model, or run OOS forecasting.",
        "",
        decision, "",
        "### Decision rule",
        "",
        "- All T2/T4 comparisons use the same H3-B-covered instruments on the same dates, separately for U10/U7 and H5/H20.",
        "- Each method selects an equal-weight top tercile. T2 is the realized-return top-tercile hindsight reference; T4a/T4c rank the same cross-section by their risk-transformed scores.",
        "- The paired endpoints are mean gross log return, share of negative date-level basket returns, and 5% lower-tail expected shortfall. Inference uses circular moving-block bootstrap over paired dates; Holm correction spans every T4 candidate across all four robustness cells, separately by endpoint.",
        "- T2 remains the primary ranking target: its realized top tercile is a hindsight ceiling, so it must not be treated as an achievable model or strategy. A T4 score is retained as a risk overlay only if 5% ES improves significantly (Holm-adjusted p < 0.05) in every U10/U7 × H5/H20 cell and no cell shows a statistically significant expectancy deterioration. Otherwise no T4 score is promoted as the default overlay.",
        "",
        "### Common-sample portfolio diagnostics",
        "",
        _markdown_table(summary_view, list(summary_view.columns)),
        "",
        "Returns are decimal log-return units. These are date-level hindsight selection diagnostics, not realized strategy PnL: all candidate labels use future outcomes, target windows overlap, and execution costs are absent.",
        "",
        "### Paired differences versus T2",
        "",
        _markdown_table(inference_view, list(inference_view.columns)),
        "",
        "Positive mean-return difference is better. Positive ES5 difference means a less severe lower tail. Negative loss-share difference means fewer negative selected baskets. Confidence intervals and adjusted p-values, not raw point estimates, govern the decision. The overlay gate's absence of a significant expectancy decline is not a formal non-inferiority/equivalence test.",
        "",
        "### Final target roles",
        "",
        "- **T2 primary:** cross-sectional relative-ranking target, aligned with the Selector's choice problem.",
        "- **T3 auxiliary:** continuous log-return magnitude target; useful as a joint regression head or diagnostic, not a substitute for ranking.",
        "- **T1 auxiliary:** direction label; useful only as a separate probabilistic head, with exact-zero handling.",
        "- **T4 separate risk layer:** optional risk-aware score/constraint, promoted only if the paired risk-overlay gate is cleared; it never replaces T2 as the ranking target.",
        "- **T4b excluded:** Gaussian ES from the same EWMA sigma is a constant rescaling of T4a.",
        "",
        "This closes target-definition selection at the Oracle level only. It does not establish predictive skill. Forecastability of the frozen T2 target and any auxiliary heads is a later, separate model-evaluation question.",
        "",
    ]
    report_path.write_text(existing + "\n\n" + "\n".join(section), encoding="utf-8")
    manifest_path = output_dir / "oracle_run_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["stage_ii_target_decision"] = {
            "status": "COMPLETED",
            "method": "paired circular moving-block bootstrap",
            "common_sample": "valid target AND matched H3-B expanding EWMA forecast",
            "reference": "T2 realized-return top tercile",
            "candidates": score_cols,
            "robustness_cells": ["U10_H5", "U10_H20", "U7_H5", "U7_H20"],
            "endpoints": [
                "mean_log_return_diff", "loss_share_pct_diff", "es05_log_return_diff",
            ],
            "multiplicity": "Holm correction by endpoint across all candidates and robustness cells",
            "bootstrap_repetitions": int(bootstrap_repetitions),
            "primary_target": "T2",
            "risk_overlay": overlay,
            "decision_text": decision,
            "decision_rule": (
                "T4 is optional risk overlay only when ES5 improves significantly in all "
                "four robustness cells and no cell has significant expectancy deterioration; "
                "this is not a formal non-inferiority test."
            ),
        }
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
            encoding="utf-8",
        )
    print(f"[Oracle] Final target decision: {winner}; report: {report_path}", flush=True)
    return report_path, summary, inference


def _display_source_path(value: str) -> str:
    normalized = str(value).replace("\\", "/")
    marker = "data/gm_dataset/"
    if marker in normalized:
        return marker + normalized.split(marker, 1)[1]
    return Path(normalized).name if normalized else "n/a"


def _markdown_table(frame: pd.DataFrame, columns: list[str], headers: list[str] | None = None) -> str:
    if frame.empty:
        return "_Нет данных._"
    view = frame.loc[:, columns].copy()
    if headers:
        view.columns = headers

    def cell(value):
        if pd.isna(value):
            return "—"
        if isinstance(value, (float, np.floating)):
            return f"{value:.5f}"
        return str(value).replace("|", r"\|").replace("\n", " ")

    header = "| " + " | ".join(map(str, view.columns)) + " |"
    divider = "| " + " | ".join("---" for _ in view.columns) + " |"
    body = [
        "| " + " | ".join(cell(value) for value in row) + " |"
        for row in view.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *body])


def _validate_report_path(report_path: Path) -> Path:
    resolved = report_path.resolve()
    parts = {part.lower() for part in resolved.parts}
    if "docs" not in parts or "data" in parts:
        raise ValueError(
            "Human-readable Oracle Markdown must be written under docs/, never data/. "
            f"Received: {report_path}"
        )
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError("Oracle report path must remain inside the repository docs/ tree.") from exc
    return resolved


def _write_markdown_report(
    output_dir: Path,
    outputs: dict[str, pd.DataFrame],
    manifest: dict,
    elapsed_seconds: float,
    report_path: Path = DEFAULT_REPORT,
) -> Path:
    report_path = _validate_report_path(report_path)
    dates = outputs["oracle_date_metrics.csv"]
    inference = outputs["oracle_bootstrap_inference.csv"]
    coverage = outputs["oracle_coverage.csv"]
    agreement = outputs["oracle_rank_agreement.csv"]
    non_overlap = outputs["oracle_non_overlapping.csv"]
    classes = outputs["oracle_target_class_diagnostics.csv"]

    valid_dates = dates.loc[dates["n"].gt(0)].copy() if not dates.empty else dates
    grouped = valid_dates.groupby(["universe", "horizon", "score"], as_index=False).agg(
        n_dates=("decision_date", "nunique"),
        mean_n_instruments=("n", "mean"),
        mean_top_minus_mean=("top_minus_mean_log_return", "mean"),
        median_top_minus_mean=("top_minus_mean_log_return", "median"),
        mean_top1_return=("top1_realized_log_return", "mean"),
        mean_top3_return=("top3_mean_realized_log_return", "mean"),
        mean_cross_section=("cross_section_mean_log_return", "mean"),
        mean_matched_hindsight_top1=("matched_hindsight_top1_return", "mean"),
        mean_matched_hindsight_headroom=("matched_hindsight_top_minus_mean_log_return", "mean"),
        mean_selection_regret=("selection_regret_vs_matched_hindsight", "mean"),
        selected_top1_negative_share=("selected_top1_negative", "mean"),
        all_negative_share=("all_candidates_negative", "mean"),
    ) if not valid_dates.empty else pd.DataFrame()
    if not grouped.empty:
        grouped = grouped.merge(
            inference[["universe", "horizon", "score", "ci_low", "ci_high", "block_length_dates",
                       "matched_headroom_ci_low", "matched_headroom_ci_high",
                       "regret_ci_low", "regret_ci_high"]],
            on=["universe", "horizon", "score"], how="left",
        )
        grouped["selected_top1_negative_share"] *= 100
        grouped["all_negative_share"] *= 100
        grouped = grouped.sort_values(["universe", "horizon", "score"])

    if not coverage.empty:
        cov = coverage.groupby(["universe", "horizon_observations"], as_index=False).agg(
            rows=("rows", "sum"), valid_targets=("valid_targets", "sum"),
            t4_eligible_targets=("t4_eligible_targets", "sum"),
            valid_targets_without_h3b=("valid_targets_without_h3b", "sum"),
            h3b_forecasts_available=("h3b_forecasts_available", "sum"),
            vendor_assumption_rows=("vendor_assumption_rows", "sum"),
        )
        cov["target_coverage_pct"] = 100 * cov["valid_targets"] / cov["rows"].replace(0, np.nan)
        cov["h3b_coverage_pct_of_valid"] = (
            100 * cov["t4_eligible_targets"] / cov["valid_targets"].replace(0, np.nan)
        )
    else:
        cov = pd.DataFrame()
    t3 = outputs["oracle_t3_distribution.csv"]
    coverage_year = outputs["oracle_coverage_by_year.csv"]
    exclusions = outputs["oracle_exclusions.csv"]

    agree_summary = agreement.groupby(["left", "right"], as_index=False).agg(
        mean_spearman=("spearman", "mean"),
        median_spearman=("spearman", "median"),
        mean_kendall=("kendall", "mean"),
        n_dates=("decision_date", "nunique"),
    ) if not agreement.empty else pd.DataFrame()

    class_summary = classes.groupby(["universe", "horizon"], as_index=False).agg(
        n_dates=("decision_date", "nunique"),
        mean_positive_fraction=("t1_positive_fraction", "mean"),
        exact_zero_count=("t1_exact_zero_count", "sum"),
        mean_t2_top_minus_bottom=("t2_top_minus_bottom_return", "mean"),
        all_instruments_negative_share=("all_instruments_negative", "mean"),
    ) if not classes.empty else pd.DataFrame()
    if not class_summary.empty:
        class_summary["all_instruments_negative_share"] *= 100

    lines = [
        "# Selector Stage II — Oracle report",
        "",
        f"- **Status:** {manifest.get('status', 'UNKNOWN')}",
        f"- **Runtime:** {elapsed_seconds:.2f} sec ({elapsed_seconds / 60:.2f} min)",
        f"- **Panel rows (U10 + U7):** {int(manifest.get('panel_rows', 0) or 0):,}",
        f"- **Date-score observations:** {len(dates):,}",
        f"- **Decision panel SHA-256:** {manifest.get('target_source_sha256', 'n/a')}",
        f"- **H3-B forecasts SHA-256:** {manifest.get('h3b_forecast_source_sha256', 'n/a')}",
        f"- **Horizons:** {', '.join('H' + str(x) for x in manifest.get('horizons', []))}",
        f"- **Bootstrap:** {manifest.get('bootstrap', {}).get('repetitions', 0):,} repetitions; seed {manifest.get('bootstrap', {}).get('seed', 'n/a')}",
        "",
        "## 1. Coverage",
        "",
        "Denominators are explicit: target coverage = valid price targets / all panel rows. T4 eligibility = valid price targets with a matched H3-B expanding OOS EWMA forecast / valid price targets. H3-B forecasts outside valid target rows are reported separately and do not count as T4 coverage.",
        "",
        _markdown_table(cov, ["universe", "horizon_observations", "rows", "valid_targets",
            "target_coverage_pct", "t4_eligible_targets", "h3b_coverage_pct_of_valid",
            "valid_targets_without_h3b", "h3b_forecasts_available", "vendor_assumption_rows"],
            ["Universe", "H", "All panel rows", "Valid price targets",
             "Target coverage, %", "T4-eligible targets", "T4 / valid targets, %",
             "Valid targets missing H3-B", "All H3-B forecasts", "Vendor-assumption rows"]),
        "",
        "### Instrument-level coverage",
        "",
        _markdown_table(coverage, ["universe", "instrument_id", "horizon_observations", "rows",
            "valid_targets", "valid_target_pct_of_rows", "h3b_forecasts_available",
            "t4_eligible_targets", "h3b_pct_of_valid_targets", "valid_targets_without_h3b",
            "h3b_forecasts_outside_valid_targets", "mean_calendar_days", "median_calendar_days"],
            ["Universe", "Instrument", "H", "Rows", "Valid targets", "Target coverage, %",
             "H3-B forecasts", "T4 eligible", "T4 / valid targets, %",
             "Valid targets missing H3-B", "H3-B outside valid targets",
             "Mean interval, days", "Median interval, days"]),
        "",
        "This separates missing target data from missing risk forecasts. A low T4 count is not automatically a bad target: it can be an H3-B warm-up/OOS-coverage limitation. Conversely, if H3-B availability clusters by instrument or period, T4's eligible cross-section is compositionally selected.",
        "",
        "### Calendar-year coverage",
        "",
        _markdown_table(coverage_year, ["universe", "horizon_observations", "decision_year", "rows",
            "valid_targets", "h3b_forecasts_available", "t4_eligible_targets",
            "target_coverage_pct", "t4_pct_of_valid_targets"],
            ["Universe", "H", "Year", "Rows", "Valid targets", "H3-B forecasts",
             "T4 eligible", "Target coverage, %", "T4 / valid targets, %"]),
        "",
        "### Target exclusions by source status",
        "",
        _markdown_table(exclusions, ["universe", "horizon_observations", "target_status", "rows"],
            ["Universe", "H", "Target status", "Rows"]),
        "",
        "## 2. T1–T3 target diagnostics",
        "",
        "T1 is the realized sign label; T2 is the realized cross-sectional tercile; T3 is the realized log-return regression target. All three are hindsight target diagnostics, not model forecasts.",
        "",
        _markdown_table(t3, ["universe", "horizon", "n", "mean_log_return", "median_log_return",
            "std_log_return", "q01_log_return", "q05_log_return", "q25_log_return",
            "q75_log_return", "q95_log_return", "q99_log_return", "min_log_return",
            "max_log_return", "mean_simple_return", "median_simple_return",
            "positive_share_pct", "nonpositive_gross_wealth_rows"],
            ["Universe", "H", "N", "Mean log return", "Median log return", "Std log return",
             "P01", "P05", "P25", "P75", "P95", "P99", "Min", "Max",
             "Mean simple return", "Median simple return", "Positive, %", "r <= -1 rows"]),
        "",
        _markdown_table(class_summary, ["universe", "horizon", "n_dates", "mean_positive_fraction",
            "exact_zero_count", "mean_t2_top_minus_bottom", "all_instruments_negative_share"],
            ["Universe", "H", "Dates", "T1 positive fraction", "T1 exact-zero observations",
             "T2 top-minus-bottom tercile spread", "All instruments negative, %"]),
        "",
        "T3 return values are decimal units (0.01 = 1%). T3 is descriptive here. Using realized future T3 itself as a score would trivially reproduce the hindsight ranking and is not evidence of regression forecast quality. T3 predictive quality must later be evaluated from genuinely OOS predictions with regression losses and calibration diagnostics.",
        "",
        "## 3. Hindsight ranking and risk-adjusted score diagnostics",
        "",
        _markdown_table(grouped, ["universe", "horizon", "score", "n_dates", "mean_n_instruments",
            "mean_top_minus_mean", "ci_low", "ci_high", "mean_top1_return",
            "mean_matched_hindsight_top1", "mean_matched_hindsight_headroom",
            "matched_headroom_ci_low", "matched_headroom_ci_high", "mean_selection_regret",
            "regret_ci_low", "regret_ci_high", "mean_top3_return", "mean_cross_section",
            "selected_top1_negative_share", "all_negative_share", "block_length_dates"],
            ["Universe", "H", "Score", "Valid dates", "Mean instruments/date",
             "Selected top-1 minus matched cross-section", "Bootstrap CI low", "Bootstrap CI high",
             "Mean selected top-1", "Matched hindsight top-1", "Matched hindsight headroom",
             "Headroom CI low", "Headroom CI high", "Selection regret vs hindsight",
             "Regret CI low", "Regret CI high", "Mean top-3", "Matched cross-section mean",
             "Selected top-1 negative, %", "All candidates negative, %", "Block length, dates"]),
        "",
        "Each score is evaluated only on dates and instruments where that score is available. The matched hindsight top-1 is recalculated on exactly that same cross-section. Therefore selected top-1 cannot exceed its matched hindsight top-1; the difference is reported as selection regret. Valid dates and mean instruments/date expose the smaller H3-B-covered sample. These are hindsight diagnostics, not forecast skill or tradable strategy results.",
        "",
        "## 4. Rank agreement",
        "",
        _markdown_table(agree_summary, ["left", "right", "n_dates", "mean_spearman", "median_spearman", "mean_kendall"],
            ["Score A", "Score B", "Dates", "Mean Spearman", "Median Spearman", "Mean Kendall"]),
        "",
        "T4b Gaussian ES is a fixed positive multiple of the same EWMA sigma used by T4a. Its ranking is mathematically identical, so it is excluded from separate score comparisons and inference.",
        "",
        "## 5. Non-overlapping origin sensitivity",
        "",
        _markdown_table(non_overlap, ["universe", "horizon", "score", "calendar_stride_days",
            "n_origins", "mean_top_minus_mean_log_return", "mean_matched_hindsight_headroom",
            "mean_selection_regret"],
            ["Universe", "H", "Score", "Calendar stride, days", "Valid origins",
             "Selected top-1 minus matched cross-section", "Matched hindsight headroom",
             "Selection regret"]),
        "",
        "## 6. Method and interpretation limits",
        "",
        "- Targets are gross close-to-close research labels. No execution price, fees, spread, slippage, market impact, or fill model is included.",
        "- H5/H20 count usable observations, not equal calendar holding periods.",
        "- U10 includes vendor-continuous commodity assumptions; U7 excludes those instruments.",
        "- H3-B risk inputs are expanding walk-forward OOS forecasts and have limited coverage.",
        "- Circular moving-block bootstrap intervals are descriptive and do not establish predictability.",
        "- Overlapping target windows remain dependent; interpret bootstrap and non-overlap sensitivity together.",
        "- This Oracle uses realized future outcomes for hindsight diagnostics. It does not authorize a Selector architecture or source admission.",
        "",
        "## 7. Theoretical interpretation",
        "",
        "- **T1 — direction:** a binary sign target discards magnitude. Later model evaluation should use genuinely OOS probabilistic metrics (log loss/Brier score) and calibration, not classify the realized Oracle labels in-sample.",
        "- **T2 — relative ranking:** pointwise regression does not automatically optimize cross-sectional ordering. Ranking-specific objectives are a legitimate later challenger; see Poh et al. (2021), [Building Cross-Sectional Systematic Strategies by Learning to Rank](https://doi.org/10.3905/jfds.2021.1.060).",
        "- **T3 — return magnitude:** regression preserves magnitude in log-return units, but a good conditional-mean estimate need not produce the best ordering. Evaluate OOS MAE/RMSE and residual calibration separately from ranking metrics.",
        "- **T4 — risk transformation:** volatility scaling or a volatility penalty changes the economic objective; it is not free alpha. The risk estimate must be point-in-time and evaluated on the matched H3-B-covered sample. See CFA Institute, [The Impact of Volatility Targeting](https://rpc.cfainstitute.org/research/cfa-digest/2019/07/dig-v49-7-2).",
        "- **Redundancy and selection bias:** Gaussian ES from the same sigma is only a constant rescaling, while choosing among many lambdas/targets creates multiple-testing risk. PBO/CSCV can diagnose configuration-selection overfit but cannot replace chronological WF; see Bailey et al. (2017), [The Probability of Backtest Overfitting](https://doi.org/10.21314/JCF.2016.322).",
        "",
        "These references motivate distinct target families; they do not establish that any target is forecastable or economically superior in this dataset.",
        "",
        "## 8. Source and run configuration",
        "",
        f"- Target source: {_display_source_path(manifest.get('target_source', ''))}",
        f"- H3-B source: {_display_source_path(manifest.get('h3b_forecast_source', ''))}",
        f"- U10: {', '.join(manifest.get('universes', {}).get('U10', []))}",
        f"- U7: {', '.join(manifest.get('universes', {}).get('U7', []))}",
        f"- Risk model: {manifest.get('risk_forecast', {}).get('model', '')}, {manifest.get('risk_forecast', {}).get('wf_scheme', '')} OOS",
        f"- T4c lambda grid: {manifest.get('risk_forecast', {}).get('lambda_grid', [])}",
        "",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def run_oracle(
    panel_db: Path = DEFAULT_PANEL_DB,
    h3b_predictions: Path = DEFAULT_H3B_PREDICTIONS,
    output_dir: Path = DEFAULT_OUT,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> dict:
    run_started = time.perf_counter()
    print("[Oracle] 1/8 Loading canonical forward targets...", flush=True)
    targets, metadata = load_forward_targets(panel_db)
    print(f"[Oracle]    loaded {len(targets):,} target rows ({time.perf_counter() - run_started:.1f}s)", flush=True)

    print("[Oracle] 2/8 Loading H3-B expanding OOS forecasts...", flush=True)
    ewma = load_ewma_forecasts(h3b_predictions)
    print(f"[Oracle]    loaded {len(ewma):,} EWMA forecasts ({time.perf_counter() - run_started:.1f}s)", flush=True)

    print("[Oracle] 3/8 Building target panel and U10/U7 views...", flush=True)
    full = build_target_panel(targets, ewma)

    universe_frames = []
    for universe, mask in (("U10", full["u10"]), ("U7", full["u7"])):
        sub = full.loc[mask].copy()
        sub["universe"] = universe
        universe_frames.append(sub)
    panel = pd.concat(universe_frames, ignore_index=True)
    print(f"[Oracle]    panel: {len(panel):,} rows ({time.perf_counter() - run_started:.1f}s)", flush=True)

    # T4b is a constant positive rescaling of T4a and therefore has no
    # independent ranking information. Keep its panel column for traceability,
    # but do not report or bootstrap it as a separate candidate.
    score_cols = [
        "oracle_hindsight_score", "t4a_return_per_vol",
        *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID],
    ]
    print("[Oracle] 4/8 Calculating date-level hindsight diagnostics...", flush=True)
    dates = _oracle_date_metrics(panel, score_cols)
    print(f"[Oracle]    {len(dates):,} date-score rows ({time.perf_counter() - run_started:.1f}s)", flush=True)

    print("[Oracle] 5/8 Calculating rank agreement...", flush=True)
    # T4b is a fixed positive rescaling of T4a, so their ranks are identical
    # by construction; omit this redundant pairwise correlation calculation.
    rank_cols = ["t4a_return_per_vol", *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID]]
    agreement = _rank_agreement(panel, rank_cols)

    print("[Oracle] 6/8 Calculating non-overlap and target-class diagnostics...", flush=True)
    non_overlap = _non_overlapping_summary(dates, panel)
    class_diagnostics = _target_class_diagnostics(panel)

    print("[Oracle] 7/8 Running moving-block bootstrap...", flush=True)
    inference_rows = []
    for (universe, horizon, score), group in dates.groupby(
        ["universe", "horizon", "score"], sort=True
    ):
        source = panel.loc[
            panel["universe"].eq(universe)
            & panel["horizon_observations"].eq(horizon)
        ]
        block_length = _calendar_overlap_days(source, int(horizon))
        ordered = group.sort_values("decision_date")
        seed = SEED + horizon + len(inference_rows)
        ci = _moving_block_ci(
            ordered["top_minus_mean_log_return"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed,
        )
        matched_ci = _moving_block_ci(
            ordered["matched_hindsight_top_minus_mean_log_return"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed + 1000,
        )
        regret_ci = _moving_block_ci(
            ordered["selection_regret_vs_matched_hindsight"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed + 2000,
        )
        inference_rows.append({
            "universe": universe, "horizon": horizon, "score": score, **ci,
            "matched_headroom_ci_low": matched_ci["ci_low"],
            "matched_headroom_ci_high": matched_ci["ci_high"],
            "regret_ci_low": regret_ci["ci_low"],
            "regret_ci_high": regret_ci["ci_high"],
        })
        print(
            f"[Oracle]    bootstrap {len(inference_rows)}/24: {universe} H{horizon} {score} "
            f"({time.perf_counter() - run_started:.1f}s elapsed)",
            flush=True,
        )

    print("[Oracle] 8/8 Writing CSV outputs and run manifest...", flush=True)
    coverage = _coverage_diagnostics(panel)
    t3_distribution = _t3_distribution(panel)
    exclusions = (
        panel.groupby(["universe", "horizon_observations", "target_status"], dropna=False)
        .size().rename("rows").reset_index()
    )
    distribution = (
        panel.loc[panel["valid_target"]]
        .groupby(["universe", "horizon_observations"])["r_log"]
        .agg(
            n="count", mean="mean", std="std", skew="skew",
            min="min", q01=lambda x: x.quantile(0.01),
            q05=lambda x: x.quantile(0.05), median="median",
            q95=lambda x: x.quantile(0.95), q99=lambda x: x.quantile(0.99),
            max="max",
        ).reset_index()
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "oracle_target_panel.csv": panel,
        "oracle_date_metrics.csv": dates,
        "oracle_target_class_diagnostics.csv": class_diagnostics,
        "oracle_rank_agreement.csv": agreement,
        "oracle_non_overlapping.csv": non_overlap,
        "oracle_bootstrap_inference.csv": pd.DataFrame(inference_rows),
        "oracle_coverage.csv": coverage,
        "oracle_coverage_by_year.csv": _coverage_by_year(panel),
        "oracle_t3_distribution.csv": t3_distribution,
        "oracle_exclusions.csv": exclusions,
        "oracle_return_distribution.csv": distribution,
    }
    for name, frame in outputs.items():
        frame.to_csv(output_dir / name, index=False)

    manifest = {
        "experiment": "selector_stage_ii_oracle",
        "status": "COMPLETED",
        "panel_rows": int(len(panel)),
        "date_score_rows": int(len(dates)),
        "target_source": str(panel_db),
        "target_source_sha256": _sha256(panel_db),
        "h3b_forecast_source": str(h3b_predictions),
        "h3b_forecast_source_sha256": _sha256(h3b_predictions),
        "panel_metadata": metadata,
        "horizons": list(HORIZONS),
        "universes": {
            "U10": list(ASSET_IDS),
            "U7": [x for x in ASSET_IDS if x not in VENDOR_IDS],
        },
        "risk_forecast": {
            "model": EWMA_MODEL, "wf_scheme": "expanding",
            "source": "existing H3-B OOS predictions",
            "sigma_definition": "sqrt(cumulative forecast_rv)",
            "gaussian_es_alpha": ES_ALPHA,
            "lambda_grid": list(LAMBDA_GRID),
        },
        "bootstrap": {
            "method": "circular moving-block bootstrap over ordered decision dates",
            "repetitions": bootstrap_repetitions,
            "seed": SEED,
            "block_length_dates_by_horizon_and_universe": {
                f"{u}_H{h}": _calendar_overlap_days(
                    panel.loc[panel["universe"].eq(u) & panel["horizon_observations"].eq(h)], h
                )
                for u in ("U10", "U7") for h in HORIZONS
            },
        },
        "limitations": [
            "Oracle scores use realized future outcomes and are not forecasts.",
            "Targets are gross close-to-close research returns; no execution costs are modeled.",
            "H5/H20 count usable observations and do not imply equal calendar holding time.",
            "U10 includes vendor-continuous commodity assumptions; U7 excludes those instruments.",
            "H3-B expanding EWMA forecasts are available only on the historical OOS coverage; T4 eligibility is valid-target AND matched forecast availability.",
            "T4b Gaussian ES is a constant multiple of the same EWMA sigma as T4a and is not treated as an independent score.",
            "Matched hindsight benchmarks are recomputed on each score's exact available date/instrument cross-section.",
            "T4c is a gross-return risk penalty, not a net-return target.",
            "Moving-block inference is descriptive and does not establish predictability.",
        ],
    }
    (output_dir / "oracle_run_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    elapsed = time.perf_counter() - run_started
    report_path = _write_markdown_report(output_dir, outputs, manifest, elapsed, DEFAULT_REPORT)
    manifest["report_path"] = str(report_path.relative_to(ROOT))
    (output_dir / "oracle_run_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    print(f"[Oracle]    Markdown report: {report_path}", flush=True)
    print(
        f"[Oracle] COMPLETE: {len(panel):,} rows, {len(dates):,} date-score rows "
        f"in {elapsed:.1f}s. Output: {output_dir}",
        flush=True,
    )
    return {
        "output_dir": str(output_dir), "rows": len(panel), "dates": len(dates),
        "elapsed_seconds": round(elapsed, 2), "report_path": str(report_path), "manifest": manifest,
    }


def rebuild_matched_diagnostics(
    output_dir: Path,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> None:
    """Rebuild matched-sample metrics from the saved row-level panel.

    This deliberately avoids reloading raw sources or rerunning the full Oracle.
    """
    panel_path = output_dir / "oracle_target_panel.csv"
    if not panel_path.exists():
        raise FileNotFoundError(
            f"Saved row-level Oracle panel not found: {panel_path}. "
            "A full Oracle run is required to create it."
        )
    print("[Oracle] Loading saved row-level panel for matched-sample rebuild...", flush=True)
    panel = pd.read_csv(panel_path, parse_dates=["decision_date"])
    score_cols = [
        "oracle_hindsight_score", "t4a_return_per_vol",
        *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID],
    ]
    required = {
        "universe", "horizon_observations", "decision_date", "valid_target",
        "r_log", *score_cols, "target_interval_calendar_days",
    }
    missing = sorted(required - set(panel.columns))
    if missing:
        raise RuntimeError(f"Saved Oracle panel lacks columns needed for matched rebuild: {missing}")

    dates = _oracle_date_metrics(panel, score_cols)
    non_overlap = _non_overlapping_summary(dates, panel)
    inference_rows = []
    groups = list(dates.groupby(["universe", "horizon", "score"], sort=True))
    for index, ((universe, horizon, score), group) in enumerate(groups, start=1):
        source = panel.loc[
            panel["universe"].eq(universe)
            & panel["horizon_observations"].eq(horizon)
        ]
        block_length = _calendar_overlap_days(source, int(horizon))
        ordered = group.sort_values("decision_date")
        seed = SEED + int(horizon) + index - 1
        ci = _moving_block_ci(
            ordered["top_minus_mean_log_return"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed,
        )
        matched_ci = _moving_block_ci(
            ordered["matched_hindsight_top_minus_mean_log_return"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed + 1000,
        )
        regret_ci = _moving_block_ci(
            ordered["selection_regret_vs_matched_hindsight"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions, seed=seed + 2000,
        )
        inference_rows.append({
            "universe": universe, "horizon": int(horizon), "score": score, **ci,
            "matched_headroom_ci_low": matched_ci["ci_low"],
            "matched_headroom_ci_high": matched_ci["ci_high"],
            "regret_ci_low": regret_ci["ci_low"],
            "regret_ci_high": regret_ci["ci_high"],
        })
        print(f"[Oracle] Matched bootstrap {index}/{len(groups)}: {universe} H{horizon} {score}", flush=True)

    dates.to_csv(output_dir / "oracle_date_metrics.csv", index=False)
    coverage = _coverage_diagnostics(panel)
    t3_distribution = _t3_distribution(panel)
    coverage.to_csv(output_dir / "oracle_coverage.csv", index=False)
    _coverage_by_year(panel).to_csv(output_dir / "oracle_coverage_by_year.csv", index=False)
    t3_distribution.to_csv(output_dir / "oracle_t3_distribution.csv", index=False)
    non_overlap.to_csv(output_dir / "oracle_non_overlapping.csv", index=False)
    pd.DataFrame(inference_rows).to_csv(output_dir / "oracle_bootstrap_inference.csv", index=False)
    manifest_path = output_dir / "oracle_run_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["date_score_rows"] = int(len(dates))
        manifest["matched_sample_rebuild"] = {
            "status": "COMPLETED",
            "source": "saved oracle_target_panel.csv",
            "bootstrap_repetitions": int(bootstrap_repetitions),
            "score_set": score_cols,
            "matched_benchmark": "realized maximum on the exact score-available date/instrument cross-section",
        }
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
            encoding="utf-8",
        )
    print("[Oracle] Matched-sample diagnostics rebuilt from saved panel.", flush=True)


def generate_report_from_existing(
    output_dir: Path,
    elapsed_seconds: float | None = None,
    panel_rows: int | None = None,
    report_path: Path = DEFAULT_REPORT,
) -> Path:
    manifest_path = output_dir / "oracle_run_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Oracle manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if panel_rows is not None:
        manifest["panel_rows"] = int(panel_rows)
    if elapsed_seconds is None:
        elapsed_seconds = float(manifest.get("elapsed_seconds", 0.0))

    names = [
        "oracle_date_metrics.csv",
        "oracle_bootstrap_inference.csv",
        "oracle_coverage.csv",
        "oracle_coverage_by_year.csv",
        "oracle_exclusions.csv",
        "oracle_rank_agreement.csv",
        "oracle_non_overlapping.csv",
        "oracle_target_class_diagnostics.csv",
        "oracle_t3_distribution.csv",
    ]
    outputs = {}
    for name in names:
        path = output_dir / name
        if not path.exists():
            raise FileNotFoundError(f"Oracle output missing: {path}")
        outputs[name] = pd.read_csv(path)
    written = _write_markdown_report(output_dir, outputs, manifest, elapsed_seconds, report_path)
    manifest["report_path"] = str(written.relative_to(ROOT.resolve()))
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    return written


def refresh_descriptive_diagnostics(
    output_dir: Path,
    report_path: Path = DEFAULT_REPORT,
) -> Path:
    """Refresh only T3 and coverage from the saved panel, preserving matched inference."""
    panel_path = output_dir / "oracle_target_panel.csv"
    if not panel_path.exists():
        raise FileNotFoundError(
            f"Saved row-level Oracle panel not found: {panel_path}. "
            "Run the full Oracle once to create it."
        )
    print("[Oracle] Loading saved panel for T3 and coverage only...", flush=True)
    panel = pd.read_csv(panel_path)
    required = {
        "universe", "instrument_id", "horizon_observations", "decision_date",
        "valid_target", "r_log", "target_return", "target_status",
        "sigma_hat", "exact_zero_return", "target_interval_calendar_days",
    }
    missing = sorted(required - set(panel.columns))
    if missing:
        raise RuntimeError(f"Saved Oracle panel lacks descriptive fields: {missing}")
    coverage = _coverage_diagnostics(panel)
    t3_distribution = _t3_distribution(panel)
    coverage.to_csv(output_dir / "oracle_coverage.csv", index=False)
    _coverage_by_year(panel).to_csv(output_dir / "oracle_coverage_by_year.csv", index=False)
    t3_distribution.to_csv(output_dir / "oracle_t3_distribution.csv", index=False)
    print(
        f"[Oracle] Wrote {len(coverage)} instrument-coverage rows and "
        f"{len(t3_distribution)} T3 distribution rows.",
        flush=True,
    )
    report = generate_report_from_existing(output_dir, report_path=report_path)
    print(f"[Oracle] Updated report: {report}", flush=True)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Selector Stage II hindsight Oracle.")
    parser.add_argument("--panel-db", type=Path, default=DEFAULT_PANEL_DB)
    parser.add_argument("--h3b-predictions", type=Path, default=DEFAULT_H3B_PREDICTIONS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT,
                        help="Directory for machine-readable Oracle artifacts (CSV/JSON).")
    parser.add_argument("--report-path", type=Path, default=DEFAULT_REPORT,
                        help="Human-readable Markdown report path under docs/.")
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    parser.add_argument("--report-only", action="store_true",
                        help="Build Markdown report from existing Oracle CSV outputs.")
    parser.add_argument("--rebuild-matched", action="store_true",
                        help="Rebuild matched-sample diagnostics from the saved row-level panel, without rerunning data preparation.")
    parser.add_argument("--finalize-stage-ii", action="store_true",
                        help="One-command final target comparison/report from the saved row-level Oracle panel.")
    parser.add_argument("--refresh-descriptive", action="store_true",
                        help="Fast path: rebuild only T3 distribution and decomposed coverage from the saved panel, preserving existing matched inference.")
    parser.add_argument("--elapsed-seconds", type=float, default=None,
                        help="Original Oracle runtime to record in a report-only run.")
    parser.add_argument("--panel-rows", type=int, default=None,
                        help="Original combined U10+U7 panel row count for a report-only run.")
    args = parser.parse_args()
    if args.finalize_stage_ii:
        finalize_stage_ii_target_decision(
            args.output_dir, args.report_path, args.bootstrap_repetitions,
        )
        return
    if args.refresh_descriptive:
        report_path = refresh_descriptive_diagnostics(
            args.output_dir, report_path=args.report_path,
        )
        print(f"[Oracle] Descriptive diagnostics refreshed: {report_path}", flush=True)
        return
    if args.rebuild_matched:
        rebuild_matched_diagnostics(args.output_dir, args.bootstrap_repetitions)
        report_path = generate_report_from_existing(
            args.output_dir, elapsed_seconds=args.elapsed_seconds, panel_rows=args.panel_rows,
            report_path=args.report_path,
        )
        print(f"[Oracle] Matched-sample report written: {report_path}", flush=True)
        return
    if args.report_only:
        report_path = generate_report_from_existing(
            args.output_dir, elapsed_seconds=args.elapsed_seconds, panel_rows=args.panel_rows,
            report_path=args.report_path,
        )
        print(f"[Oracle] Markdown report written: {report_path}", flush=True)
        return
    result = run_oracle(
        panel_db=args.panel_db,
        h3b_predictions=args.h3b_predictions,
        output_dir=args.output_dir,
        bootstrap_repetitions=args.bootstrap_repetitions,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
