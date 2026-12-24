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
    return {
        "n": int(len(valid)),
        "top1_realized_log_return": float(ranked.iloc[0]["r_log"]),
        "top3_mean_realized_log_return": float(ranked.head(3)["r_log"].mean()),
        "cross_section_mean_log_return": float(valid["r_log"].mean()),
        "top_minus_mean_log_return": float(ranked.iloc[0]["r_log"] - valid["r_log"].mean()),
        "top_minus_bottom_log_return": float(
            ranked.head(1)["r_log"].mean() - ranked.tail(1)["r_log"].mean()
        ),
        "best_candidate_negative": bool(valid["r_log"].max() < 0),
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


def _non_overlapping_summary(frame: pd.DataFrame, horizon: int) -> pd.DataFrame:
    rows = []
    for (universe, score), group in frame.groupby(["universe", "score"], sort=True):
        group = group.sort_values("decision_date").drop_duplicates("decision_date")
        selected = group.iloc[::horizon]
        values = selected["top_minus_mean_log_return"].dropna().to_numpy(float)
        rows.append({
            "universe": universe, "horizon": horizon, "score": score,
            "n_origins": int(len(values)),
            "mean_top_minus_mean_log_return": float(np.mean(values)) if len(values) else np.nan,
        })
    return pd.DataFrame(rows)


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
        values = selected["top_minus_mean_log_return"].dropna().to_numpy(float)
        rows.append({
            "universe": universe, "horizon": int(horizon), "score": score,
            "calendar_stride_days": stride_days,
            "n_origins": int(len(values)),
            "mean_top_minus_mean_log_return": float(np.mean(values)) if len(values) else np.nan,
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

    score_cols = [
        "oracle_hindsight_score", "t4a_return_per_vol",
        "t4b_return_per_gaussian_es", *[f"t4c_lambda_{x:g}" for x in LAMBDA_GRID],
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
        ci = _moving_block_ci(
            group.sort_values("decision_date")["top_minus_mean_log_return"].to_numpy(float),
            block_length=block_length, repetitions=bootstrap_repetitions,
            seed=SEED + horizon + len(inference_rows),
        )
        inference_rows.append({"universe": universe, "horizon": horizon, "score": score, **ci})
        print(
            f"[Oracle]    bootstrap {len(inference_rows)}/28: {universe} H{horizon} {score} "
            f"({time.perf_counter() - run_started:.1f}s elapsed)",
            flush=True,
        )

    print("[Oracle] 8/8 Writing CSV outputs and run manifest...", flush=True)
    coverage = (
        panel.groupby(["universe", "instrument_id", "horizon_observations"], dropna=False)
        .agg(
            rows=("decision_date", "size"),
            valid_targets=("valid_target", "sum"),
            exact_zero_returns=("exact_zero_return", "sum"),
            valid_h3b_ewma=("sigma_hat", lambda x: int(x.notna().sum())),
            mean_calendar_days=("target_interval_calendar_days", "mean"),
            median_calendar_days=("target_interval_calendar_days", "median"),
            vendor_assumption_rows=("target_status", lambda x: int(x.eq("VENDOR_CONTINUOUS_ASSUMPTION").sum())),
        )
        .reset_index()
    )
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
        "oracle_exclusions.csv": exclusions,
        "oracle_return_distribution.csv": distribution,
    }
    for name, frame in outputs.items():
        frame.to_csv(output_dir / name, index=False)

    manifest = {
        "experiment": "selector_stage_ii_oracle",
        "status": "COMPLETED",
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
            "H3-B expanding EWMA forecasts are available only on the historical OOS coverage.",
            "T4b Gaussian ES is a constant multiple of the same EWMA sigma as T4a.",
            "T4c is a gross-return risk penalty, not a net-return target.",
            "Moving-block inference is descriptive and does not establish predictability.",
        ],
    }
    (output_dir / "oracle_run_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    elapsed = time.perf_counter() - run_started
    print(
        f"[Oracle] COMPLETE: {len(panel):,} rows, {len(dates):,} date-score rows "
        f"in {elapsed:.1f}s. Output: {output_dir}",
        flush=True,
    )
    return {
        "output_dir": str(output_dir), "rows": len(panel), "dates": len(dates),
        "elapsed_seconds": round(elapsed, 2), "manifest": manifest,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Selector Stage II hindsight Oracle.")
    parser.add_argument("--panel-db", type=Path, default=DEFAULT_PANEL_DB)
    parser.add_argument("--h3b-predictions", type=Path, default=DEFAULT_H3B_PREDICTIONS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    result = run_oracle(
        panel_db=args.panel_db,
        h3b_predictions=args.h3b_predictions,
        output_dir=args.output_dir,
        bootstrap_repetitions=args.bootstrap_repetitions,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
