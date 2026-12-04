# scripts/experiments/stock_picking/baseline_review.py
from __future__ import annotations

import pandas as pd


def build_baseline_review(selector: pd.DataFrame, random_draws: pd.DataFrame,
                          manifest: pd.DataFrame) -> pd.DataFrame:
    """Create descriptive fold summaries; deliberately performs no inference."""
    required_selector = {
        "formation_date", "horizon", "baseline", "selected_count",
        "valid_outcome_count", "mean_target_relative_return", "mean_forward_log_return",
    }
    required_random = {
        "formation_date", "horizon", "draw", "selected_count",
        "valid_outcome_count", "mean_target_relative_return", "mean_forward_log_return",
    }
    if required_selector - set(selector.columns):
        raise ValueError(f"Selector data missing: {sorted(required_selector - set(selector.columns))}")
    if required_random - set(random_draws.columns):
        raise ValueError(f"Random data missing: {sorted(required_random - set(random_draws.columns))}")
    if {"session_date", "block"} - set(manifest.columns):
        raise ValueError("Manifest requires session_date and block.")

    s = selector.copy()
    r = random_draws.copy()
    m = manifest[["session_date", "block"]].copy()
    for frame, col in ((s, "formation_date"), (r, "formation_date"), (m, "session_date")):
        frame[col] = pd.to_datetime(frame[col])
    s = s.merge(m.rename(columns={"session_date": "formation_date"}), on="formation_date",
                how="left", validate="many_to_one")
    r = r.merge(m.rename(columns={"session_date": "formation_date"}), on="formation_date",
                how="left", validate="many_to_one")
    if s["block"].isna().any() or r["block"].isna().any():
        raise ValueError("Baseline dates do not fully map to the temporal manifest.")

    rows = []
    for (block, horizon), group in s.groupby(["block", "horizon"], sort=False):
        for baseline, part in group.groupby("baseline", sort=False):
            rows.append({
                "block": block, "horizon": int(horizon), "baseline": baseline,
                "dates": int(part["formation_date"].nunique()),
                "mean_relative_return_bp": float(part["mean_target_relative_return"].mean() * 10000),
                "mean_forward_log_return_bp": float(part["mean_forward_log_return"].mean() * 10000),
                "outcome_coverage_pct": float(
                    part["valid_outcome_count"].sum() / part["selected_count"].sum() * 100
                ) if part["selected_count"].sum() else float("nan"),
                "mean_valid_names": float(part["valid_outcome_count"].mean()),
            })

    # Each draw index defines a reproducible date-wise random selection sequence.
    # Its across-date mean is a descriptive randomization reference, not a CI.
    r_draw = (r.groupby(["block", "horizon", "draw"], sort=False)
              .agg(mean_relative=("mean_target_relative_return", "mean"),
                   mean_raw=("mean_forward_log_return", "mean"),
                   valid=("valid_outcome_count", "sum"),
                   selected=("selected_count", "sum"))
              .reset_index())
    r_date = (r.groupby(["block", "horizon", "formation_date"], sort=False)
              .agg(random_relative=("mean_target_relative_return", "mean"),
                   random_raw=("mean_forward_log_return", "mean"))
              .reset_index())
    rs = s[s["baseline"] == "frozen_rs_240_60_top10"]
    rs_date = rs[["block", "horizon", "formation_date", "mean_target_relative_return",
                  "mean_forward_log_return"]]
    paired = rs_date.merge(r_date, on=["block", "horizon", "formation_date"],
                           how="inner", validate="one_to_one")
    paired["relative_diff"] = paired["mean_target_relative_return"] - paired["random_relative"]
    paired["raw_diff"] = paired["mean_forward_log_return"] - paired["random_raw"]
    paired_summary = (paired.groupby(["block", "horizon"], sort=False)
                      .agg(rs_minus_random_relative_bp=("relative_diff", lambda x: x.mean() * 10000),
                           rs_minus_random_raw_bp=("raw_diff", lambda x: x.mean() * 10000))
                      .reset_index())

    for (block, horizon), part in r_draw.groupby(["block", "horizon"], sort=False):
        p = paired_summary[(paired_summary["block"] == block) &
                           (paired_summary["horizon"] == horizon)]
        rows.append({
            "block": block, "horizon": int(horizon), "baseline": "matched_random_top10",
            "dates": int(r[r["block"].eq(block) & r["horizon"].eq(horizon)]["formation_date"].nunique()),
            "mean_relative_return_bp": float(part["mean_relative"].mean() * 10000),
            "mean_forward_log_return_bp": float(part["mean_raw"].mean() * 10000),
            "outcome_coverage_pct": float(part["valid"].sum() / part["selected"].sum() * 100)
                if part["selected"].sum() else float("nan"),
            "mean_valid_names": float(
                r[(r["block"] == block) & (r["horizon"] == horizon)]["valid_outcome_count"].mean()
            ),
            "rs_minus_random_relative_bp": float(p.iloc[0]["rs_minus_random_relative_bp"]) if len(p) else float("nan"),
            "rs_minus_random_raw_bp": float(p.iloc[0]["rs_minus_random_raw_bp"]) if len(p) else float("nan"),
            "random_draw_p05_relative_bp": float(part["mean_relative"].quantile(0.05) * 10000),
            "random_draw_median_relative_bp": float(part["mean_relative"].median() * 10000),
            "random_draw_p95_relative_bp": float(part["mean_relative"].quantile(0.95) * 10000),
        })

    result = pd.DataFrame(rows)
    for col in ("rs_minus_random_relative_bp", "rs_minus_random_raw_bp",
                "random_draw_p05_relative_bp", "random_draw_median_relative_bp",
                "random_draw_p95_relative_bp"):
        if col not in result:
            result[col] = float("nan")
    return result.sort_values(["block", "horizon", "baseline"]).reset_index(drop=True)


def render_baseline_review(summary: pd.DataFrame) -> str:
    """Render a compact Markdown report from the descriptive summary."""
    columns = [
        "block", "horizon", "baseline", "dates",
        "mean_relative_return_bp", "mean_forward_log_return_bp",
        "outcome_coverage_pct", "rs_minus_random_relative_bp",
        "random_draw_p05_relative_bp", "random_draw_median_relative_bp",
        "random_draw_p95_relative_bp",
    ]
    view = summary[columns].copy()
    for col in view.columns:
        if col not in {"block", "baseline"}:
            view[col] = view[col].map(lambda x: "" if pd.isna(x) else f"{x:.2f}")
    headers = list(view.columns)
    lines = [
        "# Level 1 Stage 3 — Baseline Review",
        "",
        "Generated from local Stage 3 Parquet artifacts. Returns are arithmetic means of date-level cross-sectional portfolio-label summaries, expressed in basis points. Coverage is valid outcomes divided by selected names.",
        "",
        "The random-draw percentiles describe the 250 reproducible date-wise draw sequences. They are not confidence intervals and are not independent market histories. All results are descriptive: no significance tests are performed because forward outcomes overlap.",
        "",
        "The final_lockbox rows are reported separately and must not be used to tune features, models, or thresholds.",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    lines.append("")
    return "\n".join(lines)
