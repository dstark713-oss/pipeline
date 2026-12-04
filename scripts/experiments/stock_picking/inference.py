# scripts/experiments/stock_picking/inference.py
from __future__ import annotations
import json
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

FOLDS = ("wf1", "wf2", "wf3", "wf4")
HORIZONS = (5, 20, 60)
TARGETS = ("A", "B", "C")
ALGORITHMS = ("ridge", "hist_gradient_boosting")
FAMILIES = ("past_returns", "cross_security", "risk_control", "pit_liquidity")
METRIC = "top10_lift_over_cohort"
HAC_LAG = 299
BLOCK_LENGTHS = (120, 240, 300)
BOOTSTRAP_REPS = 1000
SEED = 20261204


def holm_adjust(p_values):
    values = np.asarray(p_values, dtype="float64")
    result = np.full(values.shape, np.nan)
    idx = np.flatnonzero(np.isfinite(values))
    order = idx[np.argsort(values[idx])]
    running = 0.0
    for rank, pos in enumerate(order):
        running = max(running, min(1.0, (len(order) - rank) * values[pos]))
        result[pos] = running
    return result


def hac_mean_inference(values, max_lag=HAC_LAG):
    x = np.asarray(values, dtype="float64")
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 3:
        raise ValueError(f"At least 3 paired dates required; got {n}.")
    mean = float(x.mean())
    z = x - mean
    lag = min(int(max_lag), n - 1)
    lrv = float(np.dot(z, z) / n)
    for k in range(1, lag + 1):
        gamma = float(np.dot(z[k:], z[:-k]) / n)
        lrv += 2.0 * (1.0 - k / (lag + 1.0)) * gamma
    if not np.isfinite(lrv) or lrv <= 0:
        raise ValueError("Non-positive HAC long-run variance.")
    se = float(np.sqrt(lrv / n))
    critical = float(student_t.ppf(0.975, df=n - 1))
    stat = mean / se
    return {
        "n_dates": n, "mean_delta": mean, "hac_lag": lag, "hac_se": se,
        "hac_t": float(stat),
        "hac_p_raw": float(2 * student_t.sf(abs(stat), df=n - 1)),
        "hac_ci95_low": float(mean - critical * se),
        "hac_ci95_high": float(mean + critical * se),
    }


def _moving_block_sample(values, block_length, rng):
    x = np.asarray(values, dtype="float64")
    n = len(x)
    length = min(int(block_length), n)
    count = int(np.ceil(n / length))
    starts = rng.integers(0, n - length + 1, size=count)
    return np.concatenate([x[s:s + length] for s in starts])[:n]


def block_bootstrap_sensitivity(fold_series, block_length, reps=BOOTSTRAP_REPS, seed=SEED):
    folds = [np.asarray(s, dtype="float64") for s in fold_series if len(s)]
    if not folds or any(not np.isfinite(s).all() for s in folds):
        raise ValueError("Bootstrap requires non-empty finite fold series.")
    rng = np.random.default_rng(seed + int(block_length))
    sizes = [len(s) for s in folds]
    n_total = sum(sizes)
    draws = np.empty(int(reps))
    for b in range(int(reps)):
        total = 0.0
        for series, n in zip(folds, sizes):
            total += float(_moving_block_sample(series, block_length, rng).mean()) * n
        draws[b] = total / n_total
    return {
        "block_length": int(block_length), "bootstrap_reps": int(reps),
        "bootstrap_mean": float(draws.mean()),
        "bootstrap_ci95_low": float(np.quantile(draws, 0.025)),
        "bootstrap_ci95_high": float(np.quantile(draws, 0.975)),
        "bootstrap_share_nonpositive": float(np.mean(draws <= 0)),
        "effective_blocks_approx": float(sum(n / min(block_length, n) for n in sizes)),
    }


def _specifications():
    primary, ablations = [], []
    for target in TARGETS:
        for horizon in HORIZONS:
            for algorithm in ALGORITHMS:
                primary.append({
                    "family": "combined_vs_rs", "target": target, "horizon": horizon,
                    "algorithm": algorithm, "comparison": "combined_all__minus__frozen_rs_240_60",
                })
                for family in FAMILIES:
                    ablations.append({
                        "family": "family_ablation", "target": target, "horizon": horizon,
                        "algorithm": algorithm, "feature_family": family,
                        "comparison": "contribution_of__" + family,
                    })
    return primary, ablations


