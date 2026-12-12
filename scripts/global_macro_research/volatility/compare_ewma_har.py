from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = ROOT / "data" / "gm_dataset" / "h3_b_volatility" / "oos_predictions.csv"
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h3_b_volatility" / "ewma_har_direct_comparison.csv"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h3_b_ewma_har_comparison.md"
EPSILON = 1e-12
BLOCK_DATES = 40
BOOTSTRAP_REPETITIONS = 9999
SEED = 120612


def _qlike(actual: np.ndarray, forecast: np.ndarray) -> np.ndarray:
    y = np.maximum(np.asarray(actual, dtype=float), 0.0)
    f = np.maximum(np.asarray(forecast, dtype=float), EPSILON)
    ratio = np.maximum(y / f, EPSILON)
    return ratio - np.log(ratio) - 1.0


def _holm(p_values: list[float]) -> list[float]:
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted = np.empty(len(p), dtype=float)
    running = 0.0
    m = len(p)
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def _paired_rows(predictions: pd.DataFrame, horizon: int, wf_scheme: str) -> pd.DataFrame:
    subset = predictions.loc[
        predictions.horizon.eq(horizon) & predictions.wf_scheme.eq(wf_scheme)
    ].copy()
    required = {
        "decision_date", "instrument_id", "model", "actual_rv",
        "forecast_rv", "forecast_status",
    }
    missing = required - set(subset.columns)
    if missing:
        raise ValueError(f"OOS predictions missing required columns: {sorted(missing)}")

    def model_frame(name: str, suffix: str) -> pd.DataFrame:
        frame = subset.loc[subset.model.eq(name)].copy()
        frame = frame.loc[
            frame.forecast_status.eq("OK")
            & np.isfinite(frame.actual_rv.astype(float))
            & np.isfinite(frame.forecast_rv.astype(float))
            & frame.forecast_rv.astype(float).gt(0)
        ]
        return frame[["decision_date", "instrument_id", "actual_rv", "forecast_rv"]].rename(
            columns={"actual_rv": f"actual_{suffix}", "forecast_rv": f"forecast_{suffix}"}
        )

    ewma = model_frame("EWMA_0_94", "ewma")
    har = model_frame("HAR_RV", "har")
    paired = ewma.merge(
        har, on=["decision_date", "instrument_id"], how="inner", validate="one_to_one"
    )
    if paired.empty:
        raise ValueError(f"No matched EWMA/HAR OOS forecasts for H{horizon} {wf_scheme}")
    actual_a = paired.actual_ewma.to_numpy(float)
    actual_b = paired.actual_har.to_numpy(float)
    if not np.allclose(actual_a, actual_b, rtol=1e-10, atol=1e-14):
        raise ValueError("EWMA and HAR paired rows disagree on realized target")
    paired["actual_rv"] = actual_a
    paired["loss_ewma"] = _qlike(actual_a, paired.forecast_ewma.to_numpy(float))
    paired["loss_har"] = _qlike(actual_a, paired.forecast_har.to_numpy(float))
    paired["loss_delta_ewma_minus_har"] = paired.loss_ewma - paired.loss_har
    paired["decision_date"] = pd.to_datetime(paired.decision_date)
    return paired.sort_values(["decision_date", "instrument_id"]).reset_index(drop=True)


