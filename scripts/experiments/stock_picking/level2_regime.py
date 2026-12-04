# scripts/experiments/stock_picking/level2_regime.py
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

HORIZONS = (5, 20, 60)
BREADTH_WINDOW = 20
DISPERSION_WINDOW = 20
THRESHOLD_WINDOW = 240
HAC_LAG = 299
MIN_FORWARD_COVERAGE = 0.80
MIN_REGIME_N = 100
REGIMES = (
    "positive_breadth_high_dispersion",
    "positive_breadth_low_dispersion",
    "negative_breadth_high_dispersion",
    "negative_breadth_low_dispersion",
)
REGIME_LABELS = {
    REGIMES[0]: "positive_breadth_high_dispersion",
    REGIMES[1]: "positive_breadth_low_dispersion",
    REGIMES[2]: "nonpositive_breadth_high_dispersion",
    REGIMES[3]: "nonpositive_breadth_low_dispersion",
}


def build_regime_panel(
    panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex
) -> pd.DataFrame:
    """Build PIT breadth/dispersion states using trailing, point-in-time data only."""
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
    previous = prices.shift(1)
    returns = np.log(prices / previous).where(prices.notna() & previous.notna())

    cohorts = {date: frame["secid"].tolist() for date, frame in p.groupby("tradedate", sort=False)}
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
    valid_dispersion = out["dispersion_20"].dropna()
    threshold = valid_dispersion.shift(1).rolling(
        THRESHOLD_WINDOW, min_periods=THRESHOLD_WINDOW
    ).median()
    out["dispersion_threshold_240"] = threshold.reindex(out.index)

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


def build_forward_outcomes(
    panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex
) -> pd.DataFrame:
    """Equal-weight forward returns of the frozen PIT cohort at each formation date."""
    p = panel[["tradedate", "secid"]].copy()
    p["tradedate"] = pd.to_datetime(p["tradedate"], errors="coerce")
    p["secid"] = p["secid"].astype(str).str.upper()
    p = p.dropna(subset=["tradedate", "secid"])
    if p.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate PIT date/security keys in forward-outcome input.")

    dates = pd.DatetimeIndex(pd.to_datetime(calendar)).sort_values().unique()
    prices = close.copy()
    prices.index = pd.DatetimeIndex(pd.to_datetime(prices.index))
    prices.columns = prices.columns.astype(str).str.upper()
    prices = prices.reindex(index=dates).apply(pd.to_numeric, errors="coerce").where(lambda x: x > 0)
    positions = {date: i for i, date in enumerate(dates)}
    rows = []
    for date, frame in p.groupby("tradedate", sort=True):
        if date not in positions:
            continue
        members = [s for s in frame.secid.tolist() if s in prices.columns]
        row = {"formation_date": date, "pit_constituents": len(members)}
        if not members:
            for horizon in HORIZONS:
                row[f"forward_return_{horizon}"] = np.nan
                row[f"forward_valid_n_{horizon}"] = 0
                row[f"forward_coverage_{horizon}"] = 0.0
            rows.append(row)
            continue
        start = prices.loc[date, members]
        for horizon in HORIZONS:
            end_pos = positions[date] + horizon
            if end_pos >= len(dates):
                valid_returns = pd.Series(dtype=float)
            else:
                end = prices.iloc[end_pos][members]
                valid_mask = start.notna() & end.notna()
                valid_returns = (end[valid_mask] / start[valid_mask]) - 1.0
                valid_returns = valid_returns.replace([np.inf, -np.inf], np.nan).dropna()
            n_valid = int(len(valid_returns))
            coverage = n_valid / len(members)
            accepted = n_valid > 0 and coverage >= MIN_FORWARD_COVERAGE
            row[f"forward_return_{horizon}"] = float(valid_returns.mean()) if accepted else np.nan
            row[f"forward_valid_n_{horizon}"] = n_valid
            row[f"forward_coverage_{horizon}"] = coverage
        rows.append(row)
    result = pd.DataFrame(rows).sort_values("formation_date").reset_index(drop=True)
    if result.formation_date.duplicated().any():
        raise ValueError("Forward outcome formation dates are not unique.")
    return result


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