def _paired_series(daily, spec):
    base = daily[
        daily.fold_id.isin(FOLDS) & daily.horizon.eq(spec["horizon"])
        & daily.target.eq(spec["target"])
    ]
    pieces = []
    for fold in FOLDS:
        group = base[base.fold_id.eq(fold)]
        left = group[
            group.algorithm.eq(spec["algorithm"]) & group.feature_spec.eq("combined_all")
        ][["formation_date", METRIC]]
        if spec["family"] == "combined_vs_rs":
            right = group[
                group.algorithm.eq("external_reference")
                & group.feature_spec.eq("frozen_rs_240_60")
            ][["formation_date", METRIC]]
        else:
            right = group[
                group.algorithm.eq(spec["algorithm"])
                & group.feature_spec.eq("ablation_without__" + spec["feature_family"])
            ][["formation_date", METRIC]]
        pair = left.merge(right, on="formation_date", how="inner", suffixes=("_full", "_other"))
        pair = pair.dropna(subset=[METRIC + "_full", METRIC + "_other"])
        if pair.empty:
            continue
        pair["delta"] = pair[METRIC + "_full"] - pair[METRIC + "_other"]
        pair["fold_id"] = fold
        pair["formation_date"] = pd.to_datetime(pair.formation_date)
        pieces.append(pair[["fold_id", "formation_date", "delta"]])
    if not pieces:
        return pd.DataFrame(columns=["fold_id", "formation_date", "delta"])
    return pd.concat(pieces, ignore_index=True).sort_values(["formation_date", "fold_id"])


def run_inference(daily_metrics):
    required = {"fold_id", "horizon", "target", "algorithm", "feature_spec", "formation_date", METRIC}
    missing = required - set(daily_metrics.columns)
    if missing:
        raise ValueError(f"Stage 4 metrics missing columns: {sorted(missing)}")
    daily = daily_metrics.copy()
    daily["formation_date"] = pd.to_datetime(daily["formation_date"])
    daily = daily[daily.fold_id.isin(FOLDS)].copy()
    if set(daily.fold_id.unique()) != set(FOLDS):
        raise ValueError(f"Expected exactly OOS folds {FOLDS}; lockbox is excluded.")
    primary, ablations = _specifications()
    if (len(primary), len(ablations)) != (18, 72):
        raise AssertionError("Frozen multiplicity families must contain 18 and 72 tests.")

    rows, paired_frames, boot_rows = [], [], []
    for family, specs, expected in (
        ("combined_vs_rs", primary, 18), ("family_ablation", ablations, 72)
    ):
        start = len(rows)
        for spec in specs:
            pair = _paired_series(daily, spec)
            if pair.empty or set(pair.fold_id.unique()) != set(FOLDS):
                raise ValueError(f"Incomplete {family} comparison: {spec}")
            stats = hac_mean_inference(pair.delta.to_numpy(dtype="float64"))
            fold_means = {f: float(pair.loc[pair.fold_id.eq(f), "delta"].mean()) for f in FOLDS}
            loo = {f: float(pair.loc[~pair.fold_id.eq(f), "delta"].mean()) for f in FOLDS}
            rows.append({
                **spec, **stats,
                "fold_means_json": json.dumps(fold_means, sort_keys=True),
                "leave_one_fold_out_json": json.dumps(loo, sort_keys=True),
                "positive_folds": sum(v > 0 for v in fold_means.values()),
                "all_leave_one_fold_out_positive": all(v > 0 for v in loo.values()),
            })
            pair = pair.copy()
            pair["family"] = family
            for key in ("target", "horizon", "algorithm", "comparison"):
                pair[key] = spec[key]
            paired_frames.append(pair)
            fold_series = [
                pair.loc[pair.fold_id.eq(f), "delta"].to_numpy(dtype="float64") for f in FOLDS
            ]
            seed = SEED + spec["horizon"] * 100 + ord(spec["target"]) * 10
            seed += 0 if spec["algorithm"] == "ridge" else 1
            seed += sum(ord(c) for c in spec["comparison"])
            for length in BLOCK_LENGTHS:
                boot_rows.append({
                    "family": family, "target": spec["target"], "horizon": spec["horizon"],
                    "algorithm": spec["algorithm"], "comparison": spec["comparison"],
                    **block_bootstrap_sensitivity(fold_series, length, seed=seed),
                })
        if len(rows) - start != expected:
            raise ValueError(f"Expected {expected} {family} tests; got {len(rows) - start}.")

    summary = pd.DataFrame(rows)
    for family in ("combined_vs_rs", "family_ablation"):
        mask = summary.family.eq(family)
        summary.loc[mask, "holm_p_adjusted"] = holm_adjust(summary.loc[mask, "hac_p_raw"])
    bootstrap = pd.DataFrame(boot_rows)
    boot300 = bootstrap[bootstrap.block_length.eq(300)][
        ["family", "target", "horizon", "algorithm", "comparison",
         "bootstrap_mean", "bootstrap_share_nonpositive"]
    ]
    summary = summary.merge(
        boot300, on=["family", "target", "horizon", "algorithm", "comparison"],
        how="left", validate="one_to_one",
    )
    summary["status"] = "inconclusive"
    primary_mask = summary.family.eq("combined_vs_rs")
    passed = (
        summary.mean_delta.gt(0) & summary.hac_ci95_low.gt(0)
        & summary.holm_p_adjusted.lt(0.05) & summary.bootstrap_mean.gt(0)
        & summary.positive_folds.ge(3) & summary.all_leave_one_fold_out_positive
    )
    summary.loc[primary_mask & passed, "status"] = "pass"
    summary.loc[primary_mask & ~passed & summary.mean_delta.le(0), "status"] = "fail"
    family_mask = summary.family.eq("family_ablation")
    family_pass = (
        summary.mean_delta.gt(0) & summary.holm_p_adjusted.lt(0.05)
        & summary.positive_folds.ge(3) & summary.all_leave_one_fold_out_positive
    )
    summary.loc[family_mask & family_pass, "status"] = "conditional_value_supported"
    summary.loc[family_mask & ~family_pass & summary.mean_delta.le(0), "status"] = "no_positive_mean"
    return summary, pd.concat(paired_frames, ignore_index=True), bootstrap


