# scripts/experiments/stock_picking/level2_regime.py
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

FOLDS = ("wf1", "wf2", "wf3", "wf4")
TARGET = "B"
HORIZON = 20
ALGORITHM = "ridge"
RIDGE_SPEC = "combined_all"
RS_SPEC = "frozen_rs_240_60"
METRIC = "top10_lift_over_cohort"
BREADTH_WINDOW = 20
DISPERSION_WINDOW = 20
THRESHOLD_WINDOW = 240
HAC_LAG = 299
BLOCK_LENGTHS = (120, 240, 300)
BOOTSTRAP_REPS = 1000
SEED = 20261204
MIN_REGIME_N = 100
MIN_REGIME_PER_FOLD = 20
REGIMES = (
    "positive_breadth_high_dispersion",
    "positive_breadth_low_dispersion",
    "negative_breadth_high_dispersion",
    "negative_breadth_low_dispersion",
)


def build_regime_panel(
    panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex
) -> pd.DataFrame:
    """Build PIT cross-sectional breadth/dispersion states using adjacent-session returns."""
    required = {"tradedate", "secid"}
    missing = required - set(panel.columns)
    if missing:
        raise ValueError(f"PIT panel missing columns: {sorted(missing)}")
    p = panel[["tradedate", "secid"]].copy()
    p["tradedate"] = pd.to_datetime(p["tradedate"], errors="coerce")
    p["secid"] = p["secid"].astype(str).str.upper()
    p = p.dropna(subset=["tradedate", "secid"])
    if p.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate PIT date/security keys.")

    dates = pd.DatetimeIndex(pd.to_datetime(calendar)).sort_values().unique()
    prices = close.copy()
    prices.index = pd.DatetimeIndex(pd.to_datetime(prices.index))
    prices.columns = prices.columns.astype(str).str.upper()
    prices = prices.reindex(index=dates).sort_index().apply(pd.to_numeric, errors="coerce")
    if prices.index.has_duplicates or prices.columns.has_duplicates:
        raise ValueError("Price matrix must have unique dates and securities.")
    prices = prices.where(prices > 0)
    returns = np.log(prices / prices.shift(1)).where(prices.notna() & prices.shift(1).notna())

    cohorts = {
        date: frame["secid"].tolist()
        for date, frame in p.groupby("tradedate", sort=False)
    }
    rows = []
    for date in dates:
        members = [s for s in cohorts.get(date, []) if s in returns.columns]
        values = (
            returns.loc[date, members].replace([np.inf, -np.inf], np.nan).dropna()
            if members else pd.Series(dtype=float)
        )
        n = int(values.size)
        if n:
            positive_share = float((values > 0).mean())
            negative_share = float((values < 0).mean())
            median_return = float(values.median())
            mad = float((values - median_return).abs().median())
        else:
            positive_share = negative_share = mad = np.nan
        rows.append({
            "formation_date": date,
            "pit_constituents": len(members),
            "valid_return_count": n,
            "positive_share": positive_share,
            "negative_share": negative_share,
            "breadth_raw": positive_share - negative_share if n else np.nan,
            "dispersion_mad": mad,
        })
    out = pd.DataFrame(rows).sort_values("formation_date").reset_index(drop=True)
    out["breadth_20"] = out["breadth_raw"].rolling(
        BREADTH_WINDOW, min_periods=BREADTH_WINDOW
    ).mean()
    out["dispersion_20"] = out["dispersion_mad"].rolling(
        DISPERSION_WINDOW, min_periods=DISPERSION_WINDOW
    ).median()
    # Use the previous 240 valid smoothed observations, not 240 consecutive
    # calendar rows. Missing source observations must not reset the history.
    valid_dispersion = out["dispersion_20"].dropna()
    historical_threshold = valid_dispersion.shift(1).rolling(
        THRESHOLD_WINDOW, min_periods=THRESHOLD_WINDOW
    ).median()
    out["dispersion_threshold_240"] = historical_threshold.reindex(out.index)
    valid = out[["breadth_20", "dispersion_20", "dispersion_threshold_240"]].notna().all(axis=1)
    positive = out["breadth_20"] > 0
    high = out["dispersion_20"] > out["dispersion_threshold_240"]
    out["breadth_positive"] = np.where(valid, positive.astype(int), np.nan)
    out["dispersion_high"] = np.where(valid, high.astype(int), np.nan)
    out["regime"] = np.select(
        [valid & positive & high, valid & positive & ~high,
         valid & ~positive & high, valid & ~positive & ~high],
        REGIMES,
        default=None,
    )
    out["regime_available"] = valid
    return out


