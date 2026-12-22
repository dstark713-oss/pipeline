from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_INPUT = Path("data/gm_dataset/h6_shared_state/eda_states")
DEFAULT_REPORT = Path(
    "docs/research/global_macro_trading/reports/h6_eda_states_survivors_holm.md"
)
FAMILY_SIZE = 40
ALPHA = 0.05
CELL_KEYS = ["k", "target_instrument_id", "target_horizon"]

# Frozen list from the owner-run EDA-States report: all four stability gates passed.
EXPECTED_SURVIVORS = {
    (2, "BRENT_FUT_YAHOO", 5),
    (2, "COPPER_FUT_YAHOO", 5),
    (2, "GOLD_FUT_YAHOO", 5),
    (2, "GOLD_FUT_YAHOO", 20),
    (2, "NASDAQ100_INDEX", 20),
    (2, "SP500_INDEX", 20),
    (3, "GOLD_FUT_YAHOO", 5),
    (3, "NASDAQ100_INDEX", 5),
}


def _read_csv(input_dir: Path, stem: str) -> pd.DataFrame:
    path = input_dir / f"{stem}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Missing required machine-readable artifact: {path}. "
            "This script intentionally does not read rounded p-values from Markdown."
        )
    return pd.read_csv(path)


def holm_adjust(p_values: np.ndarray, alpha: float = ALPHA) -> np.ndarray:
    """Return monotone Holm-adjusted p-values in original input order."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or not len(p):
        raise ValueError("p_values must be a non-empty one-dimensional array")
    if not np.isfinite(p).all() or np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("All p-values must be finite and in [0, 1]")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must be between 0 and 1")

    order = np.argsort(p, kind="mergesort")
    adjusted_sorted = np.maximum.accumulate(
        np.minimum(1.0, (len(p) - np.arange(len(p))) * p[order])
    )
    adjusted = np.empty_like(adjusted_sorted)
    adjusted[order] = adjusted_sorted
    return adjusted


def build_survivor_holm_report(input_dir: Path = DEFAULT_INPUT) -> str:
    input_dir = Path(input_dir)
    inference = _read_csv(input_dir, "target_cell_inference")
    stability = _read_csv(input_dir, "target_cell_stability")
    metadata_path = input_dir / "run_metadata.json"
    if not metadata_path.exists():
        raise FileNotFoundError(f"Missing run metadata: {metadata_path}")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    required_inference = {"test_id", "instrument_id", "horizon", "k", "status", "p_value"}
    required_stability = set(CELL_KEYS + ["target_cell_stability_pass"])
    missing_inf = required_inference - set(inference.columns)
    missing_stab = required_stability - set(stability.columns)
    if missing_inf:
        raise ValueError(f"Inference artifact missing columns: {sorted(missing_inf)}")
    if missing_stab:
        raise ValueError(f"Stability artifact missing columns: {sorted(missing_stab)}")

    if len(inference) != FAMILY_SIZE or inference["test_id"].duplicated().any():
        raise ValueError(f"Expected exactly {FAMILY_SIZE} unique EDA inference hypotheses")
    if not inference["status"].eq("TESTED").all():
        bad = inference.loc[~inference["status"].eq("TESTED"), ["test_id", "status"]]
        raise ValueError(
            "Cannot run intermediate Holm: all 40 EDA hypotheses must be TESTED. "
            f"Incomplete rows: {bad.to_dict('records')}"
        )

    inference = inference.copy()
    inference["p_value"] = pd.to_numeric(inference["p_value"], errors="coerce")
    if inference["p_value"].isna().any():
        raise ValueError("All 40 tested EDA hypotheses must have a finite p-value")
    inference["holm_adjusted_p_eda40"] = holm_adjust(inference["p_value"].to_numpy())
    inference["holm_reject_eda40_0_05"] = inference["holm_adjusted_p_eda40"] < ALPHA

    stability = stability.copy()
    stability["target_cell_stability_pass"] = stability["target_cell_stability_pass"].map(
        lambda value: str(value).strip().lower() in {"true", "1", "yes", "pass"}
        if not isinstance(value, (bool, np.bool_))
        else bool(value)
    )
    survivors = stability.loc[stability["target_cell_stability_pass"]].copy()
    survivor_keys = {
        (int(row.k), str(row.target_instrument_id), int(row.target_horizon))
        for row in survivors.itertuples(index=False)
    }
    if survivor_keys != EXPECTED_SURVIVORS:
        missing = sorted(EXPECTED_SURVIVORS - survivor_keys)
        unexpected = sorted(survivor_keys - EXPECTED_SURVIVORS)
        raise ValueError(
            "Stability survivor set differs from the frozen eight-cell run. "
            f"Missing={missing}; unexpected={unexpected}"
        )
    if len(survivors) != 8:
        raise ValueError(f"Expected exactly 8 stability survivors, got {len(survivors)}")

    inference_keys = inference.copy()
    inference_keys["target_instrument_id"] = inference_keys["instrument_id"]
    inference_keys["target_horizon"] = inference_keys["horizon"]
    merged = survivors.merge(
        inference_keys[
            CELL_KEYS + ["test_id", "p_value", "holm_adjusted_p_eda40", "holm_reject_eda40_0_05"]
        ],
        on=CELL_KEYS,
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    if not merged["_merge"].eq("both").all() or len(merged) != 8:
        raise ValueError("Could not match every stability survivor to exactly one EDA joint test")
    merged = merged.drop(columns="_merge").sort_values(
        ["holm_adjusted_p_eda40", "p_value"], kind="mergesort"
    )

    lines = [
        "# H6 EDA-States — stability survivors with intermediate Holm correction",
        "",
        "## Scope and provenance",
        "",
        f"- Run UTC: {metadata.get('created_utc', 'not recorded')}",
        f"- EDA code commit: {metadata.get('code_commit') or 'not recorded'}",
        f"- Decision rows: {metadata.get('decision_rows', 'not recorded')}",
        f"- Monthly expanding folds: {metadata.get('fold_count', 'not recorded')}",
        "- Stability filter: the eight target cells that passed all four registered stability gates.",
        f"- Multiplicity family for this intermediate check: all {FAMILY_SIZE} registered EDA-States joint hypotheses.",
        f"- Procedure: Holm step-down, family-wise error rate {ALPHA:.0%}.",
        "- Report scope: only the eight stability survivors are displayed; Holm ranks and adjusted p-values were computed using all 40 EDA tests.",
        "- This is an intermediate EDA-only correction, not the final prospective 140-hypothesis correction.",
        "",
        "## Results",
        "",
        "| Instrument | Horizon | K | Raw p-value | Holm-adjusted p (EDA-40) | Holm reject at 5% | Stability gates |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for row in merged.to_dict("records"):
        iid = row["target_instrument_id"]
        horizon = int(row["target_horizon"])
        k = int(row["k"])
        lines.append(
            f"| {iid} | H{horizon} | K{k} | {float(row['p_value']):.10g} | "
            f"{float(row['holm_adjusted_p_eda40']):.10g} | "
            f"{'PASS' if row['holm_reject_eda40_0_05'] else 'FAIL'} | PASS |"
        )

    rejected = int(merged["holm_reject_eda40_0_05"].sum())
    lines += [
        "",
        "## Decision summary",
        "",
        f"- Stability survivors: {len(merged)} / 40.",
        f"- Survivors also passing intermediate Holm(40): {rejected} / 8.",
        f"- Survivors failing intermediate Holm(40): {len(merged) - rejected} / 8.",
        "- A cell is retained as statistically supported at this stage only if it passes both its stability gates and Holm-adjusted p < 0.05 in the EDA-40 family.",
        "- Holm failure does not erase the stability result; it means the cell does not meet the intermediate family-wise significance criterion.",
        "",
        "## Interpretation limits",
        "",
        "- The correction covers all 40 EDA-States hypotheses, including the 32 cells not shown in this survivor-only table. Correcting only the selected eight would ignore the 40-cell selection process and be anti-conservative.",
        "- The registered prospective family remains 140 hypotheses: EDA-States 40, HMM-A 40, HMM-B 40 and M3 20. This report does not replace the final Holm correction over all 140.",
        "- The report does not establish causality, trading utility, or incremental value over existing volatility/VaR outputs.",
        "- Stability and statistical significance are separate gates; both are reported.",
        "",
        "## Source artifacts",
        "",
        "- target_cell_inference.csv",
        "- target_cell_stability.csv",
        "- run_metadata.json",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a survivor-only report with intermediate Holm correction over all 40 EDA hypotheses."
    )
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    report = build_survivor_holm_report(args.input_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
