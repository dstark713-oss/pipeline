from __future__ import annotations

import argparse
from pathlib import Path
import math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data/gm_dataset/stage2_batch5/p5"
DEFAULT_REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_p5_diagnostics.md"
PAIR_ID = "NASDAQ100_SP500"
EXPECTED_PAIRS = {
    "NASDAQ100_SP500", "BTC_ETH", "BRENT_COPPER", "IMOEX_BRENT",
    "IMOEX_CNYRUB", "IMOEX_RGBI", "CNYRUB_RGBI",
}
EXPECTED_SHIFTS = 9999


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 3:
        return float("nan")
    xc = x - x.mean()
    denom = float(np.dot(xc, xc))
    if denom <= 1e-15:
        return float("nan")
    return float(np.dot(xc, y - y.mean()) / denom)


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    out: dict[str, float] = {}
    running = 0.0
    m = len(ordered)
    for rank, (key, p_value) in enumerate(ordered):
        running = max(running, (m - rank) * float(p_value))
        out[key] = min(1.0, running)
    return out


def _safe_corr(x: pd.Series, y: pd.Series, method: str = "pearson") -> float:
    pair = pd.concat([x, y], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    if len(pair) < 3 or pair.iloc[:, 0].nunique() < 2 or pair.iloc[:, 1].nunique() < 2:
        return float("nan")
    return float(pair.iloc[:, 0].corr(pair.iloc[:, 1], method=method))


def _fmt(value: object, digits: int = 6) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(v):
        return "n/a"
    return f"{v:.{digits}f}"


def _describe_slice(frame: pd.DataFrame, label: str) -> dict:
    x = frame["feature_fisher_z"].astype(float)
    y = frame["target_fisher_z"].astype(float)
    return {
        "period": label,
        "n": int(len(frame)),
        "first_target_end": str(frame.iloc[0]["target_end"]),
        "last_target_end": str(frame.iloc[-1]["target_end"]),
        "beta": ols_slope(x.to_numpy(), y.to_numpy()),
        "pearson": _safe_corr(x, y, "pearson"),
        "spearman": _safe_corr(x, y, "spearman"),
        "feature_mean": float(x.mean()),
        "target_mean": float(y.mean()),
    }


def diagnose(input_dir: Path) -> tuple[str, dict]:
    summary_path = input_dir / "pair_summary.csv"
    blocks_path = input_dir / "pair_blocks.csv"
    null_path = input_dir / "circular_shift_null.csv"
    for path in (summary_path, blocks_path, null_path):
        if not path.exists():
            raise FileNotFoundError(f"Required P5 artifact not found: {path}")

    summary = pd.read_csv(summary_path)
    blocks_all = pd.read_csv(blocks_path)
    null_all = pd.read_csv(null_path)

    required_summary = {"pair_id", "pair_verdict", "observed_beta", "shift_p_raw", "shift_p_holm", "block_n"}
    required_blocks = {"pair_id", "segment_id", "block_no", "target_end", "feature_fisher_z", "target_fisher_z", "feature_corr_60", "target_corr_h20"}
    required_null = {"pair_id", "replication", "slope", "valid_block_n", "segment_offsets"}
    for label, frame, required in (
        ("pair_summary.csv", summary, required_summary),
        ("pair_blocks.csv", blocks_all, required_blocks),
        ("circular_shift_null.csv", null_all, required_null),
    ):
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{label} is missing required columns: {missing}")

    found_pairs = set(summary["pair_id"].astype(str))
    if found_pairs != EXPECTED_PAIRS:
        raise ValueError(f"Frozen seven-pair family mismatch. Found={sorted(found_pairs)}")

    survivors = summary.loc[summary["pair_verdict"] == "SURVIVED", "pair_id"].astype(str).tolist()
    if survivors != [PAIR_ID]:
        raise ValueError(f"Expected the reported sole survivor {PAIR_ID}; found {survivors}")

    blocks = blocks_all.loc[blocks_all["pair_id"] == PAIR_ID].copy()
    null = null_all.loc[null_all["pair_id"] == PAIR_ID].copy()
    if blocks.empty:
        raise ValueError(f"No block-level observations found for {PAIR_ID}.")

    blocks["target_end"] = pd.to_datetime(blocks["target_end"], errors="raise")
    blocks = blocks.sort_values(["target_end", "segment_id", "block_no"]).reset_index(drop=True)
    for col in ("feature_fisher_z", "target_fisher_z", "feature_corr_60", "target_corr_h20"):
        blocks[col] = pd.to_numeric(blocks[col], errors="coerce")
    null["replication"] = pd.to_numeric(null["replication"], errors="coerce")
    null["slope"] = pd.to_numeric(null["slope"], errors="coerce")
    null["valid_block_n"] = pd.to_numeric(null["valid_block_n"], errors="coerce")

    row = summary.loc[summary["pair_id"] == PAIR_ID].iloc[0]
    x = blocks["feature_fisher_z"].to_numpy(dtype=float)
    y = blocks["target_fisher_z"].to_numpy(dtype=float)
    beta = ols_slope(x, y)
    beta_reported = float(row["observed_beta"])
    beta_delta = beta - beta_reported

    finite_null = null.loc[np.isfinite(null["slope"])].copy()
    reps = int(len(null))
    unique_reps = int(null["replication"].nunique())
    expected_rep_ids = set(range(1, EXPECTED_SHIFTS + 1))
    actual_rep_ids = set(null["replication"].dropna().astype(int).tolist())
    missing_rep_ids = len(expected_rep_ids - actual_rep_ids)
    duplicate_rep_rows = int(null["replication"].duplicated().sum())
    null_beta = finite_null["slope"].to_numpy(dtype=float)
    p_recomputed = float((1 + np.count_nonzero(null_beta >= beta)) / (1 + EXPECTED_SHIFTS)) if len(null_beta) == EXPECTED_SHIFTS else float("nan")
    p_reported = float(row["shift_p_raw"])
    null_q = np.quantile(null_beta, [0.01, 0.05, 0.50, 0.95, 0.99]) if len(null_beta) else np.full(5, np.nan)

    p_values = {}
    for _, item in summary.iterrows():
        p = pd.to_numeric(pd.Series([item["shift_p_raw"]]), errors="coerce").iloc[0]
        p_values[str(item["pair_id"])] = float(p) if np.isfinite(p) else 1.0
    holm = holm_adjust(p_values)
    holm_recomputed = holm[PAIR_ID]
    holm_reported = float(row["shift_p_holm"])

    # Descriptive chronology only. No subgroup p-values or new verdicts.
    n = len(blocks)
    halves = [
        _describe_slice(blocks.iloc[: n // 2], "first chronological half"),
        _describe_slice(blocks.iloc[n // 2 :], "second chronological half"),
    ]
    thirds = []
    for i, index_chunk in enumerate(np.array_split(np.arange(n), 3)):
        if len(index_chunk):
            start_idx = int(index_chunk[0])
            stop_idx = int(index_chunk[-1]) + 1
            thirds.append(
                _describe_slice(
                    blocks.iloc[start_idx:stop_idx],
                    f"chronological third {i + 1}",
                )
            )

    loo = []
    for idx in range(n):
        keep = np.ones(n, dtype=bool)
        keep[idx] = False
        loo_beta = ols_slope(x[keep], y[keep])
        loo.append((idx, loo_beta, abs(loo_beta - beta) if np.isfinite(loo_beta) else float("nan")))
    loo_frame = pd.DataFrame(loo, columns=["index", "beta_without_block", "absolute_beta_change"])
    worst = loo_frame.sort_values("absolute_beta_change", ascending=False).iloc[0]
    loo_betas = loo_frame["beta_without_block"].to_numpy(dtype=float)

    leverage_x = x - np.mean(x)
    sxx = float(np.dot(leverage_x, leverage_x))
    leverage = (1.0 / n) + (leverage_x ** 2 / sxx) if sxx > 0 else np.full(n, np.nan)
    residual = y - (float(np.mean(y)) + beta * leverage_x)
    fitted = float(np.mean(y)) + beta * leverage_x
    sst = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - float(np.sum(residual ** 2)) / sst if sst > 1e-15 else float("nan")
    max_lev_idx = int(np.nanargmax(leverage)) if np.isfinite(leverage).any() else 0
    max_resid_idx = int(np.nanargmax(np.abs(residual))) if np.isfinite(residual).any() else 0

    # Offset records are checked for presence and basic parseability, not re-simulated.
    offset_strings = null["segment_offsets"].fillna("").astype(str)
    offset_nonempty_n = int(offset_strings.str.len().gt(0).sum())
    malformed_offsets = 0
    parsed_offsets = []
    for value in offset_strings:
        if not value:
            malformed_offsets += 1
            continue
        for token in value.split(";"):
            try:
                seg, shift = token.split(":", 1)
                parsed_offsets.append((int(seg), int(shift)))
                if int(shift) < 80:
                    malformed_offsets += 1
            except (ValueError, TypeError):
                malformed_offsets += 1

    checks = {
        "observed_slope_reproduces_report": abs(beta_delta) <= 1e-10,
        "all_9999_null_rows_present": reps == EXPECTED_SHIFTS,
        "all_9999_replication_ids_unique_and_complete": unique_reps == EXPECTED_SHIFTS and missing_rep_ids == 0 and duplicate_rep_rows == 0,
        "all_null_slopes_finite": len(finite_null) == EXPECTED_SHIFTS,
        "raw_p_value_reproduces_report": np.isfinite(p_recomputed) and abs(p_recomputed - p_reported) <= 1e-12,
        "holm_p_value_reproduces_report": abs(holm_recomputed - holm_reported) <= 1e-12,
        "shift_offsets_present_and_parseable": offset_nonempty_n == EXPECTED_SHIFTS and malformed_offsets == 0,
    }

    lines = [
        "# P5 diagnostic audit — NASDAQ100 / S&P500", "",
        "**Purpose:** inspect the already-declared P5 survivor. This is diagnostic only: it does not change the frozen hypothesis, pair family, 60/20 construction, circular-shift null, p-values, or verdict rules.", "",
        "## 1. Reproduction checks", "",
    ]
    lines.extend(f"- {'PASS' if ok else 'FAIL'}: {name.replace('_', ' ')}" for name, ok in checks.items())
    lines += [
        "",
        f"- Blocks in CSV: {n}; reported blocks: {int(row['block_n'])}.",
        f"- Recomputed observed slope: {_fmt(beta, 12)}; report: {_fmt(beta_reported, 12)}; delta: {_fmt(beta_delta, 3)}.",
        f"- Null rows: {reps}; unique replication IDs: {unique_reps}; finite null slopes: {len(finite_null)}.",
        f"- Recomputed raw p: {_fmt(p_recomputed, 6)}; report: {_fmt(p_reported, 6)}.",
        f"- Recomputed Holm p across fixed seven-pair family: {_fmt(holm_recomputed, 6)}; report: {_fmt(holm_reported, 6)}.",
        f"- Offset records with non-empty values: {offset_nonempty_n}; parsed segment-offset tokens: {len(parsed_offsets)}; malformed/minimum-shift violations: {malformed_offsets}.",
        "",
        "## 2. Null distribution", "",
        f"- Mean: {_fmt(np.mean(null_beta) if len(null_beta) else np.nan)}",
        f"- SD: {_fmt(np.std(null_beta, ddof=1) if len(null_beta) > 1 else np.nan)}",
        f"- Quantiles 1/5/50/95/99%: {_fmt(null_q[0])} / {_fmt(null_q[1])} / {_fmt(null_q[2])} / {_fmt(null_q[3])} / {_fmt(null_q[4])}",
        f"- Observed slope minus null mean: {_fmt(beta - np.mean(null_beta) if len(null_beta) else np.nan)}",
        f"- Null valid-block count min/median/max: {_fmt(finite_null['valid_block_n'].min(), 1)} / {_fmt(finite_null['valid_block_n'].median(), 1)} / {_fmt(finite_null['valid_block_n'].max(), 1)}",
        "",
        "## 3. Observed block relationship", "",
        f"- Pearson(feature z, target z): {_fmt(_safe_corr(blocks['feature_fisher_z'], blocks['target_fisher_z'], 'pearson'))}",
        f"- Spearman(feature z, target z): {_fmt(_safe_corr(blocks['feature_fisher_z'], blocks['target_fisher_z'], 'spearman'))}",
        f"- OLS R-squared (descriptive): {_fmt(r2)}",
        f"- Feature Fisher-z range: {_fmt(blocks['feature_fisher_z'].min())} to {_fmt(blocks['feature_fisher_z'].max())}",
        f"- Target Fisher-z range: {_fmt(blocks['target_fisher_z'].min())} to {_fmt(blocks['target_fisher_z'].max())}",
        f"- Raw feature correlation range: {_fmt(blocks['feature_corr_60'].min())} to {_fmt(blocks['feature_corr_60'].max())}",
        f"- Raw target correlation range: {_fmt(blocks['target_corr_h20'].min())} to {_fmt(blocks['target_corr_h20'].max())}",
        "",
        "## 4. Chronological stability (descriptive only)", "",
        "These slices are not new hypothesis tests. No slice-specific p-values are calculated and they do not alter the P5 verdict.",
        "",
        "| Slice | N | Target-end range | Beta | Pearson | Spearman |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for item in halves + thirds:
        lines.append(
            f"| {item['period']} | {item['n']} | {item['first_target_end']} to {item['last_target_end']} "
            f"| {_fmt(item['beta'])} | {_fmt(item['pearson'])} | {_fmt(item['spearman'])} |"
        )
    lines += [
        "",
        "## 5. Single-block influence", "",
        f"- Leave-one-block-out beta range: {_fmt(np.nanmin(loo_betas))} to {_fmt(np.nanmax(loo_betas))}.",
        f"- Leave-one-block-out slopes remaining positive: {int(np.sum(loo_betas > 0))}/{len(loo_betas)}.",
        f"- Largest absolute leave-one-out beta change: {_fmt(worst['absolute_beta_change'])}.",
        f"- Block with largest leave-one-out influence: target_end={blocks.iloc[int(worst['index'])]['target_end'].date()}, segment={blocks.iloc[int(worst['index'])]['segment_id']}, block_no={blocks.iloc[int(worst['index'])]['block_no']}.",
        f"- Highest leverage block: target_end={blocks.iloc[max_lev_idx]['target_end'].date()}, leverage={_fmt(leverage[max_lev_idx])}.",
        f"- Largest absolute residual block: target_end={blocks.iloc[max_resid_idx]['target_end'].date()}, residual={_fmt(residual[max_resid_idx])}.",
        "",
        "## 6. Interpretation guardrails", "",
        "- This report checks internal consistency and describes concentration/influence; it does not create a new confirmatory family.",
        "- Chronological halves/thirds and leave-one-block-out results are diagnostics, not independent OOS tests. They must not be used to retune windows, pairs, or the null.",
        "- A clean diagnostic supports confidence in the reported calculation, not causality, economic value, tradability, or future stability.",
        "- Offset records are syntax-checked only. The script does not independently reconstruct the original SQLite intervals or re-run 9,999 shifts.",
        "",
        "## 7. Overall diagnostic status", "",
        f"**{'PASS' if all(checks.values()) else 'REVIEW_REQUIRED'}** — {'all reproducibility checks matched' if all(checks.values()) else 'one or more checks did not reproduce; inspect section 1 before interpreting stability diagnostics'}.",
        "",
    ]
    details = {
        "checks": checks,
        "observed_beta": beta,
        "reported_beta": beta_reported,
        "raw_p_recomputed": p_recomputed,
        "holm_p_recomputed": holm_recomputed,
        "null_rows": reps,
        "finite_null_rows": len(finite_null),
        "block_n": n,
        "halves": halves,
        "thirds": thirds,
        "leave_one_out_beta_min": float(np.nanmin(loo_betas)),
        "leave_one_out_beta_max": float(np.nanmax(loo_betas)),
        "max_influence_target_end": str(blocks.iloc[int(worst["index"])]["target_end"].date()),
    }
    return "\n".join(lines), details


def main() -> None:
    parser = argparse.ArgumentParser(description="P5 post-run diagnostics for the frozen NASDAQ100/S&P500 survivor")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    report, details = diagnose(args.input_dir)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nDiagnostic report saved: {args.report}")
    if not all(details["checks"].values()):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