def pair_oos_metrics(daily_metrics: pd.DataFrame) -> pd.DataFrame:
    required = {
        "fold_id", "horizon", "target", "algorithm", "feature_spec",
        "formation_date", METRIC,
    }
    missing = required - set(daily_metrics.columns)
    if missing:
        raise ValueError(f"Stage 4 daily metrics missing columns: {sorted(missing)}")
    d = daily_metrics.copy()
    d["formation_date"] = pd.to_datetime(d["formation_date"], errors="coerce")
    d = d[
        d["fold_id"].isin(FOLDS) & d["target"].eq(TARGET) & d["horizon"].eq(HORIZON)
        & (((d["algorithm"].eq(ALGORITHM)) & d["feature_spec"].eq(RIDGE_SPEC))
           | ((d["algorithm"].eq("external_reference")) & d["feature_spec"].eq(RS_SPEC)))
    ].copy()
    if d.duplicated(["formation_date", "algorithm", "feature_spec"]).any():
        raise ValueError("Duplicate selector metric rows for a formation date/specification.")
    ridge = d[(d.algorithm == ALGORITHM) & (d.feature_spec == RIDGE_SPEC)][
        ["formation_date", "fold_id", METRIC]
    ].rename(columns={METRIC: "ridge_top10_lift"})
    rs = d[(d.algorithm == "external_reference") & (d.feature_spec == RS_SPEC)][
        ["formation_date", "fold_id", METRIC]
    ].rename(columns={METRIC: "rs_top10_lift"})
    if set(ridge.formation_date) != set(rs.formation_date):
        ridge_only = len(set(ridge.formation_date) - set(rs.formation_date))
        rs_only = len(set(rs.formation_date) - set(ridge.formation_date))
        raise ValueError(
            "Ridge and RS OOS date sets differ; refusing an unbalanced comparison "
            f"(Ridge-only={ridge_only}, RS-only={rs_only})."
        )
    paired = ridge.merge(
        rs, on="formation_date", how="inner", suffixes=("_ridge", "_rs"),
        validate="one_to_one",
    )
    if paired.empty:
        raise ValueError("No paired Target B + Ridge H20 / RS 240/60 OOS dates found.")
    if not paired["fold_id_ridge"].eq(paired["fold_id_rs"]).all():
        raise ValueError("Ridge and RS fold IDs differ on paired dates.")
    paired["fold_id"] = paired["fold_id_ridge"]
    paired["delta"] = paired["ridge_top10_lift"] - paired["rs_top10_lift"]
    paired = paired.drop(columns=["fold_id_ridge", "fold_id_rs"]).sort_values("formation_date")
    if paired["formation_date"].duplicated().any():
        raise ValueError("Paired OOS formation dates are not unique.")
    if set(paired.fold_id.unique()) != set(FOLDS):
        raise ValueError(f"Expected all four OOS folds {FOLDS}.")
    if not np.isfinite(paired["delta"].to_numpy(dtype=float)).all():
        raise ValueError("Paired selector deltas contain non-finite values.")
    return paired.reset_index(drop=True)


def _hac_meat(scores: np.ndarray, max_lag: int = HAC_LAG) -> np.ndarray:
    n = len(scores)
    lag = min(int(max_lag), n - 1)
    meat = scores.T @ scores
    for k in range(1, lag + 1):
        weight = 1.0 - k / (lag + 1.0)
        cross = scores[k:].T @ scores[:-k]
        meat += weight * (cross + cross.T)
    return meat


def _holm(p_values):
    p = np.asarray(p_values, dtype=float)
    result = np.full(p.shape, np.nan)
    idx = np.flatnonzero(np.isfinite(p))
    order = idx[np.argsort(p[idx])]
    running = 0.0
    for rank, j in enumerate(order):
        running = max(running, min(1.0, (len(order) - rank) * p[j]))
        result[j] = running
    return result