def _infer_horizon(frame: pd.DataFrame, horizon: int):
    metric = f"forward_return_{horizon}"
    # Keep the complete chronological regime sequence. Dates rejected for
    # insufficient forward-price coverage remain as zero-score gaps in HAC,
    # rather than being compressed into artificial consecutive observations.
    timeline = frame[frame.regime.notna()].copy()
    timeline = timeline.sort_values("formation_date").reset_index(drop=True)
    if timeline.formation_date.duplicated().any():
        raise ValueError("Duplicate formation dates in inference timeline.")
    valid = timeline[metric].notna().to_numpy()
    d = timeline.loc[valid].copy().reset_index(drop=True)
    if not set(d.regime.unique()).issubset(set(REGIMES)) or set(d.regime.unique()) != set(REGIMES):
        raise ValueError(f"All four regimes are required at horizon {horizon}.")
    y = d[metric].to_numpy(dtype=float)
    if not np.isfinite(y).all():
        raise ValueError(f"Non-finite forward returns at horizon {horizon}.")
    x = np.column_stack([(d.regime == regime).to_numpy(dtype=float) for regime in REGIMES])
    if np.linalg.matrix_rank(x) != 4:
        raise ValueError("All four regime cells are required.")
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    residual = y - x @ beta
    valid_scores = x * residual[:, None]
    scores = np.zeros((len(timeline), 4), dtype=float)
    scores[valid] = valid_scores
    covariance = xtx_inv @ _hac_meat(scores) @ xtx_inv

    # Three independent restrictions test equality of all four cell means.
    c = np.array([[-1, 1, 0, 0], [-1, 0, 1, 0], [-1, 0, 0, 1]], dtype=float)
    effect = c @ beta
    effect_cov = c @ covariance @ c.T
    wald = float(effect @ np.linalg.pinv(effect_cov) @ effect)
    omnibus_p = float(chi2.sf(wald, df=3))

    regime_rows = []
    for index, regime in enumerate(REGIMES):
        mask_valid = d.regime.eq(regime).to_numpy()
        count = int(mask_valid.sum())
        mean = float(y[mask_valid].mean())
        influence = np.zeros(len(timeline), dtype=float)
        influence[valid] = (
            (d.regime.eq(regime).to_numpy(dtype=float)) * (y - mean)
        )
        se = float(np.sqrt(max(float(_hac_meat(influence[:, None])[0, 0]), 0.0)) / count)
        z = mean / se if se > 0 else np.nan
        regime_rows.append({
            "horizon": horizon, "regime": regime, "n": count,
            "mean_forward_return": mean, "median_forward_return": float(np.median(y[mask_valid])),
            "hac_se": se, "ci95_low": mean - 1.959963984540054 * se,
            "ci95_high": mean + 1.959963984540054 * se,
            "p_vs_zero_raw": float(2 * norm.sf(abs(z))) if np.isfinite(z) else np.nan,
            "mean_coverage": float(d.loc[mask_valid, f"forward_coverage_{horizon}"].mean()),
        })
    regime_frame = pd.DataFrame(regime_rows)
    regime_frame["p_vs_zero_holm_4"] = _holm(regime_frame.p_vs_zero_raw)

    pair_rows = []
    for i, j in itertools.combinations(range(4), 2):
        vector = np.zeros(4)
        vector[i], vector[j] = 1.0, -1.0
        estimate = float(vector @ beta)
        se = float(np.sqrt(max(float(vector @ covariance @ vector), 0.0)))
        z = estimate / se if se > 0 else np.nan
        pair_rows.append({
            "horizon": horizon, "regime_a": REGIMES[i], "regime_b": REGIMES[j],
            "mean_difference_a_minus_b": estimate, "hac_se": se,
            "ci95_low": estimate - 1.959963984540054 * se,
            "ci95_high": estimate + 1.959963984540054 * se,
            "p_raw": float(2 * norm.sf(abs(z))) if np.isfinite(z) else np.nan,
        })
    pair_frame = pd.DataFrame(pair_rows)
    pair_frame["p_holm_6"] = _holm(pair_frame.p_raw)
    sample_ok = bool((regime_frame.n >= MIN_REGIME_N).all())
    summary = {
        "horizon": horizon, "n_dates": int(len(d)),
        "n_timeline_dates": int(len(timeline)),
        "n_dates_excluded_coverage": int((~valid).sum()),
        "hac_lag": min(HAC_LAG, len(timeline) - 1),
        "wald_chi2_3": wald, "omnibus_p_raw": omnibus_p, "sample_ok": sample_ok,
        "regime_counts": {r.regime: int(r.n) for r in regime_frame.itertuples(index=False)},
    }
    return summary, regime_frame, pair_frame


def run_regime_inference(forward: pd.DataFrame):
    summaries, regimes, contrasts = [], [], []
    for horizon in HORIZONS:
        summary, regime_frame, pair_frame = _infer_horizon(forward, horizon)
        summaries.append(summary)
        regimes.append(regime_frame)
        contrasts.append(pair_frame)
    summary_frame = pd.DataFrame(summaries)
    summary_frame["omnibus_p_holm_3"] = _holm(summary_frame.omnibus_p_raw)
    return summary_frame, pd.concat(regimes, ignore_index=True), pd.concat(contrasts, ignore_index=True)


