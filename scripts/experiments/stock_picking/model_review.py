# scripts/experiments/stock_picking/model_review.py
from __future__ import annotations

import numpy as np
import pandas as pd

HIGHER_IS_BETTER = (
    "spearman", "top10_mean_target", "top10_lift_over_cohort",
    "top10_precision", "average_precision", "roc_auc",
)
LOWER_IS_BETTER = ("log_loss",)
COMPARISON_METRICS = HIGHER_IS_BETTER + LOWER_IS_BETTER


def build_model_review(daily_metrics: pd.DataFrame) -> pd.DataFrame:
    required = {
        "fold_id", "fold_type", "block", "horizon", "target", "algorithm",
        "feature_spec", "spec_type", "families", "excluded_family", "feature_count",
        "formation_date", "n_test", *COMPARISON_METRICS,
    }
    missing = required - set(daily_metrics.columns)
    if missing:
        raise ValueError(f"Daily model metrics missing columns: {sorted(missing)}")
    from .model_training import summarize_model_metrics
    return summarize_model_metrics(daily_metrics)


def build_incremental_comparisons(daily_metrics: pd.DataFrame) -> pd.DataFrame:
    """Paired date-level deltas; positive values always favor the richer specification."""
    rows = []
    group_keys = ["fold_id", "fold_type", "block", "horizon", "target", "algorithm"]
    for key, group in daily_metrics.groupby(group_keys, sort=False, dropna=False):
        indexed = {
            name: part.set_index("formation_date")
            for name, part in group.groupby("feature_spec", sort=False)
        }
        full = indexed.get("combined_all")
        if full is None:
            continue
        common_meta = dict(zip(group_keys, key if isinstance(key, tuple) else (key,)))

        for family in ("past_returns", "cross_security", "risk_control", "pit_liquidity"):
            ablated = indexed.get(f"ablation_without__{family}")
            if ablated is None:
                continue
            matched = full.join(ablated, lsuffix="_full", rsuffix="_ablated", how="inner")
            for metric in COMPARISON_METRICS:
                left, right = matched.get(f"{metric}_full"), matched.get(f"{metric}_ablated")
                if left is None or right is None:
                    continue
                valid = left.notna() & right.notna()
                if not valid.any():
                    continue
                delta = (left[valid] - right[valid]) if metric in HIGHER_IS_BETTER else (
                    right[valid] - left[valid]
                )
                rows.append({
                    **common_meta, "comparison_type": "full_vs_ablation",
                    "comparison": f"contribution_of__{family}", "metric": metric,
                    "paired_dates": int(len(delta)), "mean_delta": float(delta.mean()),
                    "median_delta": float(delta.median()),
                    "positive_share": float((delta > 0).mean()),
                })

        for left_family, right_family in (
            ("past_returns", "cross_security"), ("past_returns", "risk_control"),
            ("past_returns", "pit_liquidity"), ("cross_security", "risk_control"),
            ("cross_security", "pit_liquidity"), ("risk_control", "pit_liquidity"),
        ):
            pair = indexed.get(f"interaction__{left_family}__{right_family}")
            left_single = indexed.get(f"family_only__{left_family}")
            right_single = indexed.get(f"family_only__{right_family}")
            if pair is None or left_single is None or right_single is None:
                continue
            matched = pair[[]].join(
                left_single[list(COMPARISON_METRICS)].add_suffix("_left"), how="inner"
            ).join(right_single[list(COMPARISON_METRICS)].add_suffix("_right"), how="inner")
            matched = matched.join(pair[list(COMPARISON_METRICS)].add_suffix("_pair"), how="inner")
            for metric in COMPARISON_METRICS:
                left = matched.get(f"{metric}_left")
                right = matched.get(f"{metric}_right")
                pair_score = matched.get(f"{metric}_pair")
                if left is None or right is None or pair_score is None:
                    continue
                valid = left.notna() & right.notna() & pair_score.notna()
                if not valid.any():
                    continue
                best_single = (
                    pd.concat([left[valid], right[valid]], axis=1).max(axis=1)
                    if metric in HIGHER_IS_BETTER
                    else pd.concat([left[valid], right[valid]], axis=1).min(axis=1)
                )
                delta = (
                    pair_score[valid] - best_single
                    if metric in HIGHER_IS_BETTER
                    else best_single - pair_score[valid]
                )
                rows.append({
                    **common_meta, "comparison_type": "pair_vs_best_single",
                    "comparison": f"{left_family}__plus__{right_family}", "metric": metric,
                    "paired_dates": int(len(delta)), "mean_delta": float(delta.mean()),
                    "median_delta": float(delta.median()),
                    "positive_share": float((delta > 0).mean()),
                })
    # Compare each combined ML model with the frozen RS score on identical dates.
    external_keys = ["fold_id", "fold_type", "block", "horizon", "target"]
    for key, group in daily_metrics.groupby(external_keys, sort=False, dropna=False):
        rs_rows = group[
            group["algorithm"].eq("external_reference")
            & group["feature_spec"].eq("frozen_rs_240_60")
        ]
        if rs_rows.empty:
            continue
        rs = rs_rows.set_index("formation_date")
        meta = dict(zip(external_keys, key if isinstance(key, tuple) else (key,)))
        for algorithm in ("ridge", "hist_gradient_boosting"):
            model_rows = group[
                group["algorithm"].eq(algorithm) & group["feature_spec"].eq("combined_all")
            ]
            if model_rows.empty:
                continue
            model_scores = model_rows.set_index("formation_date")
            matched = model_scores.join(rs, lsuffix="_model", rsuffix="_rs", how="inner")
            for metric in COMPARISON_METRICS:
                model_metric = matched.get(f"{metric}_model")
                rs_metric = matched.get(f"{metric}_rs")
                if model_metric is None or rs_metric is None:
                    continue
                valid = model_metric.notna() & rs_metric.notna()
                if not valid.any():
                    continue
                delta = (
                    model_metric[valid] - rs_metric[valid]
                    if metric in HIGHER_IS_BETTER
                    else rs_metric[valid] - model_metric[valid]
                )
                rows.append({
                    **meta, "algorithm": algorithm,
                    "comparison_type": "combined_vs_frozen_rs",
                    "comparison": "combined_all__minus__frozen_rs_240_60",
                    "metric": metric, "paired_dates": int(len(delta)),
                    "mean_delta": float(delta.mean()), "median_delta": float(delta.median()),
                    "positive_share": float((delta > 0).mean()),
                })

    if not rows:
        return pd.DataFrame(columns=[
            *group_keys, "comparison_type", "comparison", "metric",
            "paired_dates", "mean_delta", "median_delta", "positive_share",
        ])
    return pd.DataFrame(rows).sort_values(
        ["fold_id", "horizon", "target", "algorithm", "comparison_type", "comparison", "metric"]
    ).reset_index(drop=True)


