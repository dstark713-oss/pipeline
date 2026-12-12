from __future__ import annotations

import argparse
import json
import sqlite3
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from .volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, PROCESSING_VERSION, InstrumentSeries, load_decision_dates

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "c1_association"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_c1_association_report.md"
SERIES_IDS = ("IMOEX", "RGBI", "SP500_INDEX", "VIX", "CNYRUB_TOM")
PAIRINGS = (
    ("IMOEX", "SP500_INDEX", "SP500_daily_log_return"),
    ("IMOEX", "VIX", "VIX_daily_log_change"),
    ("RGBI", "CNYRUB_TOM", "CNYRUB_daily_log_return"),
)
PRIMARY_HORIZONS = (1, 5)
SECONDARY_HORIZONS = (20,)
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_REPETITIONS = 9999
BOOTSTRAP_SEED = 29
PRIMARY_FAMILY_SIZE = 6


def _load_c1_inputs(input_db: Path, decision_panel_db: Path):
    """Load only the five C1 series and validate the canonical PIT calendar."""
    if not input_db.exists():
        raise FileNotFoundError(f"Processed SQLite not found: {input_db}")
    conn = sqlite3.connect(input_db.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Expected processing version {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        placeholders = ",".join("?" for _ in SERIES_IDS)
        available = {
            row[0] for row in conn.execute(
                f"SELECT DISTINCT instrument_id FROM observations WHERE instrument_id IN ({placeholders})",
                SERIES_IDS,
            )
        }
        missing = sorted(set(SERIES_IDS) - available)
        if missing:
            raise RuntimeError(f"C1 series missing from processed DB: {missing}")
        rows = conn.execute(
            f"""SELECT instrument_id, observation_date, close, status, continuity_segment
                FROM observations
                WHERE instrument_id IN ({placeholders})
                ORDER BY instrument_id, observation_date, source_candle_time""",
            SERIES_IDS,
        ).fetchall()
    finally:
        conn.close()

    grouped = {iid: [] for iid in SERIES_IDS}
    for row in rows:
        grouped[row["instrument_id"]].append(dict(row))
    series = {}
    for iid in SERIES_IDS:
        usable = [r for r in grouped[iid] if r["status"] == "USABLE" and r["close"] is not None]
        dates = np.asarray([r["observation_date"] for r in usable], dtype="datetime64[D]")
        closes = np.asarray([r["close"] for r in usable], dtype=float)
        segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
        returns = np.full(len(usable), np.nan, dtype=float)
        if len(usable) > 1:
            valid = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
            indices = np.flatnonzero(valid) + 1
            returns[indices] = np.log(closes[indices] / closes[indices - 1])
        series[iid] = InstrumentSeries(
            iid, dates, closes, segments, returns,
            np.asarray([r["status"] for r in usable], dtype=object),
        )
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    return metadata, series, decision_dates


def build_c1_panel(series: dict[str, InstrumentSeries], decision_dates: np.ndarray) -> pd.DataFrame:
    """Strict-prior external changes versus future cumulative target returns."""
    records = []
    for target_id, predictor_id, feature_name in PAIRINGS:
        target, predictor = series[target_id], series[predictor_id]
        seen_target_closes = set()
        for decision_date in decision_dates:
            decision = np.datetime64(decision_date, "D")
            target_prior = int(np.searchsorted(target.dates, decision, side="left") - 1)
            target_future = int(np.searchsorted(target.dates, decision, side="left"))
            if target_prior < 0:
                continue
            target_source_date = target.dates[target_prior]
            if str(target_source_date) in seen_target_closes:
                continue
            seen_target_closes.add(str(target_source_date))

            predictor_prior = int(np.searchsorted(predictor.dates, decision, side="left") - 1)
            predictor_value, predictor_date, predictor_age = np.nan, pd.NaT, np.nan
            predictor_status = "NO_PRIOR_OBSERVATION"
            if predictor_prior >= 0:
                predictor_date = pd.Timestamp(predictor.dates[predictor_prior])
                predictor_age = int((decision - predictor.dates[predictor_prior]).astype("timedelta64[D]").astype(int))
                candidate = predictor.returns[predictor_prior]
                if np.isfinite(candidate):
                    predictor_value = float(candidate)
                    predictor_status = "OK"
                else:
                    predictor_status = "LATEST_PRIOR_RETURN_INVALID"

            own_features = {}
            for window in (1, 5, 20):
                start_index = target_prior - window + 1
                own_values = target.returns[start_index:target_prior + 1] if start_index >= 1 else np.asarray([])
                own_features[f"own_return_{window}"] = (
                    float(np.sum(own_values))
                    if len(own_values) == window and np.isfinite(own_values).all()
                    else np.nan
                )

            row = {
                "decision_date": pd.Timestamp(decision),
                "target_instrument": target_id,
                "predictor_instrument": predictor_id,
                "feature_name": feature_name,
                "target_source_close_date": pd.Timestamp(target_source_date),
                "predictor_source_close_date": predictor_date,
                "predictor_age_days": predictor_age,
                "predictor_return": predictor_value,
                "predictor_status": predictor_status,
                **own_features,
            }
            for horizon in (1, 5, 20):
                end_index = target_future + horizon - 1
                future_value, target_status, end_date = np.nan, "NO_FUTURE_HORIZON", pd.NaT
                if target_future < len(target.dates) and end_index < len(target.dates):
                    future_returns = target.returns[target_future:target_future + horizon]
                    end_date = pd.Timestamp(target.dates[end_index])
                    if (
                        len(future_returns) == horizon
                        and np.isfinite(future_returns).all()
                        and target.segments[target_prior] == target.segments[end_index]
                    ):
                        future_value = float(np.sum(future_returns))
                        target_status = "OK"
                    else:
                        target_status = "CONTINUITY_BREAK_OR_INVALID_RETURN"
                row[f"future_return_h{horizon}"] = future_value
                row[f"target_end_close_date_h{horizon}"] = end_date
                row[f"target_status_h{horizon}"] = target_status
            records.append(row)
    panel = pd.DataFrame.from_records(records)
    if panel.empty:
        raise RuntimeError("C1 panel is empty after strict-prior construction")
    return panel.sort_values(
        ["target_instrument", "predictor_instrument", "decision_date"]
    ).reset_index(drop=True)


def _block_indices(n: int, repetitions: int, block_length: int, rng: np.random.Generator) -> np.ndarray:
    """Circular moving blocks over the complete ordered target timeline."""
    if n < 1:
        raise ValueError("timeline must contain at least one observation")
    blocks = int(np.ceil(n / block_length))
    starts = rng.integers(0, n, size=(repetitions, blocks))
    offsets = np.arange(block_length)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(repetitions, -1)[:, :n]


def _bootstrap_rho_samples(
    x: np.ndarray,
    y: np.ndarray,
    valid_mask: np.ndarray | None = None,
    repetitions: int = BOOTSTRAP_REPETITIONS,
    block_length: int = BOOTSTRAP_BLOCK,
    seed: int = BOOTSTRAP_SEED,
    batch_size: int = 128,
) -> tuple[np.ndarray, np.ndarray]:
    """Resample contiguous positions first, then apply the original validity mask.

    Missing predictor/target observations remain missing inside each sampled block.
    This prevents the previous implementation from joining observations separated
    by invalid rows and falsely treating them as consecutive target observations.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or len(x) != len(y):
        raise ValueError("x and y must be one-dimensional arrays of equal length")
    if repetitions < 1 or block_length < 1:
        raise ValueError("repetitions and block_length must be positive")
    mask = np.isfinite(x) & np.isfinite(y)
    if valid_mask is not None:
        supplied = np.asarray(valid_mask, dtype=bool)
        if supplied.shape != mask.shape:
            raise ValueError("valid_mask must have the same shape as x and y")
        mask &= supplied
    timeline_n = len(x)
    if timeline_n < 2 * block_length:
        return np.asarray([], dtype=float), np.asarray([], dtype=int)

    rng = np.random.default_rng(seed)
    estimates: list[np.ndarray] = []
    effective_ns: list[np.ndarray] = []
    for start in range(0, repetitions, batch_size):
        count = min(batch_size, repetitions - start)
        sampled = _block_indices(timeline_n, count, block_length, rng)
        selected = mask[sampled]
        n_valid = selected.sum(axis=1)
        effective_ns.append(n_valid.astype(int))

        # NaN-aware row-wise ranks preserve each replicate's missingness pattern.
        sx = np.where(selected, x[sampled], np.nan)
        sy = np.where(selected, y[sampled], np.nan)
        rx = rankdata(sx, axis=1, nan_policy="omit")
        ry = rankdata(sy, axis=1, nan_policy="omit")
        safe_n = np.maximum(n_valid, 1)
        rx_mean = np.nansum(rx, axis=1) / safe_n
        ry_mean = np.nansum(ry, axis=1) / safe_n
        rx = np.where(selected, rx - rx_mean[:, None], 0.0)
        ry = np.where(selected, ry - ry_mean[:, None], 0.0)
        numerator = np.sum(rx * ry, axis=1)
        denominator = np.sqrt(np.sum(rx * rx, axis=1) * np.sum(ry * ry, axis=1))
        estimates.append(np.divide(
            numerator, denominator, out=np.full(count, np.nan),
            where=(denominator > 0) & (n_valid >= 3),
        ))
    return np.concatenate(estimates), np.concatenate(effective_ns)


def _bootstrap_summary(
    observed: float, boot: np.ndarray, effective_ns: np.ndarray
) -> dict:
    boot = np.asarray(boot, dtype=float)
    effective_ns = np.asarray(effective_ns, dtype=int)
    finite_boot = boot[np.isfinite(boot)]
    effective_summary = {
        "bootstrap_effective_n_min": int(effective_ns.min()) if len(effective_ns) else 0,
        "bootstrap_effective_n_p10": float(np.quantile(effective_ns, .10)) if len(effective_ns) else np.nan,
        "bootstrap_effective_n_median": float(np.median(effective_ns)) if len(effective_ns) else np.nan,
        "bootstrap_effective_n_p90": float(np.quantile(effective_ns, .90)) if len(effective_ns) else np.nan,
        "bootstrap_effective_n_max": int(effective_ns.max()) if len(effective_ns) else 0,
    }
    if not len(finite_boot) or not np.isfinite(observed):
        return {
            "ci95_low": np.nan, "ci95_high": np.nan, "p_value": np.nan,
            "bootstrap_valid": 0, **effective_summary,
        }
    p_value = (
        np.count_nonzero(np.abs(finite_boot - observed) >= abs(observed)) + 1
    ) / (len(finite_boot) + 1)
    low, high = np.quantile(finite_boot, [0.025, 0.975])
    return {
        "ci95_low": float(low), "ci95_high": float(high),
        "p_value": float(p_value), "bootstrap_valid": int(len(finite_boot)),
        **effective_summary,
    }

def _bootstrap_spearman(
    x: np.ndarray, y: np.ndarray, repetitions: int = BOOTSTRAP_REPETITIONS,
    block_length: int = BOOTSTRAP_BLOCK, seed: int = BOOTSTRAP_SEED,
    batch_size: int = 128, valid_mask: np.ndarray | None = None,
) -> dict:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    mask = np.isfinite(x) & np.isfinite(y)
    if valid_mask is not None:
        mask &= np.asarray(valid_mask, dtype=bool)
    observed = _rho(pd.Series(x[mask]), pd.Series(y[mask])) if mask.sum() >= 3 else np.nan
    if not np.isfinite(observed):
        return _bootstrap_summary(np.nan, np.asarray([]), np.asarray([], dtype=int))
    boot, effective_ns = _bootstrap_rho_samples(
        x, y, mask, repetitions, block_length, seed, batch_size
    )
    return _bootstrap_summary(observed, boot, effective_ns)


def _bootstrap_rho_difference(
    pre_x: np.ndarray, pre_y: np.ndarray, post_x: np.ndarray, post_y: np.ndarray,
    repetitions: int, block_length: int, seed: int,
) -> dict:
    """Exploratory post-minus-pre rho difference with independent within-regime blocks."""
    pre_mask = np.isfinite(pre_x) & np.isfinite(pre_y)
    post_mask = np.isfinite(post_x) & np.isfinite(post_y)
    pre_rho = _rho(pd.Series(pre_x[pre_mask]), pd.Series(pre_y[pre_mask]))
    post_rho = _rho(pd.Series(post_x[post_mask]), pd.Series(post_y[post_mask]))
    delta = post_rho - pre_rho if np.isfinite(pre_rho) and np.isfinite(post_rho) else np.nan
    empty = {
        "delta_ci95_low": np.nan, "delta_ci95_high": np.nan, "delta_p_value": np.nan,
        "bootstrap_valid": 0,
        "bootstrap_effective_n_pre_median": np.nan,
        "bootstrap_effective_n_pre_p10": np.nan,
        "bootstrap_effective_n_pre_p90": np.nan,
        "bootstrap_effective_n_post_median": np.nan,
        "bootstrap_effective_n_post_p10": np.nan,
        "bootstrap_effective_n_post_p90": np.nan,
    }
    if not np.isfinite(delta):
        return {"rho_pre": pre_rho, "rho_post": post_rho,
                "delta_post_minus_pre": np.nan, **empty}

    pre_boot, pre_effective_n = _bootstrap_rho_samples(
        pre_x, pre_y, pre_mask, repetitions, block_length, seed
    )
    post_boot, post_effective_n = _bootstrap_rho_samples(
        post_x, post_y, post_mask, repetitions, block_length, seed + 100003
    )
    # A regime shorter than two blocks returns no bootstrap samples. Align
    # only the common replication range before applying the finite-pair mask.
    common_repetitions = min(len(pre_boot), len(post_boot))
    pre_boot = pre_boot[:common_repetitions]
    post_boot = post_boot[:common_repetitions]
    pre_effective_n = pre_effective_n[:common_repetitions]
    post_effective_n = post_effective_n[:common_repetitions]
    paired_valid = np.isfinite(pre_boot) & np.isfinite(post_boot)
    delta_boot = post_boot[paired_valid] - pre_boot[paired_valid]
    n = len(delta_boot)
    if n:
        low, high = np.quantile(delta_boot, [0.025, 0.975])
        p_value = (
            np.count_nonzero(np.abs(delta_boot - delta) >= abs(delta)) + 1
        ) / (n + 1)
    else:
        low = high = p_value = np.nan

    paired_pre_n = pre_effective_n[paired_valid] if len(pre_effective_n) else np.asarray([], dtype=int)
    paired_post_n = post_effective_n[paired_valid] if len(post_effective_n) else np.asarray([], dtype=int)
    return {
        "rho_pre": pre_rho, "rho_post": post_rho, "delta_post_minus_pre": float(delta),
        "delta_ci95_low": float(low), "delta_ci95_high": float(high),
        "delta_p_value": float(p_value), "bootstrap_valid": int(n),
        "bootstrap_effective_n_pre_median": float(np.median(paired_pre_n)) if len(paired_pre_n) else np.nan,
        "bootstrap_effective_n_pre_p10": float(np.quantile(paired_pre_n, .10)) if len(paired_pre_n) else np.nan,
        "bootstrap_effective_n_pre_p90": float(np.quantile(paired_pre_n, .90)) if len(paired_pre_n) else np.nan,
        "bootstrap_effective_n_post_median": float(np.median(paired_post_n)) if len(paired_post_n) else np.nan,
        "bootstrap_effective_n_post_p10": float(np.quantile(paired_post_n, .10)) if len(paired_post_n) else np.nan,
        "bootstrap_effective_n_post_p90": float(np.quantile(paired_post_n, .90)) if len(paired_post_n) else np.nan,
    }

def _holm(p_values: list[float], family_size: int = PRIMARY_FAMILY_SIZE) -> list[float]:
    values = np.asarray(p_values, dtype=float)
    adjusted = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    if not len(valid):
        return adjusted.tolist()
    order = valid[np.argsort(values[valid])]
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (family_size - rank) * values[index])
        adjusted[index] = min(1.0, running)
    return adjusted.tolist()


def _rho(x: pd.Series, y: pd.Series) -> float:
    if len(x) < 3 or x.nunique() < 2 or y.nunique() < 2:
        return np.nan
    return float(spearmanr(x.to_numpy(float), y.to_numpy(float)).statistic)


def _association_results(
    panel: pd.DataFrame, repetitions: int, block_length: int, seed: int
) -> pd.DataFrame:
    rows = []
    for (target_id, predictor_id, feature_name), pair in panel.groupby(
        ["target_instrument", "predictor_instrument", "feature_name"]
    ):
        pair = pair.sort_values("target_source_close_date").reset_index(drop=True)
        for horizon in (1, 5, 20):
            valid_mask = (
                pair.predictor_status.eq("OK")
                & pair[f"target_status_h{horizon}"].eq("OK")
            ).to_numpy(dtype=bool)
            x = pair.predictor_return.to_numpy(float)
            y = pair[f"future_return_h{horizon}"].to_numpy(float)
            valid = pair.loc[valid_mask]
            rho = _rho(valid.predictor_return, valid[f"future_return_h{horizon}"])
            inference = _bootstrap_spearman(
                x, y, repetitions, block_length,
                seed + horizon + len(predictor_id), valid_mask=valid_mask,
            ) if np.isfinite(rho) else _bootstrap_summary(np.nan, np.asarray([]), np.asarray([], dtype=int))
            ages = valid.predictor_age_days.dropna()
            rows.append({
                "target_instrument": target_id, "predictor_instrument": predictor_id,
                "feature_name": feature_name, "horizon": horizon,
                "test_family": "primary" if horizon in (1, 5) else "secondary",
                "n": int(len(valid)), "timeline_n": int(len(pair)),
                "first_target_source_date": valid.target_source_close_date.min().date().isoformat() if len(valid) else None,
                "last_target_source_date": valid.target_source_close_date.max().date().isoformat() if len(valid) else None,
                "median_predictor_age_days": float(ages.median()) if len(ages) else np.nan,
                "p90_predictor_age_days": float(ages.quantile(.90)) if len(ages) else np.nan,
                "max_predictor_age_days": float(ages.max()) if len(ages) else np.nan,
                "spearman_rho": rho, **inference,
            })
    results = pd.DataFrame(rows)
    primary = results.test_family.eq("primary")
    results["holm_p_value"] = np.nan
    results.loc[primary, "holm_p_value"] = _holm(
        results.loc[primary, "p_value"].tolist(), PRIMARY_FAMILY_SIZE
    )
    return results


def _bootstrap_sensitivity(
    panel: pd.DataFrame, repetitions: int, seed: int,
    block_lengths: tuple[int, ...] = (20, 40, 60),
) -> pd.DataFrame:
    frames = []
    for block_length in block_lengths:
        result = _association_results(panel, repetitions, block_length, seed)
        result["block_length"] = block_length
        frames.append(result)
    return pd.concat(frames, ignore_index=True)


def _regime_stability(
    panel: pd.DataFrame, repetitions: int, seed: int,
    block_lengths: tuple[int, ...] = (20, 40, 60),
) -> pd.DataFrame:
    """Exploratory event-cut diagnostics with full within-regime timelines."""
    cutoffs = (
        ("2022-01-01", "calendar_2022"),
        ("2022-02-24", "russia_2022_02_24"),
        ("2022-11-30", "chatgpt_public_launch"),
        ("2024-05-13", "gpt_4o_launch"),
        ("2026-06-30", "claude_sonnet_5_launch"),
    )
    rows = []
    for (target_id, predictor_id, feature_name), pair in panel.groupby(
        ["target_instrument", "predictor_instrument", "feature_name"]
    ):
        pair = pair.sort_values("target_source_close_date").reset_index(drop=True)
        for horizon in (1, 5, 20):
            end_col = f"target_end_close_date_h{horizon}"
            base_valid = (
                pair.predictor_status.eq("OK")
                & pair[f"target_status_h{horizon}"].eq("OK")
            ).to_numpy(dtype=bool)
            x_all = pair.predictor_return.to_numpy(float)
            y_all = pair[f"future_return_h{horizon}"].to_numpy(float)
            for cutoff_text, event_name in cutoffs:
                cutoff = pd.Timestamp(cutoff_text)
                # Keep every target-timeline position within each regime. Rows
                # with invalid predictors/targets or a boundary-crossing target
                # are masked, not dropped, before moving-block resampling.
                pre_timeline_mask = pair.decision_date.lt(cutoff).to_numpy(dtype=bool)
                post_timeline_mask = pair.decision_date.ge(cutoff).to_numpy(dtype=bool)
                pre_valid = (
                    base_valid & pre_timeline_mask
                    & pair[end_col].lt(cutoff).fillna(False).to_numpy(dtype=bool)
                )
                post_valid = base_valid & post_timeline_mask

                # Slice to each regime's own chronological span, but retain
                # every row inside that span. Invalid rows remain NaN so block
                # sampling never traverses the other regime or compresses gaps.
                pre_x = np.where(pre_valid, x_all, np.nan)[pre_timeline_mask]
                pre_y = np.where(pre_valid, y_all, np.nan)[pre_timeline_mask]
                post_x = np.where(post_valid, x_all, np.nan)[post_timeline_mask]
                post_y = np.where(post_valid, y_all, np.nan)[post_timeline_mask]
                pre_rows = pair.loc[pre_valid]
                post_rows = pair.loc[post_valid]
                for block_length in block_lengths:
                    comparison = _bootstrap_rho_difference(
                        pre_x, pre_y, post_x, post_y, repetitions, block_length,
                        seed + horizon + len(predictor_id) + int(cutoff.strftime("%Y%m%d")) + block_length,
                    )
                    rows.append({
                        "target_instrument": target_id, "predictor_instrument": predictor_id,
                        "feature_name": feature_name, "horizon": horizon,
                        "event_cutoff": cutoff_text, "event_name": event_name,
                        "n_pre": int(pre_valid.sum()), "n_post": int(post_valid.sum()),
                        "pre_last_target_end_date": pre_rows[end_col].max().date().isoformat() if len(pre_rows) else None,
                        "post_first_decision_date": post_rows.decision_date.min().date().isoformat() if len(post_rows) else None,
                        "bootstrap_block_length": block_length, **comparison,
                        "interpretation": "exploratory_regime_diagnostic_not_causal",
                    })
    return pd.DataFrame(rows)

def _own_history_diagnostics(panel: pd.DataFrame) -> pd.DataFrame:
    """Descriptive own-market persistence ICs, kept outside the external test family."""
    rows = []
    for target_id, pair in panel.groupby("target_instrument"):
        pair = pair.sort_values("target_source_close_date").reset_index(drop=True)
        for feature_window in (1, 5, 20):
            feature = f"own_return_{feature_window}"
            for horizon in (1, 5, 20):
                valid = (
                    pair[feature].notna()
                    & pair[f"target_status_h{horizon}"].eq("OK")
                    & pair[f"future_return_h{horizon}"].notna()
                )
                sample = pair.loc[valid]
                rows.append({
                    "target_instrument": target_id,
                    "feature": feature,
                    "feature_window": feature_window,
                    "horizon": horizon,
                    "n": int(len(sample)),
                    "spearman_rho": _rho(
                        sample[feature], sample[f"future_return_h{horizon}"]
                    ),
                })
    return pd.DataFrame(rows)


def _temporal_stability(panel: pd.DataFrame) -> pd.DataFrame:
    """Chronological annual ICs; retain low-N years rather than hiding instability."""
    rows = []
    for (target_id, predictor_id, feature_name), pair in panel.groupby(
        ["target_instrument", "predictor_instrument", "feature_name"]
    ):
        for horizon in (1, 5, 20):
            valid = pair.loc[
                pair.predictor_status.eq("OK") & pair[f"target_status_h{horizon}"].eq("OK")
            ].copy()
            if valid.empty:
                continue
            valid["year"] = valid.target_source_close_date.dt.year
            for year, group in valid.groupby("year", sort=True):
                rows.append({
                    "target_instrument": target_id, "predictor_instrument": predictor_id,
                    "feature_name": feature_name, "horizon": horizon,
                    "diagnostic": "calendar_year", "window": str(year), "year": int(year),
                    "n": int(len(group)),
                    "spearman_rho": _rho(group.predictor_return, group[f"future_return_h{horizon}"]),
                    "sample_warning": "low_n_lt_30" if len(group) < 30 else "",
                })
            for year in sorted(valid.year.unique()):
                prefix = valid.loc[valid.year <= year]
                rows.append({
                    "target_instrument": target_id, "predictor_instrument": predictor_id,
                    "feature_name": feature_name, "horizon": horizon,
                    "diagnostic": "expanding_prefix", "window": f"through_{year}", "year": int(year),
                    "n": int(len(prefix)),
                    "spearman_rho": _rho(prefix.predictor_return, prefix[f"future_return_h{horizon}"]),
                    "sample_warning": "low_n_lt_30" if len(prefix) < 30 else "",
                })
            end_date = valid.target_source_close_date.max()
            rolling = valid.loc[valid.target_source_close_date >= end_date - pd.DateOffset(years=5)]
            rows.append({
                "target_instrument": target_id, "predictor_instrument": predictor_id,
                "feature_name": feature_name, "horizon": horizon,
                "diagnostic": "latest_rolling_5y",
                "window": f"{rolling.target_source_close_date.min().date()}_{end_date.date()}",
                "year": int(end_date.year), "n": int(len(rolling)),
                "spearman_rho": _rho(rolling.predictor_return, rolling[f"future_return_h{horizon}"]),
                "sample_warning": "low_n_lt_30" if len(rolling) < 30 else "",
            })
    return pd.DataFrame(rows)

def _fmt(value, digits: int = 4) -> str:
    return "NA" if value is None or pd.isna(value) else f"{float(value):.{digits}f}"


def _write_report(
    path: Path, metadata: dict, results: pd.DataFrame, stability: pd.DataFrame,
    own_history: pd.DataFrame, regime: pd.DataFrame, sensitivity: pd.DataFrame,
    repetitions: int, block_length: int, seed: int,
) -> None:
    primary = results[results.test_family.eq("primary")]
    secondary = results[results.test_family.eq("secondary")]
    lines = [
        "# Claude C1 — daily cross-market association results", "",
        "**Status:** generated report; local user run and review required.", "",
        "## Protocol", "",
        "- Time-series Spearman association; no ML and no threshold/trading rule.",
        "- Features use the latest observation strictly before each decision date.",
        "- H1/H5 are primary; H20 is secondary.",
        f"- Primary bootstrap: {repetitions:,} circular moving-block repetitions, block length {block_length}; base seed {seed}.",
        "- Blocks are sampled on the complete ordered target timeline. Predictor/target invalidity masks are applied after sampling; missing observations are not dropped before block construction.",
        "- 95% intervals are percentile intervals; two-sided p-values use the centered bootstrap distribution with a plus-one correction.",
        "- Holm correction applies only to the fixed six-test full-sample H1/H5 family.",
        "- Annual and event-cut diagnostics are exploratory, not additional confirmatory tests.", "",
        "## Primary H1/H5 family", "",
        "| Predictor → target | H | N | Spearman ρ | 95% block CI | raw p | Holm p | age median / p90 / max (days) | bootstrap valid | effective N median [p10, p90] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in primary.itertuples(index=False):
        lines.append(
            f"| {row.predictor_instrument} → {row.target_instrument} | H{row.horizon} | {row.n} "
            f"| {_fmt(row.spearman_rho)} | [{_fmt(row.ci95_low)}, {_fmt(row.ci95_high)}] "
            f"| {_fmt(row.p_value)} | {_fmt(row.holm_p_value)} "
            f"| {_fmt(row.median_predictor_age_days, 1)} / {_fmt(row.p90_predictor_age_days, 1)} / {_fmt(row.max_predictor_age_days, 1)} "
            f"| {row.bootstrap_valid} | {_fmt(row.bootstrap_effective_n_median, 1)} [{_fmt(row.bootstrap_effective_n_p10, 1)}, {_fmt(row.bootstrap_effective_n_p90, 1)}] |"
        )
    lines += [
        "", "## Secondary H20", "",
        "| Predictor → target | N | Spearman ρ | 95% block CI | raw p (descriptive) | age p90 / max (days) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in secondary.itertuples(index=False):
        lines.append(
            f"| {row.predictor_instrument} → {row.target_instrument} | {row.n} "
            f"| {_fmt(row.spearman_rho)} | [{_fmt(row.ci95_low)}, {_fmt(row.ci95_high)}] "
            f"| {_fmt(row.p_value)} | {_fmt(row.p90_predictor_age_days, 1)} / {_fmt(row.max_predictor_age_days, 1)} |"
        )
    annual = stability[stability.diagnostic.eq("calendar_year")].sort_values(
        ["target_instrument", "predictor_instrument", "horizon", "year"]
    )
    lines += [
        "", "## Annual temporal stability", "",
        "Chronological year-by-year estimates are the primary stability diagnostic. No annual p-values are used: adjacent horizons overlap and annual estimates are not independent confirmations. Low-N years remain visible and are flagged.",
        "",
        "| Predictor → target | H | Year | N | Spearman ρ | warning |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in annual.itertuples(index=False):
        lines.append(
            f"| {row.predictor_instrument} → {row.target_instrument} | H{row.horizon} | {row.year} "
            f"| {row.n} | {_fmt(row.spearman_rho)} | {row.sample_warning} |"
        )
    lines += [
        "", "## Regime and event-cut diagnostics", "",
        "Pre-period observations are retained only when the full future target interval ends strictly before the cutoff. Post-period observations require decision_date on or after the cutoff. This prevents H5/H20 target windows from crossing the event boundary in the pre sample. The post-minus-pre bootstrap resamples blocks independently within each regime. These are exploratory temporal comparisons, not causal event studies; each cutoff bundles multiple simultaneous market changes.",
        "",
        "| Predictor → target | H | Cutoff | Block | N pre | ρ pre | N post | ρ post | Δρ post−pre | 95% CI Δρ | p | bootstrap effective N pre/post median |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in regime.itertuples(index=False):
        lines.append(
            f"| {row.predictor_instrument} → {row.target_instrument} | H{row.horizon} | {row.event_cutoff} | {row.bootstrap_block_length} "
            f"| {row.n_pre} | {_fmt(row.rho_pre)} | {row.n_post} | {_fmt(row.rho_post)} "
            f"| {_fmt(row.delta_post_minus_pre)} | [{_fmt(row.delta_ci95_low)}, {_fmt(row.delta_ci95_high)}] "
            f"| {_fmt(row.delta_p_value)} | {_fmt(row.bootstrap_effective_n_pre_median, 1)} / {_fmt(row.bootstrap_effective_n_post_median, 1)} |"
        )
    lines += [
        "", "## Bootstrap block-length sensitivity", "",
        "The 40-observation block is primary. 20 and 60 are sensitivity checks only; they do not create new confirmatory families.",
        "",
        "| Predictor → target | H | Block | N | ρ | 95% CI | raw p | valid reps | effective N median |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in sensitivity.sort_values(
        ["target_instrument", "predictor_instrument", "horizon", "block_length"]
    ).itertuples(index=False):
        lines.append(
            f"| {row.predictor_instrument} → {row.target_instrument} | H{row.horizon} | {row.block_length} "
            f"| {row.n} | {_fmt(row.spearman_rho)} | [{_fmt(row.ci95_low)}, {_fmt(row.ci95_high)}] "
            f"| {_fmt(row.p_value)} | {row.bootstrap_valid} | {_fmt(row.bootstrap_effective_n_median, 1)} |"
        )
    lines += [
        "", "## Own-history association diagnostics (non-confirmatory)", "",
        "These descriptive ICs use the target instrument's latest return and trailing cumulative returns. They are outside the six-test external-predictor family and do not test incremental value.",
        "",
        "| Target | Own feature | H | N | Spearman ρ |",
        "|---|---|---:|---:|---:|",
    ]
    for row in own_history.itertuples(index=False):
        lines.append(
            f"| {row.target_instrument} | {row.feature} | H{row.horizon} | {row.n} | {_fmt(row.spearman_rho)} |"
        )
    lines += [
        "", "## Expanding and rolling diagnostics", "",
        "The complete expanding-prefix and latest rolling-5Y diagnostics are in temporal_stability.csv. Annual estimates above are shown directly because they are the primary stability check.", "",
        "## Provenance and limitations", "",
        f"- Processing version: {metadata.get('processing_version', 'unknown')}.",
        f"- Source inventory fingerprint: {metadata.get('source_inventory_fingerprint', 'unknown')}.",
        f"- Sample upper bound: {metadata.get('sample_upper_bound_inclusive', 'unknown')}.",
        "- Only IMOEX, RGBI, SP500_INDEX, VIX and CNYRUB_TOM were loaded.",
        "- Predictor age is reported as median, p90 and maximum; no arbitrary stale-value cutoff was applied.",
        "- Spearman detects monotonic association only. No causal mechanism or incremental value beyond own-market history is established.",
        "- Event dates are temporal breakpoints, not evidence that the named event caused any change. In particular, post-2022 comparisons include multiple confounds.",
        "- The post-2026-06-30 sample is short and must be interpreted with its reported N and interval, not as a decisive test of the AI-boom hypothesis.",
        "- Stage B Ridge is not run; it requires review of Stage A and a separate frozen design.", "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")

def run_experiment(input_db: Path = DEFAULT_DB, decision_panel_db: Path = DEFAULT_DECISION_DB,
                   output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
                   bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
                   block_length: int = BOOTSTRAP_BLOCK, seed: int = BOOTSTRAP_SEED) -> dict:
    started = time.perf_counter()
    metadata, series, decision_dates = _load_c1_inputs(input_db, decision_panel_db)
    panel = build_c1_panel(series, decision_dates)
    results = _association_results(panel, bootstrap_repetitions, block_length, seed)
    stability = _temporal_stability(panel)
    own_history = _own_history_diagnostics(panel)
    regime = _regime_stability(panel, bootstrap_repetitions, seed, (20, 40, 60))
    sensitivity = _bootstrap_sensitivity(panel, bootstrap_repetitions, seed, (20, 40, 60))
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "c1_panel.csv", index=False)
    results.to_csv(output_dir / "association_results.csv", index=False)
    stability.to_csv(output_dir / "temporal_stability.csv", index=False)
    own_history.to_csv(output_dir / "own_history_diagnostics.csv", index=False)
    regime.to_csv(output_dir / "regime_stability.csv", index=False)
    sensitivity.to_csv(output_dir / "bootstrap_sensitivity.csv", index=False)
    summary = {
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "series_ids": list(SERIES_IDS), "decision_dates": int(len(decision_dates)),
        "panel_rows": int(len(panel)), "bootstrap_repetitions": int(bootstrap_repetitions),
        "bootstrap_block_length_primary": int(block_length),
        "bootstrap_sensitivity_block_lengths": [20, 40, 60],
        "bootstrap_seed": int(seed),
        "bootstrap_p_value_method": "two_sided_centered_circular_block_bootstrap_full_timeline_mask_preserved",
        "regime_cutoffs": ["2022-01-01", "2022-02-24", "2022-11-30", "2024-05-13", "2026-06-30"],
        "regime_bootstrap_block_lengths": [20, 40, 60],
        "primary_family_size": PRIMARY_FAMILY_SIZE,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "runtime_status": "COMPLETED",
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_report(
        report_path, metadata, results, stability, own_history, regime, sensitivity,
        bootstrap_repetitions, block_length, seed,
    )
    print(
        f"[C1 Stage A] Completed: {len(panel):,} panel rows, {len(results)} full-sample associations, "
        f"{len(stability)} temporal rows, {len(regime)} regime rows, "
        f"{len(sensitivity)} sensitivity rows, {summary['elapsed_seconds']:.1f}s",
        flush=True,
    )
    return summary

def main() -> None:
    parser = argparse.ArgumentParser(description="C1 Stage A: daily cross-market time-series association")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    parser.add_argument("--block-length", type=int, default=BOOTSTRAP_BLOCK)
    parser.add_argument("--seed", type=int, default=BOOTSTRAP_SEED)
    args = parser.parse_args()
    run_experiment(
        input_db=args.input_db, decision_panel_db=args.decision_panel_db,
        output_dir=args.output_dir, report_path=args.report,
        bootstrap_repetitions=args.bootstrap_repetitions,
        block_length=args.block_length, seed=args.seed,
    )


if __name__ == "__main__":
    main()