def _hac_cell_mean(delta: np.ndarray, indicator: np.ndarray, max_lag: int = HAC_LAG):
    n_cell = int(indicator.sum())
    if n_cell == 0:
        return {
            "n": 0, "mean": np.nan, "median": np.nan, "se": np.nan, "ci95_low": np.nan,
            "ci95_high": np.nan, "p_raw": np.nan,
        }
    mean = float(delta[indicator].mean())
    influence = (indicator.astype(float) * (delta - mean))[:, None]
    variance_numerator = float(_hac_meat(influence, max_lag)[0, 0])
    se = float(np.sqrt(max(variance_numerator, 0.0)) / n_cell)
    z = mean / se if se > 0 else np.nan
    return {
        "n": n_cell, "mean": mean, "median": float(np.median(delta[indicator])),
        "se": se,
        "ci95_low": mean - 1.959963984540054 * se,
        "ci95_high": mean + 1.959963984540054 * se,
        "p_raw": float(2 * norm.sf(abs(z))) if np.isfinite(z) else np.nan,
    }


def _ols_hac(delta: np.ndarray, breadth: np.ndarray, dispersion: np.ndarray):
    x = np.column_stack([np.ones(len(delta)), breadth, dispersion, breadth * dispersion])
    if np.linalg.matrix_rank(x) < 4:
        raise ValueError("All four regime cells are required for the factorial regression.")
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ delta
    residual = delta - x @ beta
    scores = x * residual[:, None]
    covariance = xtx_inv @ _hac_meat(scores) @ xtx_inv
    restriction = beta[1:]
    cov_restriction = covariance[1:, 1:]
    wald = float(restriction @ np.linalg.pinv(cov_restriction) @ restriction)
    omnibus_p = float(chi2.sf(wald, df=3))
    contrasts = {
        "breadth_positive_minus_negative": np.array([0.0, 1.0, 0.0, 0.5]),
        "dispersion_high_minus_low": np.array([0.0, 0.0, 1.0, 0.5]),
        "breadth_dispersion_interaction_did": np.array([0.0, 0.0, 0.0, 1.0]),
    }
    contrast_rows = []
    for name, vector in contrasts.items():
        estimate = float(vector @ beta)
        se = float(np.sqrt(max(vector @ covariance @ vector, 0.0)))
        z = estimate / se if se > 0 else np.nan
        contrast_rows.append({
            "contrast": name, "estimate": estimate, "se_hac": se,
            "ci95_low": estimate - 1.959963984540054 * se,
            "ci95_high": estimate + 1.959963984540054 * se,
            "p_raw": float(2 * norm.sf(abs(z))) if np.isfinite(z) else np.nan,
        })
    contrasts_frame = pd.DataFrame(contrast_rows)
    contrasts_frame["p_holm_3"] = _holm(contrasts_frame.p_raw)
    return {
        "coefficients": {
            "intercept": float(beta[0]), "breadth": float(beta[1]),
            "dispersion": float(beta[2]), "interaction": float(beta[3]),
        },
        "covariance": covariance.tolist(),
        "omnibus_wald_chi2": wald, "omnibus_df": 3, "omnibus_p": omnibus_p,
        "hac_lag": min(HAC_LAG, len(delta) - 1),
    }, contrasts_frame


def _moving_block_indices(n: int, block_length: int, rng: np.random.Generator) -> np.ndarray:
    length = min(block_length, n)
    count = int(np.ceil(n / length))
    starts = rng.integers(0, n - length + 1, size=count)
    return np.concatenate([np.arange(s, s + length) for s in starts])[:n]


def _bootstrap_once(frame: pd.DataFrame, block_length: int, rng: np.random.Generator):
    samples = []
    for fold in FOLDS:
        part = frame[frame.fold_id.eq(fold)].sort_values("formation_date")
        if part.empty:
            raise ValueError(f"Empty OOS fold in bootstrap: {fold}")
        idx = _moving_block_indices(len(part), block_length, rng)
        samples.append(part.iloc[idx])
    sample = pd.concat(samples, ignore_index=True)
    cells = {}
    for b in (0, 1):
        for d in (0, 1):
            mask = sample.breadth_positive.eq(b) & sample.dispersion_high.eq(d)
            if not mask.any():
                return None
            cells[(b, d)] = float(sample.loc[mask, "delta"].mean())
    return {
        "positive_breadth_high_dispersion": cells[(1, 1)],
        "positive_breadth_low_dispersion": cells[(1, 0)],
        "negative_breadth_high_dispersion": cells[(0, 1)],
        "negative_breadth_low_dispersion": cells[(0, 0)],
        "breadth_positive_minus_negative": (
            cells[(1, 0)] + cells[(1, 1)] - cells[(0, 0)] - cells[(0, 1)]
        ) / 2,
        "dispersion_high_minus_low": (
            cells[(0, 1)] + cells[(1, 1)] - cells[(0, 0)] - cells[(1, 0)]
        ) / 2,
        "breadth_dispersion_interaction_did": (
            cells[(1, 1)] - cells[(1, 0)] - cells[(0, 1)] + cells[(0, 0)]
        ),
    }


