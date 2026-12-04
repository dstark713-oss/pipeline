# scripts/experiments/stock_picking/model_review.py
from __future__ import annotations

import pandas as pd


def build_model_review(daily_metrics: pd.DataFrame) -> pd.DataFrame:
    required = {
        "fold_id", "fold_type", "block", "horizon", "target", "algorithm",
        "feature_spec", "spec_type", "families", "excluded_family", "feature_count",
        "formation_date", "n_test", "spearman", "top10_mean_target",
        "top10_lift_over_cohort", "average_precision", "roc_auc", "log_loss",
        "top10_precision",
    }
    missing = required - set(daily_metrics.columns)
    if missing:
        raise ValueError(f"Daily model metrics missing columns: {sorted(missing)}")
    from .model_training import summarize_model_metrics
    return summarize_model_metrics(daily_metrics)


def render_model_review(summary: pd.DataFrame) -> str:
    lines = [
        "# Level 1 Stage 4 — Model Training & Incremental Feature Value", "",
        "This report aggregates date-level out-of-sample metrics. Dates are the evaluation unit; securities within a date are not treated as independent time observations.", "",
        "Family-only models are the first gate. Combined-pool, leave-one-family-out and two-family nonlinear interaction tests follow. A feature family is not accepted or rejected by standalone IC. Its value is assessed through changes in model-level OOS performance on matched dates and cohorts.", "",
        "The Stage 3 final block is shown as a frozen evaluation block. Because the underlying period was already inspected in the Stage 3 baseline review, it is not described as an untouched independent confirmation sample. No statistical significance or economic portfolio value is claimed here.", "",
        "Primary metrics: A/B use daily Spearman rank correlation and top-10 mean target/lift; C uses average precision, ROC-AUC, log loss and top-10 precision. Means below are arithmetic averages across formation dates.", "",
        "| Fold | Block | Horizon | Target | Algorithm | Feature spec | Dates | Spearman | Top10 lift | AP | ROC-AUC | Log loss | Top10 precision |",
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
            elif isinstance(value, (float, int)):
                vals.append(f"{value:.5f}" if abs(value) < 1 else f"{value:.3f}")
            else:
                vals.append(str(value))
        lines.append("| " + " | ".join(vals) + " |")
    lines.extend([
        "", "Interpretation rules:",
        "- Compare specifications only within the same fold, horizon, target, algorithm and evaluation cohort.",
        "- Family-only results show whether a family carries usable information on its own; they do not establish conditional incremental value.",
        "- Full-vs-ablation estimates conditional family contribution in the combined model.",
        "- Two-family tree models are exploratory complementarity checks, not causal interaction proof.",
        "- The 250 Stage 3 random draws are not 250 independent market histories and are not a model-validation sample.",
        "- Dependence-aware inference, multiplicity correction and economic TOP10 portfolio evaluation are separate follow-on work.", "",
    ])
    return "\n".join(lines)