def _moving_block_test(
    paired: pd.DataFrame, repetitions: int = BOOTSTRAP_REPETITIONS,
    seed: int = SEED, block_dates: int = BLOCK_DATES,
) -> dict:
    if repetitions < 99:
        raise ValueError("Use at least 99 bootstrap repetitions; default is 9,999.")
    date_stats = paired.groupby("decision_date", sort=True).agg(
        delta_sum=("loss_delta_ewma_minus_har", "sum"),
        row_count=("loss_delta_ewma_minus_har", "size"),
    )
    n_dates = len(date_stats)
    if n_dates < 2 * block_dates:
        raise ValueError(f"Need at least {2 * block_dates} unique dates; got {n_dates}")
    sums = date_stats.delta_sum.to_numpy(float)
    counts = date_stats.row_count.to_numpy(float)
    observed = float(sums.sum() / counts.sum())
    rng = np.random.default_rng(seed)
    block_count = int(np.ceil(n_dates / block_dates))
    offsets = np.arange(block_dates)
    boot = np.empty(repetitions, dtype=float)
    chunk_size = 250
    for start in range(0, repetitions, chunk_size):
        stop = min(start + chunk_size, repetitions)
        starts = rng.integers(0, n_dates, size=(stop - start, block_count))
        sampled = (starts[:, :, None] + offsets[None, None, :]) % n_dates
        sampled = sampled.reshape(stop - start, -1)[:, :n_dates]
        denominator = counts[sampled].sum(axis=1)
        boot[start:stop] = sums[sampled].sum(axis=1) / denominator
    ci_low, ci_high = np.quantile(boot, [0.025, 0.975])
    centered_null = boot - observed
    p_value = min(
        1.0,
        (np.count_nonzero(np.abs(centered_null) >= abs(observed)) + 1)
        / (repetitions + 1),
    )
    return {
        "n_matched_rows": int(len(paired)),
        "n_unique_dates": int(n_dates),
        "delta_qlike_ewma_minus_har": observed,
        "ci95_low": float(ci_low),
        "ci95_high": float(ci_high),
        "p_value_two_sided": float(p_value),
        "bootstrap_repetitions": int(repetitions),
        "block_dates": int(block_dates),
    }


def compare_predictions(
    predictions: pd.DataFrame, repetitions: int = BOOTSTRAP_REPETITIONS,
    seed: int = SEED,
) -> pd.DataFrame:
    rows = []
    for wf_scheme in ("expanding", "rolling_5y"):
        for horizon in (5, 20):
            paired = _paired_rows(predictions, horizon, wf_scheme)
            result = _moving_block_test(
                paired, repetitions=repetitions,
                seed=seed + horizon + (100 if wf_scheme == "rolling_5y" else 0),
            )
            result.update({
                "horizon": horizon,
                "wf_scheme": wf_scheme,
                "ewma_qlike_matched": float(paired.loss_ewma.mean()),
                "har_qlike_matched": float(paired.loss_har.mean()),
                "winner_by_point_estimate": (
                    "EWMA" if result["delta_qlike_ewma_minus_har"] < 0 else "HAR"
                ),
            })
            rows.append(result)
    result_frame = pd.DataFrame(rows)
    primary = result_frame.wf_scheme.eq("expanding")
    adjusted = _holm(result_frame.loc[primary, "p_value_two_sided"].tolist())
    result_frame["holm_p_primary_two_horizons"] = np.nan
    result_frame.loc[primary, "holm_p_primary_two_horizons"] = adjusted
    return result_frame