def render_inference_report(summary, bootstrap):
    primary = summary[summary.family.eq("combined_vs_rs")]
    ablations = summary[summary.family.eq("family_ablation")]
    focus = primary[
        primary.target.eq("B") & primary.algorithm.eq("ridge") & primary.horizon.isin((20, 60))
    ].sort_values("horizon")
    lines = [
        "# Level 1 Stage 5 — Dependence-Aware Inference Review", "",
        "## Scope", "",
        "Only Stage 4 date-level metrics from wf1–wf4 are used. The final 10% lockbox is excluded because its period was already inspected during the Stage 3 baseline review. Securities within a formation date are not independent observations.", "",
        "This is Level 1 selector inference only. No features, targets, models, thresholds or portfolio simulations are added. Research sequence: selector → market regime → sizing → portfolio evaluation. Portfolio testing is deferred until the first three layers are researched and frozen.", "",
        "Positive paired delta favors combined ML over frozen RS 240/60, or the full feature model over the corresponding family ablation.", "",
        "## Primary selector gate: Target B + Ridge", "",
        "| H | N dates | Mean delta | HAC 95% CI | Raw p | Holm p (18) | Positive folds | LOO all positive | Bootstrap mean (300) | Status |",
        "|---:|---:|---:|---:|---:|---:|---:|:---:|---:|---|",
    ]
    for r in focus.itertuples(index=False):
        lines.append(
            f"| {r.horizon} | {r.n_dates} | {r.mean_delta:.6f} | "
            f"[{r.hac_ci95_low:.6f}, {r.hac_ci95_high:.6f}] | {r.hac_p_raw:.6g} | "
            f"{r.holm_p_adjusted:.6g} | {r.positive_folds}/4 | "
            f"{r.all_leave_one_fold_out_positive} | {r.bootstrap_mean:.6f} | {r.status} |"
        )
    lines += [
        "", "Pass requires positive pooled mean, positive HAC(299) 95% lower bound, Holm p<0.05 across all 18 tests, positive 300-session bootstrap point estimate, at least three positive fold means, and positive leave-one-fold-out pooled means. Bootstrap intervals are sensitivity diagnostics, not an extra significance gate.", "",
        "## Complete 18-test combined-vs-RS family", "",
        "| Target | H | Algorithm | N | Mean | HAC CI low | HAC CI high | Raw p | Holm p | Status |",
        "|:---:|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in primary.sort_values(["target", "horizon", "algorithm"]).itertuples(index=False):
        lines.append(
            f"| {r.target} | {r.horizon} | {r.algorithm} | {r.n_dates} | {r.mean_delta:.6f} | "
            f"{r.hac_ci95_low:.6f} | {r.hac_ci95_high:.6f} | {r.hac_p_raw:.6g} | "
            f"{r.holm_p_adjusted:.6g} | {r.status} |"
        )
    lines += [
        "", "## Conditional feature-family contribution", "",
        "A family is supported only if its full-minus-ablation Top-10-lift delta is positive, survives Holm correction across all 72 tests, is positive in at least three folds, and remains positive in every leave-one-fold-out estimate. This is conditional predictive contribution, not causal importance.", "",
        "| Target | H | Algorithm | Family | N | Mean | HAC CI low | HAC CI high | Raw p | Holm p (72) | Positive folds | Status |",
        "|:---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in ablations.sort_values(["target", "horizon", "algorithm", "comparison"]).itertuples(index=False):
        family_name = r.comparison.replace("contribution_of__", "")
        lines.append(
            f"| {r.target} | {r.horizon} | {r.algorithm} | {family_name} | {r.n_dates} | "
            f"{r.mean_delta:.6f} | {r.hac_ci95_low:.6f} | {r.hac_ci95_high:.6f} | "
            f"{r.hac_p_raw:.6g} | {r.holm_p_adjusted:.6g} | {r.positive_folds}/4 | {r.status} |"
        )
    lines += [
        "", "## Fold-level and leave-one-fold-out sensitivity", "",
        "| Family | Target | H | Algorithm | Comparison | Fold means (wf1..wf4) | Leave-one-fold-out pooled means |",
        "|---|:---:|---:|---|---|---|---|",
    ]
    for r in summary.sort_values(["family", "target", "horizon", "algorithm", "comparison"]).itertuples(index=False):
        lines.append(
            f"| {r.family} | {r.target} | {r.horizon} | {r.algorithm} | {r.comparison} | "
            f"{r.fold_means_json} | {r.leave_one_fold_out_json} |"
        )
    lines += [
        "", "## Moving-block bootstrap sensitivity", "",
        f"Moving blocks are sampled independently within each OOS fold; blocks never cross fold boundaries. {BOOTSTRAP_REPS} replicates per comparison and block length, deterministic seed rooted at {SEED}. Long blocks leave few effective chunks.", "",
        "| Family | Target | H | Algorithm | Comparison | Block | CI low | CI high | Share means <= 0 | Approx. effective blocks |",
        "|---|:---:|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in bootstrap.sort_values(["family", "target", "horizon", "algorithm", "comparison", "block_length"]).itertuples(index=False):
        lines.append(
            f"| {r.family} | {r.target} | {r.horizon} | {r.algorithm} | {r.comparison} | "
            f"{r.block_length} | {r.bootstrap_ci95_low:.6f} | {r.bootstrap_ci95_high:.6f} | "
            f"{r.bootstrap_share_nonpositive:.3f} | {r.effective_blocks_approx:.2f} |"
        )
    lines += [
        "", "## Interpretation", "",
        "- Pass means the predeclared predictive-inference gate cleared; it does not establish profitability or tradability.",
        "- Inconclusive means evidence did not clear the full gate; it is not proof of no information.",
        "- Fail is reserved for a non-positive pooled mean in a primary selector comparison.",
        "- Positive raw family deltas are not enough; the full 72-test correction and fold robustness apply.",
        "- Long block lengths leave few effective blocks. Bootstrap sensitivity cannot manufacture independent market histories.",
        "- The lockbox is not used in this inference because it was previously inspected.",
        "", "## Next sequence", "",
        "1. Complete Level 1 selector inference.",
        "2. If supported, separately design Level 2 market-regime research, without portfolio simulation.",
        "3. After Level 2, separately design Level 3 sizing research, without a full portfolio test.",
        "4. Only after selector, regime and sizing are frozen, propose and approve a portfolio evaluation.", ""
    ]
    return "\n".join(lines)
