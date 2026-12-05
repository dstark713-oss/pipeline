"""Pre-registered Trend × Volatility panel-state test.

No portfolio simulation, exposure decisions, or model fitting occurs here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm

HORIZON = 20
THRESHOLD_WINDOW = 756
THRESHOLD_QUANTILE = 0.80
TREND_WINDOW = 20
TREND_MIN_PERIODS = 16
MIN_STATE_N = 100
MIN_PERIOD_STATE_N = 30
HAC_LAG = 59
BOOTSTRAP_BLOCK_LENGTHS = (60, 120, 240)
BOOTSTRAP_REPLICATES = 1000
SEED = 20261206


def build_panel_state(
    panel_returns: pd.Series,
    volatility_ratio: pd.Series,
) -> pd.DataFrame:
    """Build the frozen point-in-time state on a complete trading-session index."""
    returns = pd.to_numeric(panel_returns, errors="coerce").astype(float).sort_index()
    ratio = pd.to_numeric(volatility_ratio, errors="coerce").astype(float).sort_index()
    if returns.index.has_duplicates or ratio.index.has_duplicates:
        raise ValueError("Panel-return and volatility-ratio indexes must be unique.")
    if not returns.index.equals(ratio.index):
        raise ValueError("Panel-return and volatility-ratio indexes must match exactly.")
    if not isinstance(returns.index, pd.DatetimeIndex):
        raise TypeError("Signal inputs must use a DatetimeIndex.")
    if not returns.index.is_monotonic_increasing:
        raise ValueError("Signal dates must be chronological.")
    if ((returns.dropna() <= -1.0) | ~np.isfinite(returns.dropna())).any():
        raise ValueError("Valid panel simple returns must be finite and greater than -100%.")
    if ((ratio.dropna() < 0) | ~np.isfinite(ratio.dropna())).any():
        raise ValueError("Valid volatility ratios must be finite and non-negative.")

    log_returns = np.log1p(returns.where(returns > -1.0))
    trend = np.expm1(
        log_returns.rolling(TREND_WINDOW, min_periods=TREND_MIN_PERIODS).sum()
    )
    # Shift first: the current ratio is never used to set its own threshold.
    threshold = ratio.shift(1).rolling(
        THRESHOLD_WINDOW, min_periods=THRESHOLD_WINDOW
    ).quantile(THRESHOLD_QUANTILE)
    available = trend.notna() & ratio.notna() & threshold.notna()
    risk_on = trend.gt(0) & ratio.le(threshold)
    state = pd.Series(pd.NA, index=returns.index, dtype="object")
    state.loc[available & risk_on] = "risk_on"
    state.loc[available & ~risk_on] = "risk_off"
    return pd.DataFrame({
        "date": returns.index,
        "trend20": trend.to_numpy(),
        "v20_60": ratio.to_numpy(),
        "prior_v20_60_q80": threshold.to_numpy(),
        "state": state.to_numpy(),
        "signal_available": available.to_numpy(),
    })


def _hac_variance(influence: np.ndarray, max_lag: int = HAC_LAG) -> float:
    x = np.asarray(influence, dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError("HAC influence series must be a finite one-dimensional array.")
    n = len(x)
    if n < 2:
        raise ValueError("At least two chronological observations are required.")
    lag = min(int(max_lag), n - 1)
    centered = x - x.mean()
    variance_sum = float(centered @ centered)
    for k in range(1, lag + 1):
        weight = 1.0 - k / (lag + 1.0)
        covariance_sum = float(centered[k:] @ centered[:-k])
        variance_sum += 2.0 * weight * covariance_sum
    return max(variance_sum, 0.0)


def _mean_difference(frame: pd.DataFrame) -> tuple[float, int, int]:
    valid = frame["state"].isin(["risk_on", "risk_off"]) & frame["forward_return_20"].notna()
    sample = frame.loc[valid]
    on = sample.loc[sample.state.eq("risk_on"), "forward_return_20"].to_numpy(float)
    off = sample.loc[sample.state.eq("risk_off"), "forward_return_20"].to_numpy(float)
    if not len(on) or not len(off):
        return np.nan, len(on), len(off)
    return float(on.mean() - off.mean()), len(on), len(off)


def _hac_test(frame: pd.DataFrame) -> dict:
    valid = frame["state"].isin(["risk_on", "risk_off"]) & frame["forward_return_20"].notna()
    sample = frame.loc[valid]
    y = sample["forward_return_20"].to_numpy(float)
    state = sample["state"].to_numpy()
    on = state == "risk_on"
    off = state == "risk_off"
    n_on, n_off = int(on.sum()), int(off.sum())
    if not n_on or not n_off:
        raise ValueError("Both Risk-on and Risk-off observations are required.")
    mu_on, mu_off = float(y[on].mean()), float(y[off].mean())
    delta = mu_on - mu_off

    # Influence function for difference in conditional means, mapped back onto
    # the complete session grid so missing labels/signals do not compress time.
    influence = np.zeros(len(frame), dtype=float)
    valid_positions = np.flatnonzero(valid.to_numpy())
    influence[valid_positions[on]] = (y[on] - mu_on) / n_on
    influence[valid_positions[off]] = -(y[off] - mu_off) / n_off
    variance = _hac_variance(influence, HAC_LAG)
    se = float(np.sqrt(variance))
    z = delta / se if se > 0 else (0.0 if delta == 0 else np.inf * np.sign(delta))
    return {
        "delta": delta,
        "n_risk_on": n_on,
        "n_risk_off": n_off,
        "hac_se": se,
        "hac_ci95_low": delta - 1.959963984540054 * se,
        "hac_ci95_high": delta + 1.959963984540054 * se,
        "hac_z": float(z),
        "hac_p_one_sided": float(norm.sf(z)),
        "hac_lag": min(HAC_LAG, len(frame) - 1),
    }


def _block_bootstrap(
    frame: pd.DataFrame,
    block_length: int,
    replicates: int = BOOTSTRAP_REPLICATES,
    seed: int = SEED,
) -> dict:
    if block_length <= 0 or block_length >= len(frame):
        raise ValueError("Bootstrap block length must be positive and shorter than timeline.")
    if replicates < 100:
        raise ValueError("At least 100 bootstrap replicates are required.")
    states = frame["state"].fillna("unavailable").astype(str).to_numpy(dtype=object)
    outcomes = frame["forward_return_20"].to_numpy(float)
    n = len(frame)
    rng = np.random.default_rng(seed + int(block_length))
    n_blocks = int(np.ceil(n / block_length))
    estimates = np.empty(replicates, dtype=float)
    for b in range(replicates):
        starts = rng.integers(0, n, size=n_blocks)
        idx = np.concatenate([
            (start + np.arange(block_length)) % n for start in starts
        ])[:n]
        sampled_state = states[idx]
        sampled_y = outcomes[idx]
        on = (sampled_state == "risk_on") & np.isfinite(sampled_y)
        off = (sampled_state == "risk_off") & np.isfinite(sampled_y)
        if not on.any() or not off.any():
            estimates[b] = np.nan
        else:
            estimates[b] = float(sampled_y[on].mean() - sampled_y[off].mean())
    estimates = estimates[np.isfinite(estimates)]
    if len(estimates) < int(replicates * 0.95):
        raise RuntimeError(
            f"Only {len(estimates)}/{replicates} bootstrap samples contained both states."
        )
    low, high = np.quantile(estimates, [0.025, 0.975])
    return {
        "block_length": int(block_length),
        "replicates_requested": int(replicates),
        "replicates_valid": int(len(estimates)),
        "ci95_low": float(low),
        "ci95_high": float(high),
        "bootstrap_median": float(np.median(estimates)),
        "bootstrap_positive_share": float(np.mean(estimates > 0)),
    }


def _period_stability(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    chunks = np.array_split(np.arange(len(frame)), 4)
    period_rows = []
    period_ids = np.full(len(frame), -1, dtype=int)
    for i, idx in enumerate(chunks, start=1):
        period_ids[idx] = i
        part = frame.iloc[idx]
        delta, n_on, n_off = _mean_difference(part)
        enough = n_on >= MIN_PERIOD_STATE_N and n_off >= MIN_PERIOD_STATE_N
        period_rows.append({
            "period": i,
            "start": part.date.min(),
            "end": part.date.max(),
            "n_risk_on": n_on,
            "n_risk_off": n_off,
            "delta": delta,
            "estimable": bool(enough),
            "positive": bool(delta > 0) if enough else False,
        })
    periods = pd.DataFrame(period_rows)
    loo_rows = []
    for excluded in range(1, 5):
        part = frame.loc[period_ids != excluded]
        delta, n_on, n_off = _mean_difference(part)
        loo_rows.append({
            "excluded_period": excluded,
            "n_risk_on": n_on,
            "n_risk_off": n_off,
            "delta": delta,
            "positive": bool(delta > 0) if np.isfinite(delta) else False,
        })
    return periods, pd.DataFrame(loo_rows)


def _state_diagnostics(frame: pd.DataFrame) -> pd.DataFrame:
    valid = frame.loc[
        frame.state.isin(["risk_on", "risk_off"]) & frame.forward_return_20.notna()
    ].copy()
    rows = []
    for state in ("risk_on", "risk_off"):
        part = valid.loc[valid.state.eq(state)]
        y = part.forward_return_20.to_numpy(float)
        negative = y[y < 0]
        rows.append({
            "state": state,
            "n": int(len(part)),
            "share_of_valid_sample": float(len(part) / len(valid)) if len(valid) else np.nan,
            "mean": float(np.mean(y)) if len(y) else np.nan,
            "median": float(np.median(y)) if len(y) else np.nan,
            "q10": float(np.quantile(y, 0.10)) if len(y) else np.nan,
            "q90": float(np.quantile(y, 0.90)) if len(y) else np.nan,
            "mean_negative_return": float(np.mean(negative)) if len(negative) else np.nan,
            "mean_endpoint_coverage": float(part.coverage.mean()) if "coverage" in part else np.nan,
        })
    return pd.DataFrame(rows)



def _episode_diagnostics(frame: pd.DataFrame) -> pd.DataFrame:
    labels = frame["state"].fillna("unavailable").astype(str)
    run_id = labels.ne(labels.shift()).cumsum()
    runs = pd.DataFrame({"state": labels, "run_id": run_id}).groupby(
        ["state", "run_id"], sort=False
    ).size().rename("length").reset_index()
    rows = []
    for state in ("risk_on", "risk_off"):
        lengths = runs.loc[runs.state.eq(state), "length"].to_numpy(dtype=int)
        rows.append({
            "state": state,
            "episode_count": int(len(lengths)),
            "mean_episode_sessions": float(lengths.mean()) if len(lengths) else np.nan,
            "median_episode_sessions": float(np.median(lengths)) if len(lengths) else np.nan,
            "max_episode_sessions": int(lengths.max()) if len(lengths) else 0,
        })
    return pd.DataFrame(rows)


def run_trend_volatility_test(
    states: pd.DataFrame,
    targets: pd.DataFrame,
    bootstrap_replicates: int = BOOTSTRAP_REPLICATES,
) -> dict:
    """Run the one frozen H=20 conditional-mean test and predeclared diagnostics."""
    required_state = {"date", "trend20", "v20_60", "prior_v20_60_q80", "state", "signal_available"}
    required_target = {"date", "horizon", "target_date", "target_return", "coverage"}
    if required_state - set(states.columns):
        raise ValueError(f"State frame missing columns: {sorted(required_state - set(states.columns))}")
    if required_target - set(targets.columns):
        raise ValueError(f"Target frame missing columns: {sorted(required_target - set(targets.columns))}")
    s = states.copy()
    t = targets.loc[targets.horizon.eq(HORIZON)].copy()
    if t.empty:
        raise ValueError("No H=20 target rows were supplied.")
    s["date"] = pd.to_datetime(s.date)
    t["date"] = pd.to_datetime(t.date)
    t["target_date"] = pd.to_datetime(t.target_date)
    if s.date.duplicated().any() or t.date.duplicated().any():
        raise ValueError("State and H=20 target inputs must have unique formation dates.")
    if not s.date.is_monotonic_increasing or not t.date.is_monotonic_increasing:
        raise ValueError("State and target inputs must be chronological.")
    if not t.target_date.gt(t.date).all():
        raise ValueError("Every forward target date must follow its formation date.")
    if not set(t.horizon.unique()).issubset({HORIZON}):
        raise ValueError("Only the frozen H=20 target is allowed.")
    if ((t.target_return.dropna() <= -1.0) | ~np.isfinite(t.target_return.dropna())).any():
        raise ValueError("Valid forward simple returns must be finite and greater than -100%.")
    if not s.state.dropna().isin(["risk_on", "risk_off"]).all():
        raise ValueError("Unknown state labels.")
    if not s.signal_available.eq(s.state.notna()).all():
        raise ValueError("Signal availability flag does not match the state labels.")
    classified = s.signal_available.astype(bool)
    expected_risk_on = s.trend20.gt(0) & s.v20_60.le(s.prior_v20_60_q80)
    if not s.loc[classified, "state"].eq(
        np.where(expected_risk_on.loc[classified], "risk_on", "risk_off")
    ).all():
        raise ValueError("State labels do not match the frozen Trend × Volatility rule.")
    t["target_return"] = pd.to_numeric(t.target_return, errors="coerce")
    t["coverage"] = pd.to_numeric(t.coverage, errors="coerce")
    valid_targets = t.target_return.notna()
    if not t.loc[valid_targets, "coverage"].between(0.80, 1.0).all():
        raise ValueError("Valid H=20 targets must retain at least 80% endpoint coverage.")
    frame = s.merge(
        t[["date", "target_date", "target_return", "coverage"]],
        on="date", how="left", validate="one_to_one",
    ).rename(columns={"target_return": "forward_return_20"})
    # Preserve the complete signal timeline; do not compress missing target rows.
    frame = frame.sort_values("date").reset_index(drop=True)
    valid = frame.state.isin(["risk_on", "risk_off"]) & frame.forward_return_20.notna()
    hac = _hac_test(frame)
    bootstrap = pd.DataFrame([
        _block_bootstrap(frame, length, bootstrap_replicates, SEED)
        for length in BOOTSTRAP_BLOCK_LENGTHS
    ])
    periods, loo = _period_stability(frame)
    diagnostics = _state_diagnostics(frame)
    episodes = _episode_diagnostics(frame)
    estimable_periods = periods.estimable.all()
    state_sample_ok = min(hac["n_risk_on"], hac["n_risk_off"]) >= MIN_STATE_N
    gate = bool(
        hac["delta"] > 0
        and hac["hac_ci95_low"] > 0
        and hac["hac_p_one_sided"] < 0.05
        and state_sample_ok
        and (bootstrap.ci95_low > 0).all()
        and estimable_periods
        and int(periods.positive.sum()) >= 3
        and loo.positive.all()
    )
    metadata = {
        "hypothesis": "mean forward H20 return in Risk-on exceeds Risk-off",
        "horizon": HORIZON,
        "threshold_window_sessions": THRESHOLD_WINDOW,
        "threshold_quantile": THRESHOLD_QUANTILE,
        "trend_window_sessions": TREND_WINDOW,
        "trend_min_periods": TREND_MIN_PERIODS,
        "hac_primary_lag": HAC_LAG,
        "bootstrap_block_lengths": list(BOOTSTRAP_BLOCK_LENGTHS),
        "bootstrap_replicates": int(bootstrap_replicates),
        "seed": SEED,
        "minimum_state_n": MIN_STATE_N,
        "state_sample_size_gate_pass": bool(state_sample_ok),
        "statistical_gate_pass": gate,
        "valid_observations": int(valid.sum()),
        "signal_available_dates": int(frame.signal_available.sum()),
        "target_missing_or_unavailable_dates": int((frame.signal_available & frame.forward_return_20.isna()).sum()),
        "research_reuse_caveat": True,
    }
    return {
        "metadata": metadata,
        "primary": hac,
        "bootstrap": bootstrap,
        "periods": periods,
        "leave_one_period_out": loo,
        "state_diagnostics": diagnostics,
        "episode_diagnostics": episodes,
        "timeline": frame,
    }


def render_report(result: dict) -> str:
    m, p = result["metadata"], result["primary"]
    lines = [
        "# Trend × Volatility Gate — Statistical Test Report", "",
        "## Scope", "",
        "This is a historical conditional-return inference test, not a portfolio simulation, exposure rule, or trading recommendation.",
        "Signal: Risk-on when the trailing 20-session compounded PIT panel return is positive and the current V20/V60 ratio is no higher than its prior-756-session 80th percentile; Risk-off otherwise when the signal is available.",
        "Outcome: H=20 forward equal-weight adjusted-price return of the fixed formation-date PIT TOP50 cohort, with the established >=80% endpoint price-coverage rule.",
        "The trailing signal uses the daily reconstituted PIT panel return series; the forward outcome uses the fixed formation-date cohort. These are deliberately distinct objects.",
        "Adjusted-price outcomes are not guaranteed total returns; dividend completeness is not guaranteed.",
        "The same broad historical market dataset has been examined in earlier research. This is not an untouched independent confirmation sample.", "",
        "## Frozen specification", "",
        f"- Trend window: {m['trend_window_sessions']} sessions; minimum valid panel returns: {m['trend_min_periods']}.",
        f"- Volatility threshold: prior {m['threshold_window_sessions']} sessions, quantile {m['threshold_quantile']:.0%}; current date excluded.",
        f"- Primary horizon: H={m['horizon']}; HAC lag: {m['hac_primary_lag']}.",
        f"- Circular moving-block bootstrap: {m['bootstrap_replicates']} replicates; blocks {', '.join(map(str, m['bootstrap_block_lengths']))}.",
        f"- Valid state/outcome observations: {m['valid_observations']:,}; signal-available dates: {m['signal_available_dates']:,}.", "",
        "## Primary test", "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Risk-on observations | {p['n_risk_on']:,} |",
        f"| Risk-off observations | {p['n_risk_off']:,} |",
        f"| Mean difference, Risk-on minus Risk-off | {p['delta']:.8f} |",
        f"| HAC standard error | {p['hac_se']:.8f} |",
        f"| HAC 95% CI | [{p['hac_ci95_low']:.8f}, {p['hac_ci95_high']:.8f}] |",
        f"| One-sided HAC p-value | {p['hac_p_one_sided']:.8g} |",
        f"| Minimum state sample-size gate | {m['state_sample_size_gate_pass']} |", "",
        "## Moving-block bootstrap", "",
        "| Block length | Valid replicates | 95% CI | Positive share |",
        "|---:|---:|---:|---:|",
    ]
    for r in result["bootstrap"].itertuples(index=False):
        lines.append(
            f"| {r.block_length} | {r.replicates_valid}/{r.replicates_requested} | "
            f"[{r.ci95_low:.8f}, {r.ci95_high:.8f}] | {r.bootstrap_positive_share:.3f} |"
        )
    lines += ["", "## Chronological stability", "",
        "| Period | Start | End | Risk-on N | Risk-off N | Difference | Estimable |",
        "|---:|---|---|---:|---:|---:|:---:|"]
    for r in result["periods"].itertuples(index=False):
        lines.append(
            f"| {r.period} | {r.start.date()} | {r.end.date()} | {r.n_risk_on} | "
            f"{r.n_risk_off} | {r.delta:.8f} | {r.estimable} |"
        )
    lines += ["", "### Leave-one-period-out", "",
        "| Excluded period | Risk-on N | Risk-off N | Difference |",
        "|---:|---:|---:|---:|"]
    for r in result["leave_one_period_out"].itertuples(index=False):
        lines.append(
            f"| {r.excluded_period} | {r.n_risk_on} | {r.n_risk_off} | {r.delta:.8f} |"
        )
    lines += ["", "## State diagnostics (descriptive only)", "",
        "| State | N | Sample share | Mean | Median | Q10 | Q90 | Mean negative return | Mean endpoint coverage |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in result["state_diagnostics"].itertuples(index=False):
        lines.append(
            f"| {r.state} | {r.n} | {r.share_of_valid_sample:.3f} | {r.mean:.6f} | "
            f"{r.median:.6f} | {r.q10:.6f} | {r.q90:.6f} | "
            f"{r.mean_negative_return:.6f} | {r.mean_endpoint_coverage:.3f} |"
        )
    lines += ["", "## State episode diagnostics", "",
        "| State | Episodes | Mean length | Median length | Maximum length |",
        "|---|---:|---:|---:|---:|"]
    for r in result["episode_diagnostics"].itertuples(index=False):
        lines.append(
            f"| {r.state} | {r.episode_count} | {r.mean_episode_sessions:.1f} | "
            f"{r.median_episode_sessions:.1f} | {r.max_episode_sessions} |"
        )
    lines += ["", "## Predeclared gate", "",
        f"**Result: {'PASS' if m['statistical_gate_pass'] else 'FAIL'}**",
        "",
        "Pass requires positive overall difference, positive HAC 95% lower bound, one-sided HAC p < 0.05, positive bootstrap lower bounds at all block lengths, at least three positive and all four estimable chronological periods, all positive leave-one-period-out differences, and at least 100 observations per state.",
        "",
        "A pass is historical statistical evidence only. It does not establish investable net alpha, causality, an independently replicated result, or a validated exposure policy. A separate full-pipeline economic design is required before any trading interpretation.",
        "",
        "No HMM/PCA or alternative thresholds were tested. A failed gate closes this hypothesis; it does not authorize post-hoc replacement searches.",
    ]
    return "\n".join(lines) + "\n"


def write_outputs(result: dict, output_dir, report_path):
    from pathlib import Path
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    result["bootstrap"].to_csv(output / "trend_volatility_bootstrap.csv", index=False)
    result["periods"].to_csv(output / "trend_volatility_periods.csv", index=False)
    result["leave_one_period_out"].to_csv(output / "trend_volatility_loo.csv", index=False)
    result["state_diagnostics"].to_csv(output / "trend_volatility_state_diagnostics.csv", index=False)
    result["episode_diagnostics"].to_csv(output / "trend_volatility_episode_diagnostics.csv", index=False)
    result["timeline"].to_parquet(output / "trend_volatility_timeline.parquet", index=False)
    import json
    (output / "trend_volatility_run_metadata.json").write_text(
        json.dumps(result["metadata"] | result["primary"], indent=2, default=str),
        encoding="utf-8",
    )
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_report(result), encoding="utf-8")
    return path
