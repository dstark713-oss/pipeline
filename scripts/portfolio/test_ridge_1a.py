from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.config import ADJUSTED_DB_PATH, PANEL_PATH
from scripts.experiments.stock_picking.data import load_panel, load_price_history
from scripts.experiments.stock_picking.targets import build_targets
PREDICTIONS_PATH = ROOT / "data/interim/stock_picking/models/combined_model_predictions.parquet"
FEATURES_PATH = ROOT / "data/interim/stock_picking/features/level1_features.parquet"
OUTPUT_PATH = ROOT / "docs/portfolio_management/ridge_1a_hypothesis_test_2026-12-08.md"

FOLDS = ("wf1", "wf2", "wf3", "wf4")
HORIZON = 20
TOP_N = 10
HAC_LAGS = 20
BLOCK_LENGTH = 20
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 20261208
TARGET_MATCH_ATOL = 1e-8
GROUPS = ("both", "rs_only", "ridge_only", "neither")


def _normal_two_sided_p(z: float) -> float:
    return float(math.erfc(abs(z) / math.sqrt(2.0)))


def _holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted: dict[str, float] = {}
    running = 0.0
    count = len(ordered)
    for rank, (name, p_value) in enumerate(ordered):
        candidate = min(1.0, (count - rank) * p_value)
        running = max(running, candidate)
        adjusted[name] = running
    return adjusted


def _nw_mean(series: np.ndarray, max_lags: int = HAC_LAGS) -> dict[str, float]:
    """Newey-West variance of a mean, retaining calendar positions and NaN gaps."""
    values = np.asarray(series, dtype="float64")
    valid = np.isfinite(values)
    n = int(valid.sum())
    if n < 2:
        return {"n": n, "mean": float(np.nanmean(values)) if n else np.nan,
                "se": np.nan, "lower": np.nan, "upper": np.nan, "p": np.nan}
    mean = float(np.nanmean(values))
    centered = values - mean
    gamma0 = float(np.nansum(centered * centered) / n)
    long_run_variance = gamma0
    lag_limit = min(max_lags, len(values) - 1)
    for lag in range(1, lag_limit + 1):
        left = centered[lag:]
        right = centered[:-lag]
        pair_valid = np.isfinite(left) & np.isfinite(right)
        if not pair_valid.any():
            continue
        covariance = float(np.sum(left[pair_valid] * right[pair_valid]) / n)
        bartlett = 1.0 - lag / (lag_limit + 1.0)
        long_run_variance += 2.0 * bartlett * covariance
    variance_of_mean = max(0.0, long_run_variance) / n
    se = math.sqrt(variance_of_mean)
    z = mean / se if se > 0 else (math.inf if mean > 0 else -math.inf if mean < 0 else 0.0)
    return {
        "n": n, "mean": mean, "se": se,
        "lower": mean - 1.96 * se, "upper": mean + 1.96 * se,
        "p": _normal_two_sided_p(z),
    }