def render_report(
    summary: pd.DataFrame, regimes: pd.DataFrame, contrasts: pd.DataFrame,
    forward: pd.DataFrame,
) -> str:
    lines = [
        "# Level 2 — Breadth × Dispersion Regime Review", "",
        "## Scope", "",
        "This is a regime-validation study. It does not compare Ridge, RS, ML selectors, Top-10 lift, or portfolio P&L.",
        "Outcome: equal-weight mean forward simple return of the PIT TOP50 constituents fixed at each formation date. A date/horizon is retained only at ≥80% valid constituent price coverage. No missing return is imputed.",
        "Regime labels use trailing PIT breadth and dispersion only; the dispersion threshold uses the previous 240 valid smoothed observations and excludes the current date.", "",
        "## Primary test: equality of forward returns across four regimes", "",
        "| Horizon | N dates | Wald χ²(3) | Raw p | Holm p (3) | Min N gate |",
        "|---:|---:|---:|---:|---:|:---:|",
    ]
    for r in summary.itertuples(index=False):
        lines.append(
            f"| {r.horizon} sessions | {r.n_dates} | {r.wald_chi2_3:.6f} | "
            f"{r.omnibus_p_raw:.6g} | {r.omnibus_p_holm_3:.6g} | {r.sample_ok} |"
        )
    lines += ["", "## Regime-conditional forward returns", ""]
    for horizon in HORIZONS:
        lines += [
            f"### {horizon}-session forward return", "",
            "| Regime | N | Mean | Median | HAC 95% CI | p vs 0 | Holm p (4) | Mean coverage |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for r in regimes[regimes.horizon.eq(horizon)].itertuples(index=False):
            lines.append(
                f"| {r.regime} | {r.n} | {r.mean_forward_return:.6f} | "
                f"{r.median_forward_return:.6f} | [{r.ci95_low:.6f}, {r.ci95_high:.6f}] | "
                f"{r.p_vs_zero_raw:.6g} | {r.p_vs_zero_holm_4:.6g} | {r.mean_coverage:.3f} |"
            )
        lines += [
            "", "Pairwise differences (a minus b), Holm-adjusted within the six contrasts for this horizon:",
            "", "| Regime A | Regime B | Difference | HAC 95% CI | Raw p | Holm p (6) |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for r in contrasts[contrasts.horizon.eq(horizon)].itertuples(index=False):
            lines.append(
                f"| {r.regime_a} | {r.regime_b} | {r.mean_difference_a_minus_b:.6f} | "
                f"[{r.ci95_low:.6f}, {r.ci95_high:.6f}] | {r.p_raw:.6g} | {r.p_holm_6:.6g} |"
            )
        lines.append("")
    lines += [
        "## Coverage diagnostics", "",
        "| Horizon | Dates with valid outcome | Mean coverage | Minimum coverage |",
        "|---:|---:|---:|---:|",
    ]
    for horizon in HORIZONS:
        col = f"forward_coverage_{horizon}"
        valid = forward.loc[forward[f"forward_return_{horizon}"].notna(), col]
        lines.append(
            f"| {horizon} | {len(valid)} | {valid.mean():.3f} | {valid.min():.3f} |"
            if len(valid) else f"| {horizon} | 0 | n/a | n/a |"
        )
    lines += [
        "", "## Interpretation rules", "",
        "- The omnibus test asks whether the four regimes have equal subsequent cross-sectional mean returns at the stated horizon.",
        "- A significant omnibus test establishes that at least one regime mean differs; pairwise contrasts identify supported differences.",
        "- A regime mean's significance against zero is not evidence that it differs from another regime.",
        "- Results are conditional associations, not causal effects or automatically profitable trading rules.",
        "- No selector comparison, sizing rule, or portfolio test is part of Level 2.", "",
    ]
    return "\n".join(lines)


def run_level2(
    panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex,
):
    daily = build_regime_panel(panel, close, calendar)
    forward = build_forward_outcomes(panel, close, calendar)
    merged = daily.merge(forward, on=["formation_date", "pit_constituents"], how="left", validate="one_to_one")
    # Keep warmed-up regimes. Tail dates without sufficient future price history
    # are naturally absent from the horizon-specific inference samples.
    eligible = merged[merged.regime.notna()].copy()
    if eligible.empty:
        raise ValueError("No warmed-up regime dates available.")
    summary, regimes, contrasts = run_regime_inference(eligible)
    return daily, eligible, summary, regimes, contrasts
