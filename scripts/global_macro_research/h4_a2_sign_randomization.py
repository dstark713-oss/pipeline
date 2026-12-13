from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .h4_autocorrelation_ljung_box import (
    DEFAULT_DB,
    INSTRUMENT_ID,
    LAGS,
    load_cny_returns,
    segmented_ljung_box,
    holm_adjust,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h4_a2_ljung_box"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h4_a2_sign_randomization_report.md"
DEFAULT_REPETITIONS = 9_999
DEFAULT_SEED = 29


def segmented_q_statistic(
    returns: np.ndarray, segments: np.ndarray, max_lag: int
) -> float:
    """Sum segment Ljung-Box Q statistics; do not create cross-boundary pairs."""
    x = np.asarray(returns, dtype=float)
    s = np.asarray(segments)
    if x.ndim != 1 or s.ndim != 1 or len(x) != len(s):
        raise ValueError("returns and segments must be aligned one-dimensional arrays")
    valid = np.isfinite(x)
    x, s = x[valid], s[valid]
    total = 0.0
    used = 0
    for segment_id in np.unique(s):
        values = x[s == segment_id]
        if len(values) <= max_lag:
            continue
        n = len(values)
        z = values - values.mean()
        denom = float(np.dot(z, z))
        if denom <= 0:
            used += 1
            continue
        q = 0.0
        for lag in range(1, max_lag + 1):
            rho = float(np.dot(z[lag:], z[:-lag]) / denom)
            q += rho * rho / (n - lag)
        total += n * (n + 2.0) * q
        used += 1
    if used == 0:
        raise ValueError(f"No continuity segment has more than {max_lag} returns")
    return float(total)


def sign_randomization_test(
    returns: np.ndarray,
    segments: np.ndarray,
    max_lag: int,
    repetitions: int = DEFAULT_REPETITIONS,
    seed: int = DEFAULT_SEED,
) -> dict[str, float | int]:
    """Conditional sign-permutation test preserving magnitudes and segment sign counts.

    Within each continuity segment, observed signs are permuted across the fixed
    absolute-return path. This preserves each segment's positive/negative/zero
    sign counts, exact magnitudes, dates, missingness and volatility clustering.
    The null requires signs to be exchangeable across dates within each segment,
    conditional on the magnitude path and segment sign counts; it is not
    assumption-free.
    """
    if repetitions < 99:
        raise ValueError("Use at least 99 repetitions; the frozen run uses 9,999")
    x = np.asarray(returns, dtype=float)
    s = np.asarray(segments)
    if x.ndim != 1 or s.ndim != 1 or len(x) != len(s):
        raise ValueError("returns and segments must be aligned one-dimensional arrays")
    valid = np.isfinite(x)
    observed = segmented_q_statistic(x, s, max_lag)
    rng = np.random.default_rng(seed)
    null_q = np.empty(repetitions, dtype=float)
    positions = np.flatnonzero(valid)
    segment_positions = [
        positions[s[positions] == segment_id] for segment_id in np.unique(s[valid])
    ]
    for i in range(repetitions):
        randomized = np.full(x.shape, np.nan, dtype=float)
        for pos in segment_positions:
            shuffled_signs = rng.permutation(np.sign(x[pos]))
            randomized[pos] = np.abs(x[pos]) * shuffled_signs
        null_q[i] = segmented_q_statistic(randomized, s, max_lag)
    exceedances = int(np.count_nonzero(null_q >= observed))
    p_value = (exceedances + 1.0) / (repetitions + 1.0)
    return {
        "max_lag": int(max_lag),
        "observed_q": observed,
        "null_q95": float(np.quantile(null_q, 0.95)),
        "null_q99": float(np.quantile(null_q, 0.99)),
        "p_value": float(p_value),
        "exceedances": exceedances,
        "repetitions": int(repetitions),
        "seed": int(seed),
        "n_returns": int(valid.sum()),
        "n_segments": int(sum(len(pos) > max_lag for pos in segment_positions)),
    }


def run(
    db_path: Path = DEFAULT_DB,
    output_dir: Path = DEFAULT_OUT,
    report_path: Path = DEFAULT_REPORT,
    repetitions: int = DEFAULT_REPETITIONS,
    seed: int = DEFAULT_SEED,
):
    metadata, dates, returns, segments = load_cny_returns(db_path)
    results = [
        sign_randomization_test(returns, segments, lag, repetitions, seed + lag)
        for lag in LAGS
    ]
    adjusted = holm_adjust([row["p_value"] for row in results])
    for row, p_adj in zip(results, adjusted):
        row["holm_p_value"] = float(p_adj)

    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "processing_version": metadata.get("processing_version"),
        "instrument": INSTRUMENT_ID,
        "method": "conditional within-segment sign permutation",
        "null_assumption": "sign assignments exchangeable across dates within each segment conditional on magnitudes and segment sign counts",
        "repetitions": repetitions,
        "base_seed": seed,
        "results": results,
    }
    (output_dir / "sign_randomization.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# H4-A2 — CNY/RUB Ljung–Box conditional sign-randomization check",
        "",
        f"- Processing version: {metadata.get('processing_version')}",
        f"- Instrument: {INSTRUMENT_ID}",
        f"- Return observations: {int(np.isfinite(returns).sum())}",
        f"- Date range: {str(dates[np.isfinite(returns)][0])} to {str(dates[np.isfinite(returns)][-1])}",
        f"- Monte Carlo repetitions per lag: {repetitions}",
        f"- Base seed: {seed}; per-lag seed = base seed + lag",
        "- Statistic: sum of within-continuity-segment Ljung–Box Q statistics.",
        "- Null generation: within each continuity segment, permute the observed signs across the fixed absolute-return path.",
        "- This preserves segment-level positive/negative/zero sign counts, the complete observed magnitude path (including volatility clustering), dates, missing positions and continuity breaks.",
        "- Validity requires signs to be exchangeable across dates within each segment, conditional on the magnitude path and segment sign counts; this is a sensitivity test, not an assumption-free bootstrap.",
        "- Holm correction across the fixed Q(5), Q(10), Q(20) family.",
        "",
        "## Conditional randomization results",
        "",
        "| Test | N returns | Segments | Observed Q | Null Q 95% | Null Q 99% | Exceedances | p-value | Holm p-value |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in results:
        lines.append(
            f"| Q({row['max_lag']}) | {row['n_returns']} | {row['n_segments']} | "
            f"{row['observed_q']:.6g} | {row['null_q95']:.6g} | {row['null_q99']:.6g} | "
            f"{row['exceedances']} | {row['p_value']:.6g} | {row['holm_p_value']:.6g} |"
        )
    lines += [
        "",
        "## Interpretation and limitations",
        "",
        "This test asks whether the observed signed-return autocorrelation statistic is unusually large relative to permutations of the observed signs within each continuity segment. It conditions on the exact absolute-return path and segment-level sign counts, retaining volatility clustering and unconditional sign imbalance while removing chronological sign ordering.",
        "",
        "The randomization null is stronger and different from the generic null of zero autocorrelation: it assumes sign assignments are exchangeable across dates within each segment, conditional on observed magnitudes and segment sign counts. Chronological sign-magnitude dependence or other sign non-exchangeability can affect validity. Read this alongside the asymptotic segmented Ljung–Box result; do not silently substitute one null for the other.",
        "",
        "An ordinary moving-block bootstrap of the observed signed returns would retain much of the serial dependence being tested and is not an appropriate null generator for this question. This conditional sign-randomization check is used instead.",
        "",
        "A surviving result remains a diagnostic of serial structure, not proof of predictive OOS value or a tradable edge. No predictive model is trained here.",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"results": results, "report": str(report_path), "repetitions": repetitions}


def main():
    parser = argparse.ArgumentParser(
        description="H4-A2 conditional sign-randomization check for CNY/RUB Ljung-Box statistics"
    )
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--repetitions", type=int, default=DEFAULT_REPETITIONS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    result = run(args.input_db, args.output_dir, args.report, args.repetitions, args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