def _circular_bootstrap_means(
    series: np.ndarray,
    *,
    reps: int,
    block_length: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Circular moving-block bootstrap over the full fold calendar, preserving NaN gaps."""
    values = np.asarray(series, dtype="float64")
    length = len(values)
    if length == 0:
        return np.full(reps, np.nan)
    block = min(block_length, length)
    blocks_needed = int(math.ceil(length / block))
    starts = rng.integers(0, length, size=(reps, blocks_needed))
    offsets = np.arange(block, dtype="int64")
    indices = ((starts[:, :, None] + offsets[None, None, :]) % length)
    indices = indices.reshape(reps, -1)[:, :length]
    sample = values[indices]
    finite = np.isfinite(sample)
    counts = finite.sum(axis=1)
    sums = np.where(finite, sample, 0.0).sum(axis=1)
    return np.divide(sums, counts, out=np.full(reps, np.nan), where=counts > 0)


def _combined_inference(by_fold: dict[str, np.ndarray], *, seed: int) -> dict:
    fold_stats = {fold: _nw_mean(by_fold[fold]) for fold in FOLDS}
    total_n = sum(item["n"] for item in fold_stats.values())
    if total_n == 0:
        raise ValueError("No matched date-level observations for the primary contrast.")
    weights = {
        fold: stats["n"] / total_n
        for fold, stats in fold_stats.items() if stats["n"] > 0
    }
    estimate = sum(weights[fold] * fold_stats[fold]["mean"] for fold in weights)
    variance = sum(
        weights[fold] ** 2 * fold_stats[fold]["se"] ** 2
        for fold in weights if np.isfinite(fold_stats[fold]["se"])
    )
    se = math.sqrt(max(0.0, variance))
    z = estimate / se if se > 0 else (math.inf if estimate > 0 else -math.inf if estimate < 0 else 0.0)

    rng = np.random.default_rng(seed)
    boot_by_fold = {}
    for fold in FOLDS:
        if fold in weights:
            boot_by_fold[fold] = _circular_bootstrap_means(
                by_fold[fold], reps=BOOTSTRAP_REPS,
                block_length=BLOCK_LENGTH, rng=rng,
            )
    bootstrap_numerator = np.zeros(BOOTSTRAP_REPS, dtype="float64")
    bootstrap_denominator = np.zeros(BOOTSTRAP_REPS, dtype="float64")
    for fold, weight in weights.items():
        draws = boot_by_fold[fold]
        available = np.isfinite(draws)
        bootstrap_numerator += weight * np.where(available, draws, 0.0)
        bootstrap_denominator += weight * available
    bootstrap = np.divide(
        bootstrap_numerator, bootstrap_denominator,
        out=np.full(BOOTSTRAP_REPS, np.nan), where=bootstrap_denominator > 0,
    )
    bootstrap = bootstrap[np.isfinite(bootstrap)]
    if len(bootstrap) < int(BOOTSTRAP_REPS * 0.95):
        raise ValueError("Too many circular-bootstrap replicates had no matched observations.")
    lower, upper = np.quantile(bootstrap, [0.025, 0.975])
    fold_means = {
        fold: fold_stats[fold]["mean"] if fold_stats[fold]["n"] else np.nan
        for fold in FOLDS
    }
    return {
        "n": int(total_n), "mean": float(estimate), "se": float(se),
        "hac_lower": float(estimate - 1.96 * se),
        "hac_upper": float(estimate + 1.96 * se),
        "hac_p": _normal_two_sided_p(z),
        "bootstrap_lower": float(lower), "bootstrap_upper": float(upper),
        "bootstrap_positive_share": float(np.mean(bootstrap > 0)),
        "fold_means": fold_means, "fold_stats": fold_stats,
    }


def _pct(value: float) -> str:
    return "—" if not np.isfinite(value) else f"{value:+.3%}"


def _fmt(value: float, digits: int = 4) -> str:
    return "—" if not np.isfinite(value) else f"{value:.{digits}f}"


def _load_inputs():
    required_paths = (PREDICTIONS_PATH, FEATURES_PATH, PANEL_PATH, ADJUSTED_DB_PATH)
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.exists()]
    if missing:
        raise FileNotFoundError("Required local inputs are missing: " + ", ".join(missing))
    panel = load_panel(PANEL_PATH)
    predictions = pd.read_parquet(PREDICTIONS_PATH)
    features = pd.read_parquet(FEATURES_PATH)
    tickers = sorted(panel["secid"].astype(str).str.upper().unique())
    start = pd.Timestamp(panel["tradedate"].min()) - pd.Timedelta(days=600)
    end = pd.Timestamp(panel["tradedate"].max())
    close, calendar = load_price_history(ADJUSTED_DB_PATH, tickers, start, end)
    return panel, predictions, features, close, calendar


def _prepare_sample(panel, predictions, features, close, calendar, targets=None):
    pred_required = {
        "formation_date", "secid", "horizon", "target", "fold_id",
        "fold_type", "algorithm", "target_value", "prediction",
    }
    feature_required = {"formation_date", "secid", "reference_rs_240_60_rank"}
    if pred_required - set(predictions.columns):
        raise ValueError(f"Prediction artifact missing columns: {sorted(pred_required - set(predictions.columns))}")
    if feature_required - set(features.columns):
        raise ValueError(f"Feature artifact missing columns: {sorted(feature_required - set(features.columns))}")

    pred = predictions.copy()
    pred["formation_date"] = pd.to_datetime(pred["formation_date"], errors="coerce")
    if pred["secid"].isna().any():
        raise ValueError("Prediction artifact contains missing SECIDs.")
    pred["secid"] = pred["secid"].astype(str).str.upper().str.strip()
    pred["fold_id"] = pred["fold_id"].astype(str)
    pred["fold_type"] = pred["fold_type"].astype(str)
    pred["algorithm"] = pred["algorithm"].astype(str).str.lower()
    pred["target"] = pred["target"].astype(str).str.upper()
    pred["horizon"] = pd.to_numeric(pred["horizon"], errors="coerce")
    pred["target_value"] = pd.to_numeric(pred["target_value"], errors="coerce")
    pred["prediction"] = pd.to_numeric(pred["prediction"], errors="coerce")
    pred = pred.loc[
        pred["algorithm"].eq("ridge") & pred["target"].eq("B")
        & pred["horizon"].eq(HORIZON) & pred["fold_id"].isin(FOLDS)
    ].copy()
    if pred.empty:
        raise ValueError("No Ridge / Target B / H20 predictions in wf1-wf4.")
    if pred["formation_date"].isna().any() or pred["secid"].eq("").any():
        raise ValueError("Filtered predictions contain invalid formation dates or SECIDs.")
    if not pred["fold_type"].eq("walk_forward").all():
        raise ValueError("Filtered predictions contain a non-walk-forward fold type.")
    if not np.isfinite(pred[["target_value", "prediction"]].to_numpy(dtype="float64")).all():
        raise ValueError("Filtered predictions contain non-finite target_value or prediction.")
    if pred.duplicated(["formation_date", "secid"]).any():
        raise ValueError("Filtered OOS predictions have duplicate date/SECID keys.")
    if set(pred["fold_id"].unique()) != set(FOLDS):
        raise ValueError(f"Expected folds {FOLDS}; found {sorted(pred['fold_id'].unique())}.")
    if pred.groupby("formation_date")["fold_id"].nunique().gt(1).any():
        raise ValueError("A formation date is assigned to multiple walk-forward folds.")

    feat = features[["formation_date", "secid", "reference_rs_240_60_rank"]].copy()
    feat["formation_date"] = pd.to_datetime(feat["formation_date"], errors="coerce")
    feat["secid"] = feat["secid"].astype(str).str.upper().str.strip()
    feat["reference_rs_240_60_rank"] = pd.to_numeric(feat["reference_rs_240_60_rank"], errors="coerce")
    if feat.duplicated(["formation_date", "secid"]).any():
        raise ValueError("Stage 2 feature artifact has duplicate date/SECID keys.")
    sample = pred.merge(feat, on=["formation_date", "secid"], how="left", validate="one_to_one")
    if not np.isfinite(sample["reference_rs_240_60_rank"].to_numpy(dtype="float64")).all():
        raise ValueError("Some OOS rows have a missing or non-finite exact-date frozen RS 240/60 rank.")

    pit = panel[["tradedate", "secid"]].copy()
    pit["tradedate"] = pd.to_datetime(pit["tradedate"], errors="coerce")
    pit["secid"] = pit["secid"].astype(str).str.upper().str.strip()
    pit = pit.rename(columns={"tradedate": "formation_date"})
    if pit.duplicated(["formation_date", "secid"]).any():
        raise ValueError("PIT TOP50 panel has duplicate date/SECID keys.")
    sample = sample.merge(
        pit.assign(_pit_member=True), on=["formation_date", "secid"],
        how="left", validate="one_to_one",
    )
    if sample["_pit_member"].isna().any():
        raise ValueError("Some Ridge OOS rows are not members of the PIT TOP50 on their signal date.")
    sample = sample.drop(columns="_pit_member")
    source_dates = set(pd.DatetimeIndex(pd.to_datetime(calendar)))
    missing_calendar_dates = sorted(set(sample["formation_date"]) - source_dates)
    if missing_calendar_dates:
        raise ValueError(f"OOS formation dates absent from adjusted source calendar: {missing_calendar_dates[:5]}")

    # Target B is a future cross-sectional percentile, not a raw return.
    # Rebuild it and the primary relative-return outcome from the frozen PIT cohort.
    if targets is None:
        targets = build_targets(panel, close, calendar, horizons=(HORIZON,))
    labels = targets.loc[targets["horizon"].eq(HORIZON), [
        "formation_date", "secid", "target_relative_return", "target_future_percentile",
        "forward_log_return", "endpoint_date", "outcome_status"
    ]].copy()
    sample = sample.merge(labels, on=["formation_date", "secid"], how="left", validate="one_to_one")
    if sample["target_relative_return"].isna().any():
        raise ValueError("Some OOS rows lack a valid reconstructed H20 relative-return outcome.")
    target_diff = (
        sample["target_value"].to_numpy(dtype="float64")
        - sample["target_future_percentile"].to_numpy(dtype="float64")
    )
    target_match = np.isfinite(target_diff) & (np.abs(target_diff) <= TARGET_MATCH_ATOL)
    if not target_match.all():
        bad = int((~target_match).sum())
        max_diff = float(np.nanmax(np.abs(target_diff)))
        raise ValueError(
            f"Rebuilt Target B percentile does not match Stage 4 target_value: "
            f"{bad} rows differ; max abs diff={max_diff:.6g}."
        )

    pit_counts = panel.groupby("tradedate")["secid"].nunique()
    common_counts = sample.groupby("formation_date").size()
    pit_counts_for_sample = pit_counts.reindex(common_counts.index)
    common_coverage = common_counts / pit_counts_for_sample
    if (common_counts > 50).any() or (pit_counts_for_sample < 10).any():
        raise ValueError("Common-case sample or PIT cohort size is outside the expected 10-50 range.")

    metadata = {
        "prediction_rows": int(len(sample)),
        "signal_dates": int(sample["formation_date"].nunique()),
        "mean_pit_cohort_size": float(pit_counts_for_sample.mean()),
        "mean_oos_coverage": float(common_coverage.mean()),
        "securities": int(sample["secid"].nunique()),
        "date_start": str(sample["formation_date"].min().date()),
        "date_end": str(sample["formation_date"].max().date()),
        "fold_rows": sample.groupby("fold_id").size().to_dict(),
        "target_b_match_rows": int(target_match.sum()),
        "target_b_max_abs_diff": float(np.max(np.abs(target_diff))),
        "mean_common_case_size": float(sample.groupby("formation_date").size().mean()),
    }
    return sample, metadata


def _assign_groups(sample):
    work = sample.copy()
    work["group"] = ""
    date_records = []
    overlap_records = []
    for date, group in work.groupby("formation_date", sort=True):
        if len(group) < TOP_N:
            raise ValueError(f"Only {len(group)} common-case candidates on {date.date()}; cannot form TOP10.")
        if group["secid"].duplicated().any():
            raise ValueError(f"Duplicate SECID in common-case cohort on {date.date()}.")
        rs_top = set(group.sort_values(
            ["reference_rs_240_60_rank", "secid"], ascending=[False, True], kind="mergesort"
        ).head(TOP_N)["secid"])
        ridge_top = set(group.sort_values(
            ["prediction", "secid"], ascending=[False, True], kind="mergesort"
        ).head(TOP_N)["secid"])
        overlap = rs_top & ridge_top
        group_map = {
            name: ("both" if name in overlap else "rs_only" if name in rs_top
                   else "ridge_only" if name in ridge_top else "neither")
            for name in set(group["secid"])
        }
        work.loc[group.index, "group"] = work.loc[group.index, "secid"].map(group_map)
        overlap_records.append({
            "formation_date": date, "fold_id": str(group["fold_id"].iloc[0]),
            "common_case_n": int(len(group)), "both_n": len(overlap),
            "rs_only_n": TOP_N - len(overlap),
            "ridge_only_n": TOP_N - len(overlap),
            "neither_n": len(group) - 2 * TOP_N + len(overlap),
        })
        for label in GROUPS:
            members = group.loc[group["secid"].map(group_map).eq(label)]
            date_records.append({
                "formation_date": date, "fold_id": str(group["fold_id"].iloc[0]),
                "group": label, "n": int(len(members)),
                "mean_relative_return": float(members["target_relative_return"].mean()) if len(members) else np.nan,
                "mean_target_percentile": float(members["target_future_percentile"].mean()) if len(members) else np.nan,
            })
    date_groups = pd.DataFrame(date_records)
    overlap = pd.DataFrame(overlap_records)
    date_groups = date_groups.merge(
        overlap[["formation_date", "common_case_n", "both_n"]],
        on="formation_date", how="left", validate="many_to_one",
    )
    return work, date_groups, overlap


def _build_contrasts(date_groups, calendar):
    pivot = date_groups.pivot(
        index=["formation_date", "fold_id"], columns="group", values="mean_relative_return"
    ).reindex(columns=GROUPS).reset_index()
    all_dates = date_groups[["formation_date", "fold_id"]].drop_duplicates()
    full = all_dates.merge(pivot, on=["formation_date", "fold_id"], how="left", validate="one_to_one")
    common = full[["both", "rs_only", "ridge_only"]].notna().all(axis=1)
    full["matched_primary_date"] = common
    full["both_minus_rs_only"] = full["both"] - full["rs_only"]
    full["both_minus_ridge_only"] = full["both"] - full["ridge_only"]
    full.loc[~common, ["both_minus_rs_only", "both_minus_ridge_only"]] = np.nan
    by_contrast = {"BOTH − RS-only": {}, "BOTH − Ridge-only": {}}
    source_calendar = pd.DatetimeIndex(pd.to_datetime(calendar)).sort_values().unique()
    for fold in FOLDS:
        frame = full.loc[full["fold_id"].eq(fold)].sort_values("formation_date")
        if frame.empty:
            by_contrast["BOTH − RS-only"][fold] = np.array([], dtype="float64")
            by_contrast["BOTH − Ridge-only"][fold] = np.array([], dtype="float64")
            continue
        first_date, last_date = frame["formation_date"].min(), frame["formation_date"].max()
        fold_calendar = source_calendar[
            (source_calendar >= first_date) & (source_calendar <= last_date)
        ]
        calendar_frame = frame.set_index("formation_date").reindex(fold_calendar)
        by_contrast["BOTH − RS-only"][fold] = calendar_frame["both_minus_rs_only"].to_numpy(float)
        by_contrast["BOTH − Ridge-only"][fold] = calendar_frame["both_minus_ridge_only"].to_numpy(float)
    return full, by_contrast


def _group_summary(sample, date_groups):
    rows = []
    for label in GROUPS:
        frame = sample.loc[sample["group"].eq(label)]
        daily = date_groups.loc[date_groups["group"].eq(label) & date_groups["n"].gt(0)]
        rows.append({
            "group": label, "rows": int(len(frame)),
            "dates": int(frame["formation_date"].nunique()),
            "mean_relative_return_rows": float(frame["target_relative_return"].mean()) if len(frame) else np.nan,
            "median_relative_return_rows": float(frame["target_relative_return"].median()) if len(frame) else np.nan,
            "positive_return_share": float(frame["target_relative_return"].gt(0).mean()) if len(frame) else np.nan,
            "mean_relative_return_date_weighted": float(daily["mean_relative_return"].mean()) if len(daily) else np.nan,
            "mean_target_b_percentile_date_weighted": float(daily["mean_target_percentile"].mean()) if len(daily) else np.nan,
        })
    return pd.DataFrame(rows)


def _render_report(sample, metadata, overlap, date_groups, full_contrasts, inference):
    summary = _group_summary(sample, date_groups)
    total_dates = int(metadata["signal_dates"])
    matched_dates = int(full_contrasts["matched_primary_date"].sum())
    fold_rows = []
    for fold in FOLDS:
        frame = full_contrasts.loc[full_contrasts["fold_id"].eq(fold)]
        valid = frame["matched_primary_date"]
        fold_rows.append({
            "fold": fold, "signal_dates": int(len(frame)), "matched_dates": int(valid.sum()),
            "coverage": float(valid.mean()) if len(frame) else np.nan,
            "mean_both": float(frame.loc[valid, "both"].mean()) if valid.any() else np.nan,
            "mean_rs_only": float(frame.loc[valid, "rs_only"].mean()) if valid.any() else np.nan,
            "mean_ridge_only": float(frame.loc[valid, "ridge_only"].mean()) if valid.any() else np.nan,
            "both_minus_rs": float(frame.loc[valid, "both_minus_rs_only"].mean()) if valid.any() else np.nan,
            "both_minus_ridge": float(frame.loc[valid, "both_minus_ridge_only"].mean()) if valid.any() else np.nan,
        })

    holm = _holm_adjust({name: result["hac_p"] for name, result in inference.items()})
    all_folds_positive = all(
        np.isfinite(result["fold_means"][fold]) and result["fold_means"][fold] > 0
        for result in inference.values() for fold in FOLDS
    )
    supported = all(
        result["hac_lower"] > 0 and result["bootstrap_lower"] > 0
        for result in inference.values()
    ) and all_folds_positive and all(
        result["fold_stats"][fold]["n"] >= 2
        for result in inference.values() for fold in FOLDS
    ) and all(row["matched_dates"] > 0 for row in fold_rows)
    verdict = "PASS" if supported else (
        "REJECT" if any(result["mean"] <= 0 for result in inference.values()) else "INCONCLUSIVE"
    )

    lines = [
        "# Hypothesis 1A — RS/Ridge agreement residual test", "",
        "- Scope: historical per-security OOS Ridge Target B / H20 predictions, wf1–wf4 only.",
        "- final_lockbox excluded. No Ridge training, refit, or model modification.",
        "- Primary outcome: H20 relative log return versus the same-date valid PIT TOP50 cohort median.",
        "- Selection: top 10 by frozen RS 240/60 rank and top 10 by OOS Ridge prediction, both within the same date-specific complete-case OOS cohort.", "",
        "## Artifact and sample", "",
        f"- Prediction rows: {metadata['prediction_rows']:,}",
        f"- Signal dates: {metadata['signal_dates']:,}",
        f"- Unique securities: {metadata['securities']:,}",
        f"- Date range: {metadata['date_start']} to {metadata['date_end']}",
        f"- Mean common-case candidate count per date: {metadata['mean_common_case_size']:.2f}",
        f"- Mean PIT cohort size on signal dates: {metadata['mean_pit_cohort_size']:.2f}",
        f"- Mean OOS candidate coverage of PIT cohort: {metadata['mean_oos_coverage']:.1%}",
        f"- Reconstructed Target B percentile matches: {metadata['target_b_match_rows']:,}/{metadata['prediction_rows']:,}",
        f"- Maximum absolute Target B label difference: {metadata['target_b_max_abs_diff']:.3g}",
        f"- Dates with all three primary groups present (BOTH, RS-only, Ridge-only): {matched_dates:,}/{total_dates:,} ({matched_dates / total_dates:.1%})",
        f"- Mean TOP10 overlap: {overlap['both_n'].mean():.2f} securities; median {overlap['both_n'].median():.0f}; range {overlap['both_n'].min()}–{overlap['both_n'].max()}",
        "", "### Fold coverage", "",
        "| Fold | Prediction rows | Signal dates | Matched primary dates | Matched coverage |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in fold_rows:
        rows = int(metadata["fold_rows"].get(row["fold"], 0))
        coverage = row["coverage"] * 100 if np.isfinite(row["coverage"]) else np.nan
        lines.append(
            f"| {row['fold']} | {rows:,} | {row['signal_dates']:,} | "
            f"{row['matched_dates']:,} | {_fmt(coverage, 1)}% |"
        )
    lines += [
        "", "## Four-way partition outcomes", "",
        "Relative returns are log returns less the full valid PIT TOP50 cohort median for the same formation date. The date-weighted column gives each signal date equal weight; the row-weighted columns give each security observation equal weight.", "",
        "| Group | Security rows | Dates | Mean relative return (rows) | Median (rows) | Positive share | Mean relative return (date-weighted) | Mean Target B percentile (date-weighted) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary.to_dict("records"):
        lines.append(
            f"| {row['group']} | {row['rows']:,} | {row['dates']:,} | "
            f"{_pct(row['mean_relative_return_rows'])} | {_pct(row['median_relative_return_rows'])} | "
            f"{_fmt(row['positive_return_share'] * 100, 1)}% | "
            f"{_pct(row['mean_relative_return_date_weighted'])} | "
            f"{_fmt(row['mean_target_b_percentile_date_weighted'])} |"
        )
    lines += [
        "", "## Primary paired date-level contrasts", "",
        "Both contrasts use the same matched set of dates: each of BOTH, RS-only and Ridge-only must contain at least one security on that date. Newey–West uses 20-session lags on the full source-session calendar within each fold and does not bridge the long gap between wf3 and wf4. Circular block bootstrap uses 5,000 replicates of 20-session blocks independently within each chronological fold, then combines fold estimates using matched-date counts.", "",
        "| Contrast | Matched dates | Mean difference | Newey–West 95% CI | HAC p | Holm p (2 tests) | Circular block 95% CI | Bootstrap share > 0 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in inference.items():
        lines.append(
            f"| {name} | {result['n']:,} | {_pct(result['mean'])} | "
            f"[{_pct(result['hac_lower'])}, {_pct(result['hac_upper'])}] | "
            f"{_fmt(result['hac_p'], 5)} | {_fmt(holm[name], 5)} | "
            f"[{_pct(result['bootstrap_lower'])}, {_pct(result['bootstrap_upper'])}] | "
            f"{_fmt(result['bootstrap_positive_share'] * 100, 1)}% |"
        )
    lines += [
        "", "### Fold-level primary contrasts", "",
        "| Fold | Matched dates | BOTH mean | RS-only mean | Ridge-only mean | BOTH − RS-only | BOTH − Ridge-only |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in fold_rows:
        lines.append(
            f"| {row['fold']} | {row['matched_dates']:,} | {_pct(row['mean_both'])} | "
            f"{_pct(row['mean_rs_only'])} | {_pct(row['mean_ridge_only'])} | "
            f"{_pct(row['both_minus_rs'])} | {_pct(row['both_minus_ridge'])} |"
        )
    lines += [
        "", "## Interpretation and limitations", "",
        "- Target B is a future cross-sectional percentile, not a raw return. The script independently reconstructs that percentile from the frozen PIT cohort and checks it against every stored Stage 4 label. The primary economic outcome is the corresponding H20 relative log return, reconstructed with the existing Stage 1 target builder and full PIT cohort median.",
        "- Selection uses only the stored OOS Ridge prediction and exact-date frozen RS rank. Neither target_value nor any future outcome is used to select securities.",
        "- Both selectors are ranked inside the common complete-case OOS prediction cohort. This avoids giving either selector securities for which the other selector has no OOS score; mean cohort size and matched-date coverage are reported.",
        "- Outcomes use adjusted closes and do not reinvest cash dividends. This is a selector-information test, not a net portfolio return or execution simulation.",
        "- Folds wf3 and wf4 are separated by a long calendar gap. HAC and bootstrap inference are calculated fold-by-fold; no artificial adjacency is created across that gap.",
        "- Positive historical results do not validate current 2026 Ridge performance. The OOS sample ends 2024-10-10.", "",
        "## Verdict", "", f"**{verdict}**", "",
    ]
    if verdict == "PASS":
        lines.append("BOTH beats each single-selector group on the primary relative-return contrasts, with positive HAC and circular block-bootstrap lower bounds and positive fold-level estimates in all four folds. This supports historical incremental selection information under the frozen 1A definition; it is not a live alpha or allocation instruction.")
    elif verdict == "REJECT":
        lines.append("At least one pooled primary contrast is non-positive. The predeclared incremental-information claim is not supported.")
    else:
        lines.append("The primary evidence does not clear the full support gate. This is not treated as proof of no effect: inspect effect sizes, dependence-aware intervals, fold consistency and matched-date coverage before deciding whether the historical hypothesis is inconclusive or should be closed.")
    lines += [
        "", "## Reproduction", "", "Run from the repository root:", "",
        "    python scripts/portfolio/test_ridge_1a.py", "",
        "The script reads local Stage 1–4 artifacts and the adjusted SQLite database. It writes this Markdown report only; no Parquet/SQLite/model artifacts are modified.", "",
    ]
    return "\n".join(lines)


def run():
    panel, predictions, features, close, calendar = _load_inputs()
    sample, metadata = _prepare_sample(panel, predictions, features, close, calendar)
    sample, date_groups, overlap = _assign_groups(sample)
    full_contrasts, by_contrast = _build_contrasts(date_groups, calendar)
    inference = {
        "BOTH − RS-only": _combined_inference(by_contrast["BOTH − RS-only"], seed=BOOTSTRAP_SEED),
        "BOTH − Ridge-only": _combined_inference(by_contrast["BOTH − Ridge-only"], seed=BOOTSTRAP_SEED + 1),
    }
    report = _render_report(sample, metadata, overlap, date_groups, full_contrasts, inference)
    verdict = "PASS" if "\n**PASS**\n" in report else (
        "REJECT" if "\n**REJECT**\n" in report else "INCONCLUSIVE"
    )
    return report, verdict


def main() -> int:
    try:
        report, verdict = run()
    except Exception as exc:
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        failure = (
            "# Hypothesis 1A — RS/Ridge agreement residual test\n\n"
            "**BLOCKED / INVALID RUN**\n\n"
            f"- Error: {type(exc).__name__}: {exc}\n\n"
            "No model was trained or modified. Inspect the error and local source artifacts before retrying.\n"
        )
        OUTPUT_PATH.write_text(failure, encoding="utf-8")
        print(f"1A test did not complete: {type(exc).__name__}: {exc}")
        print(f"Diagnostic report: {OUTPUT_PATH.relative_to(ROOT)}")
        return 2

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(report, encoding="utf-8")
    print(f"1A test completed: {verdict}")
    print(f"Report: {OUTPUT_PATH.relative_to(ROOT)}")
    print("No Ridge model training or modification; final_lockbox excluded.")
    return 0


if __name__ == "__main__":
    # Backward-compatible entry point: direct execution now runs the full approved sprint.
    from scripts.portfolio.run_hypothesis_sprint import main as sprint_main
    raise SystemExit(sprint_main())