def build_report(results: pd.DataFrame, input_path: Path, repetitions: int) -> str:
    primary = results.loc[results.wf_scheme.eq("expanding")].sort_values("horizon")
    robust = results.loc[results.wf_scheme.eq("rolling_5y")].sort_values("horizon")
    lines = [
        "# H3-B: Direct EWMA vs HAR-RV comparison",
        "",
        "This report is generated locally from the frozen OOS forecast artifact.",
        "",
        "## Protocol",
        "",
        "- Uses the frozen H3-B OOS prediction file; does not refit either model or rerun the full walk-forward.",
        "- Paired rows require same decision date, instrument and realized target, with both forecasts valid.",
        "- Primary: monthly expanding WF, row-weighted QLIKE over matched instrument/date rows.",
        "- Confirmatory family: two two-sided tests, H5 and H20; Holm correction across these two p-values.",
        "- Robustness: rolling-5Y WF, reported separately and not used to select the primary winner.",
        f"- Circular moving-block bootstrap: {repetitions:,} replications, contiguous blocks of {BLOCK_DATES} unique decision dates; resampling is date-clustered and row-count weighted.",
        "- Delta is QLIKE(EWMA) minus QLIKE(HAR): negative favors EWMA; positive favors HAR.",
        "- No lambda tuning, feature changes, horizon selection or asset-specific model changes.",
        "",
        f"Input: {input_path}",
        "",
        "## Primary expanding-window results",
        "",
        "| H | matched rows | dates | EWMA QLIKE | HAR QLIKE | delta EWMA-HAR | 95% CI | p | Holm p | Point winner |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for _, r in primary.iterrows():
        lines.append(
            f"| H{int(r.horizon)} | {int(r.n_matched_rows)} | {int(r.n_unique_dates)} | "
            f"{r.ewma_qlike_matched:.6f} | {r.har_qlike_matched:.6f} | "
            f"{r.delta_qlike_ewma_minus_har:+.6f} | "
            f"[{r.ci95_low:+.6f}, {r.ci95_high:+.6f}] | "
            f"{r.p_value_two_sided:.6f} | {r.holm_p_primary_two_horizons:.6f} | "
            f"{r.winner_by_point_estimate} |"
        )
    lines += [
        "",
        "## Rolling-5Y robustness",
        "",
        "| H | matched rows | dates | EWMA QLIKE | HAR QLIKE | delta EWMA-HAR | 95% CI | p (uncorrected) | Point winner |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for _, r in robust.iterrows():
        lines.append(
            f"| H{int(r.horizon)} | {int(r.n_matched_rows)} | {int(r.n_unique_dates)} | "
            f"{r.ewma_qlike_matched:.6f} | {r.har_qlike_matched:.6f} | "
            f"{r.delta_qlike_ewma_minus_har:+.6f} | "
            f"[{r.ci95_low:+.6f}, {r.ci95_high:+.6f}] | "
            f"{r.p_value_two_sided:.6f} | {r.winner_by_point_estimate} |"
        )
    lines += [
        "",
        "## Decision rule",
        "",
        "- EWMA supported at a horizon only if delta<0, the primary 95% block-bootstrap interval is entirely below zero, and Holm-adjusted p<0.05.",
        "- HAR supported under the symmetric rule (delta>0, interval entirely above zero, Holm p<0.05).",
        "- Otherwise the direct comparison is inconclusive at that horizon.",
        "- Rolling-5Y consistency is robustness evidence, not a second opportunity to select the winner.",
        "",
        "## Limitations",
        "",
        "- This is forecast-loss comparison, not portfolio return, risk-adjusted performance or Risk Module survival.",
        "- The daily close-to-close cumulative squared-return proxy is not intraday realized volatility.",
        "- Brent, Gold and Copper remain under VENDOR_CONTINUOUS_ASSUMPTION.",
        "- The comparison is conditional on the original H3-B OOS design and its forecast coverage.",
        "",
    ]
    return "\n".join(lines)


def run(input_path: Path = DEFAULT_INPUT, output_path: Path = DEFAULT_OUTPUT,
        report_path: Path = DEFAULT_REPORT, repetitions: int = BOOTSTRAP_REPETITIONS) -> pd.DataFrame:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Frozen H3-B OOS predictions not found at {input_path}. "
            "Run H3-B once first; this comparison does not regenerate forecasts."
        )
    predictions = pd.read_csv(input_path, parse_dates=["decision_date"])
    results = compare_predictions(predictions, repetitions=repetitions)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_path, index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(build_report(results, input_path, repetitions), encoding="utf-8")
    print(f"Saved direct comparison: {output_path}")
    print(f"Saved report: {report_path}")
    print(results.to_string(index=False))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Paired EWMA vs HAR-RV H3-B OOS comparison.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    run(args.input, args.output, args.report, args.bootstrap_repetitions)


if __name__ == "__main__":
    main()