def run_regime_inference(oos: pd.DataFrame):
    required = {
        "fold_id", "formation_date", "delta", "breadth_positive",
        "dispersion_high", "regime",
    }
    missing = required - set(oos.columns)
    if missing:
        raise ValueError(f"OOS regime data missing columns: {sorted(missing)}")
    d = oos[oos.regime.notna()].copy().sort_values("formation_date").reset_index(drop=True)
    if d.formation_date.duplicated().any():
        raise ValueError("OOS regime data has duplicate formation dates.")
    if set(d.fold_id.unique()) != set(FOLDS):
        raise ValueError("Regime sample must include wf1-wf4 only.")
    y = d.delta.to_numpy(dtype=float)
    b = d.breadth_positive.to_numpy(dtype=float)
    disp = d.dispersion_high.to_numpy(dtype=float)
    if not np.isfinite(np.column_stack([y, b, disp])).all():
        raise ValueError("Inference data contains non-finite values.")
    model, contrasts = _ols_hac(y, b, disp)

    regime_rows = []
    for regime in REGIMES:
        indicator = d.regime.eq(regime).to_numpy()
        stats = _hac_cell_mean(y, indicator)
        per_fold = {
            fold: int((d.fold_id.eq(fold) & d.regime.eq(regime)).sum())
            for fold in FOLDS
        }
        regime_rows.append({"regime": regime, **stats, "fold_counts": per_fold})
    regimes = pd.DataFrame(regime_rows)
    regimes["p_holm_4"] = _holm(regimes.p_raw)
    sample_ok = bool(
        regimes.n.ge(MIN_REGIME_N).all()
        and all(
            all(v >= MIN_REGIME_PER_FOLD for v in row.values())
            for row in regimes.fold_counts
        )
    )

    bootstrap_rows = []
    for block_length in BLOCK_LENGTHS:
        rng = np.random.default_rng(SEED + block_length)
        draws = []
        for replication in range(BOOTSTRAP_REPS):
            result = _bootstrap_once(d, block_length, rng)
            if result is None:
                raise ValueError(
                    f"Bootstrap replication {replication + 1} at block length "
                    f"{block_length} omitted at least one regime cell; refusing "
                    "to condition the reported intervals on successful cell coverage."
                )
            draws.append(result)
        draw_frame = pd.DataFrame(draws)
        for estimand in draw_frame.columns:
            bootstrap_rows.append({
                "block_length": block_length, "estimand": estimand,
                "bootstrap_reps_valid": len(draw_frame),
                "ci95_low": float(draw_frame[estimand].quantile(0.025)),
                "ci95_high": float(draw_frame[estimand].quantile(0.975)),
                "bootstrap_mean": float(draw_frame[estimand].mean()),
                "share_nonpositive": float((draw_frame[estimand] <= 0).mean()),
                "effective_blocks_approx": float(sum(
                    len(d[d.fold_id.eq(fold)])
                    / min(block_length, len(d[d.fold_id.eq(fold)]))
                    for fold in FOLDS
                )),
            })
    bootstrap = pd.DataFrame(bootstrap_rows)
    model["sample_ok"] = sample_ok
    model["minimum_regime_n"] = MIN_REGIME_N
    model["minimum_regime_per_fold"] = MIN_REGIME_PER_FOLD
    model["n_oos_dates"] = int(len(d))
    model["regime_counts"] = {
        r.regime: int(r.n) for r in regimes.itertuples(index=False)
    }
    model["interpretation_gate"] = (
        "eligible_for_interpretation"
        if sample_ok and model["omnibus_p"] < 0.05
        else "descriptive_or_secondary_only"
    )
    return model, regimes, contrasts, bootstrap


