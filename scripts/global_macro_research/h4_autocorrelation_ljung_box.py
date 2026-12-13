from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

import numpy as np
from scipy.stats import chi2

from .volatility.data import DEFAULT_DB, PROCESSING_VERSION

ROOT = Path(__file__).resolve().parents[2]
INSTRUMENT_ID = "CNYRUB_TOM"
LAGS = (5, 10, 20)
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h4_a2_ljung_box"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h4_a2_ljung_box_report.md"


def _ljung_box_one_segment(values: np.ndarray, max_lag: int) -> tuple[float, int, int]:
    """Classical Ljung-Box Q for one uninterrupted, demeaned return segment."""
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    m = min(int(max_lag), n - 1)
    if n <= max_lag:
        raise ValueError(f"Need more than {max_lag} observations; got {n}")
    z = x - x.mean()
    denom = float(np.dot(z, z))
    if denom <= 0:
        return 0.0, m, n
    rho = []
    for lag in range(1, m + 1):
        rho.append(float(np.dot(z[lag:], z[:-lag]) / denom))
    q = n * (n + 2.0) * sum(r * r / (n - lag) for lag, r in enumerate(rho, start=1))
    return float(q), m, n


def segmented_ljung_box(
    returns: np.ndarray, segments: np.ndarray, max_lag: int
) -> dict[str, float | int]:
    """Sum independent segment Q statistics without creating artificial boundary pairs."""
    x = np.asarray(returns, dtype=float)
    s = np.asarray(segments)
    if x.ndim != 1 or s.ndim != 1 or len(x) != len(s):
        raise ValueError("returns and segments must be aligned one-dimensional arrays")
    valid = np.isfinite(x)
    x, s = x[valid], s[valid]
    q_total, df_total, n_total, n_segments = 0.0, 0, 0, 0
    for segment_id in np.unique(s):
        values = x[s == segment_id]
        if len(values) <= max_lag:
            continue
        q, df, n = _ljung_box_one_segment(values, max_lag)
        q_total += q
        df_total += df
        n_total += n
        n_segments += 1
    if n_segments == 0 or df_total == 0:
        raise ValueError(f"No continuity segment has more than {max_lag} returns")
    return {
        "q_statistic": q_total,
        "degrees_freedom": df_total,
        "p_value": float(chi2.sf(q_total, df_total)),
        "n_returns": n_total,
        "n_segments": n_segments,
        "max_lag": int(max_lag),
    }


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, returned in original order."""
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted_sorted = np.maximum.accumulate(
        np.asarray([(len(p) - i) * p[idx] for i, idx in enumerate(order)], dtype=float)
    )
    adjusted_sorted = np.minimum(adjusted_sorted, 1.0)
    out = np.empty(len(p), dtype=float)
    out[order] = adjusted_sorted
    return out.tolist()


def load_cny_returns(db_path: Path = DEFAULT_DB):
    if not db_path.exists():
        raise FileNotFoundError(f"Processed SQLite not found: {db_path}")
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Expected processing version {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        rows = conn.execute(
            """SELECT observation_date, close, status, continuity_segment
               FROM observations
               WHERE instrument_id = ?
               ORDER BY observation_date, source_candle_time""",
            (INSTRUMENT_ID,),
        ).fetchall()
    finally:
        conn.close()
    # Keep the last usable source row per observation date, matching the H4 input loader.
    by_date = {}
    for row in rows:
        if row["status"] == "USABLE" and row["close"] is not None:
            by_date[str(np.datetime64(row["observation_date"], "D"))] = dict(row)
    usable = [by_date[k] for k in sorted(by_date)]
    dates = np.asarray([r["observation_date"] for r in usable], dtype="datetime64[D]")
    closes = np.asarray([r["close"] for r in usable], dtype=float)
    segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
    if len(closes) < 2:
        raise RuntimeError("Insufficient usable CNYRUB_TOM observations")
    returns = np.full(len(closes), np.nan, dtype=float)
    valid = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
    indices = np.flatnonzero(valid) + 1
    returns[indices] = np.log(closes[indices] / closes[indices - 1])
    return metadata, dates, returns, segments


def run(db_path: Path = DEFAULT_DB, output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT):
    metadata, dates, returns, segments = load_cny_returns(db_path)
    # A return belongs to the close date at its right endpoint.
    return_dates = dates
    full = [segmented_ljung_box(returns, segments, lag) for lag in LAGS]
    adjusted = holm_adjust([r["p_value"] for r in full])
    for row, p_adj in zip(full, adjusted):
        row["holm_p_value"] = p_adj

    annual = []
    years = np.array([int(str(d)[:4]) for d in return_dates])
    for year in sorted(set(years[np.isfinite(returns)])):
        mask = years == year
        try:
            result = segmented_ljung_box(returns[mask], segments[mask], 20)
        except ValueError:
            continue
        result["year"] = int(year)
        annual.append(result)

    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "full_sample_ljung_box.json").open("w", encoding="utf-8") as f:
        json.dump({"processing_version": metadata.get("processing_version"), "instrument": INSTRUMENT_ID, "results": full}, f, ensure_ascii=False, indent=2)
    with (output_dir / "annual_ljung_box.json").open("w", encoding="utf-8") as f:
        json.dump(annual, f, ensure_ascii=False, indent=2)

    lines = [
        "# H4-A2 — CNY/RUB signed-return Ljung–Box diagnostic",
        "",
        f"- Processing version: {metadata.get('processing_version')}",
        f"- Instrument: {INSTRUMENT_ID}",
        f"- Return observations: {int(np.isfinite(returns).sum())}",
        f"- Date range: {str(return_dates[np.isfinite(returns)][0])} to {str(return_dates[np.isfinite(returns)][-1])}",
        "- Input: daily signed log returns; absolute/squared returns excluded.",
        "- Continuity breaks preserved; segment Q statistics summed with summed degrees of freedom.",
        "- Annual Q(20) results are descriptive only.",
        "",
        "## Full-sample confirmatory family",
        "",
        "| Test | N returns | Segments | Q | df | p-value | Holm p-value |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in full:
        lines.append(
            f"| Q({row['max_lag']}) | {row['n_returns']} | {row['n_segments']} | "
            f"{row['q_statistic']:.6g} | {row['degrees_freedom']} | "
            f"{row['p_value']:.6g} | {row['holm_p_value']:.6g} |"
        )
    lines += [
        "",
        "## Annual stability diagnostics (Q20, unadjusted descriptive p-values)",
        "",
        "| Year | N returns | Segments | Q | df | p-value |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for row in annual:
        lines.append(
            f"| {row['year']} | {row['n_returns']} | {row['n_segments']} | "
            f"{row['q_statistic']:.6g} | {row['degrees_freedom']} | {row['p_value']:.6g} |"
        )
    lines += [
        "",
        "## Interpretation boundary",
        "",
        "A significant result rejects the joint zero-autocorrelation null at the tested lags; it does not establish predictive usefulness, stable sign, or a tradable edge. Proceed to an OOS predictor design only if the full-sample Holm family survives. This diagnostic is not a strategy and does not reopen H4-A.",
        "",
        "The segmented Q aggregation uses a chi-square reference with summed segment degrees of freedom. Treat this as a continuity-aware approximation; annual results are descriptive and not separately confirmatory.",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"n_returns": int(np.isfinite(returns).sum()), "full_sample": full, "annual_rows": len(annual), "report": str(report_path)}


def main():
    parser = argparse.ArgumentParser(description="H4-A2 CNY/RUB signed-return Ljung-Box diagnostic")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = run(args.input_db, args.output_dir, args.report)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