def render_model_review(summary: pd.DataFrame, comparisons: pd.DataFrame) -> str:
    lines = [
        "# Level 1 Stage 4 — Model Training & Incremental Feature Value", "",
        "Date-level OOS metrics are averaged across formation dates. The date is the evaluation unit; securities within a date are not treated as independent temporal observations.", "",
        "A constant no-skill baseline and frozen RS 240/60 external rank reference are included. RS is never an ML input. Family-only models are the first gate; combined-pool, leave-one-family-out and two-family nonlinear joint-information tests follow. Standalone feature IC is not a feature admission gate.", "",
        "The Stage 3 final block is a frozen evaluation block. Because its period was already inspected in the Stage 3 baseline review, it is not an untouched independent confirmation sample. No statistical significance or economic portfolio value is claimed here.", "",
        "## Model performance", "",
        "| Fold | Block | H | Target | Algorithm | Feature spec | Dates | Spearman | Top10 lift | AP | ROC-AUC | Log loss | Top10 precision |",
        "|---|---|---:|:---:|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    cols = [
        "fold_id", "block", "horizon", "target", "algorithm", "feature_spec", "dates",
        "mean_spearman", "mean_top10_lift_over_cohort", "mean_average_precision",
        "mean_roc_auc", "mean_log_loss", "mean_top10_precision",
    ]
    for row in summary[cols].itertuples(index=False, name=None):
        vals = []
        for value in row:
            if pd.isna(value):
                vals.append("")
            elif isinstance(value, (float, int, np.number)):
                vals.append(f"{value:.5f}" if abs(value) < 1 else f"{value:.3f}")
            else:
                vals.append(str(value))
        lines.append("| " + " | ".join(vals) + " |")

    lines.extend([
        "", "## Paired incremental comparisons", "",
        "For full-vs-ablation rows, positive delta means the full model is better than the model with that family removed. For pair-vs-best-single rows, positive delta means the two-family nonlinear model is better than the stronger of its two family-only models on the same date. For combined-vs-frozen-RS rows, positive delta means the combined ML score is better than frozen RS. For log loss, signs are reversed so positive always favors the richer specification.", "",
        "| Fold | H | Target | Algorithm | Comparison | Metric | Paired dates | Mean delta | Median delta | Share positive |",
        "|---|---:|:---:|---|---|---|---:|---:|---:|---:|",
    ])
    if not comparisons.empty:
        for row in comparisons.itertuples(index=False):
            vals = [
                str(row.fold_id), str(row.horizon), str(row.target), str(row.algorithm),
                str(row.comparison), str(row.metric), str(row.paired_dates),
                f"{row.mean_delta:.6f}", f"{row.median_delta:.6f}",
                f"{row.positive_share:.3f}",
            ]
            lines.append("| " + " | ".join(vals) + " |")
    lines.extend([
        "", "## Interpretation rules",
        "- Compare specifications only within the same fold, horizon, target, algorithm and evaluation cohort.",
        "- Family-only results show standalone family information; they do not establish conditional incremental value.",
        "- Combined-vs-frozen-RS deltas compare ML output with the external rank reference on matched dates; RS is not a required hurdle for every feature family.",
        "- Full-vs-ablation paired deltas estimate conditional family contribution in the combined model.",
        "- Pair-vs-best-single comparisons test joint family utility. They do not isolate a pure interaction effect because both family main effects remain in the pair model.",
        "- A positive average delta in one fold is not sufficient. Look for repeatability across chronological folds and compare both model classes.",
        "- The 250 Stage 3 random draws are not 250 independent market histories and are not a model-validation sample.",
        "- Dependence-aware inference, multiplicity correction and economic TOP10 portfolio evaluation are separate follow-on work.", "",
    ])
    return "\n".join(lines)