def render_report(
    model: dict, regimes: pd.DataFrame, contrasts: pd.DataFrame, bootstrap: pd.DataFrame
) -> str:
    lines = [
        "# Level 2 — Breadth × Dispersion Regime Review", "",
        "## Scope", "",
        "Frozen comparison: Target B + Ridge H20 versus frozen RS 240/60, paired by OOS formation date on the same Stage 4 complete-case evaluation cohort. Only wf1–wf4 are used. Final lockbox excluded. No selector retraining, feature changes, sizing or portfolio simulation.", "",
        "## Regime definition", "",
        "- Breadth = trailing 20-session mean of daily positive-share minus negative-share in the PIT TOP50 cohort.",
        "- Dispersion = trailing 20-session median of daily cross-sectional MAD of returns.",
        "- High/low dispersion threshold = median of the previous 240 smoothed-dispersion observations; current date excluded.",
        "- Four states: positive/negative breadth × high/low dispersion. Warm-up dates have no state.",
        "- All returns use adjacent source-calendar sessions and the existing adjusted-price database in read-only mode.", "",
        "## Sample and omnibus heterogeneity test", "",
        f"- OOS dates: {model['n_oos_dates']}",
        f"- HAC lag: {model['hac_lag']}",
        f"- Wald chi-square(3): {model['omnibus_wald_chi2']:.6f}",
        f"- Omnibus p-value: {model['omnibus_p']:.6g}",
        f"- Minimum sample gate: {model['sample_ok']} (n≥{MIN_REGIME_N} per regime; ≥{MIN_REGIME_PER_FOLD} per regime per fold)",
        f"- Interpretation: {model['interpretation_gate']}", "",
        "## Conditional regime estimates", "",
        "| Regime | N | Mean Δ | Median Δ | HAC 95% CI | Raw p | Holm p (4) | Fold counts |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in regimes.itertuples(index=False):
        lines.append(
            f"| {r.regime} | {r.n} | {r.mean:.6f} | {r.median:.6f} | "
            f"[{r.ci95_low:.6f}, {r.ci95_high:.6f}] | {r.p_raw:.6g} | "
            f"{r.p_holm_4:.6g} | {r.fold_counts} |"
        )
    lines += [
        "", "## Predeclared contrasts", "",
        "Contrasts are secondary and should be interpreted only when the omnibus heterogeneity test and minimum sample gate pass.",
        "| Contrast | Estimate | HAC 95% CI | Raw p | Holm p (3) |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in contrasts.itertuples(index=False):
        lines.append(
            f"| {r.contrast} | {r.estimate:.6f} | "
            f"[{r.ci95_low:.6f}, {r.ci95_high:.6f}] | "
            f"{r.p_raw:.6g} | {r.p_holm_3:.6g} |"
        )
    lines += [
        "", "## Moving-block bootstrap sensitivity", "",
        f"{BOOTSTRAP_REPS} replications per block length, sampled within each OOS fold; blocks never cross fold boundaries. Effective block counts are approximate and are not independent sample counts.",
        "| Block | Estimand | CI low | CI high | Bootstrap mean | Share ≤ 0 | Approx. effective blocks |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in bootstrap.itertuples(index=False):
        lines.append(
            f"| {r.block_length} | {r.estimand} | {r.ci95_low:.6f} | "
            f"{r.ci95_high:.6f} | {r.bootstrap_mean:.6f} | "
            f"{r.share_nonpositive:.3f} | {r.effective_blocks_approx:.2f} |"
        )
    lines += [
        "", "## Interpretation rules", "",
        "- A significant omnibus test supports heterogeneity in Ridge-versus-RS selector advantage across the four panel states; it does not prove a causal regime effect.",
        "- A non-significant omnibus test means no evidence that relative selector quality differs across these predeclared states; it does not prove equality.",
        "- A positive regime mean is not evidence that the regime itself is profitable. The endpoint is a difference in cross-sectional Top-10 lift.",
        "- Per-regime and contrast p-values are secondary; do not infer a between-regime difference by comparing separate p-values.",
        "- This stage does not define trading rules, vetoes, exposure multipliers, sizing or a portfolio test.", "",
    ]
    return "\n".join(lines)


def run_level2(
    panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex,
    daily_metrics: pd.DataFrame,
):
    daily = build_regime_panel(panel, close, calendar)
    paired = pair_oos_metrics(daily_metrics)
    oos = paired.merge(
        daily[[
            "formation_date", "breadth_20", "dispersion_20",
            "dispersion_threshold_240", "breadth_positive", "dispersion_high",
            "regime", "regime_available",
        ]],
        on="formation_date", how="left", validate="one_to_one",
    )
    if oos.regime.isna().any():
        missing_dates = int(oos.regime.isna().sum())
        raise ValueError(f"{missing_dates} paired OOS dates have no warmed-up regime label.")
    model, regimes, contrasts, bootstrap = run_regime_inference(oos)
    return daily, oos, model, regimes, contrasts, bootstrap
