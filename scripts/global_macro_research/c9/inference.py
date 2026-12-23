from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import t as student_t
from sklearn.metrics import brier_score_loss, roc_auc_score


CELLS = (
    ("NASDAQ100_INDEX", "FACTOR", 5),
    ("NASDAQ100_INDEX", "FACTOR", 20),
    ("NASDAQ100_INDEX", "RESIDUAL", 5),
    ("NASDAQ100_INDEX", "RESIDUAL", 20),
    ("BTCUSDT_SPOT", "FACTOR", 5),
    ("BTCUSDT_SPOT", "FACTOR", 20),
    ("BTCUSDT_SPOT", "RESIDUAL", 5),
    ("BTCUSDT_SPOT", "RESIDUAL", 20),
)


def _binary_log_loss(y: np.ndarray, p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-15, 1 - 1e-15)
    y = np.asarray(y, dtype=np.int64)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def newey_west_mean_test(
    values: np.ndarray,
    lag: int,
    positions: np.ndarray | None = None,
) -> dict:
    """Two-sided Bartlett HAC test, preserving gaps in canonical origin positions."""
    raw = np.asarray(values, dtype=np.float64)
    if positions is None:
        raw_positions = np.arange(len(raw), dtype=np.int64)
    else:
        raw_positions = np.asarray(positions)
        if raw_positions.ndim != 1 or len(raw_positions) != len(raw):
            raise ValueError("HAC positions must match the loss-difference vector.")
        if not np.isfinite(raw_positions).all():
            raise ValueError("HAC positions must be finite.")
        if not np.equal(raw_positions, raw_positions.astype(np.int64)).all():
            raise ValueError("HAC positions must be integer sequence indices.")
        raw_positions = raw_positions.astype(np.int64)
    valid = np.isfinite(raw)
    x = raw[valid]
    pos = raw_positions[valid]
    n = len(x)
    if lag < 0:
        raise ValueError("HAC lag cannot be negative.")
    if n > 1 and np.any(np.diff(pos) <= 0):
        raise ValueError("HAC positions must be unique and strictly increasing.")
    if n <= max(lag + 1, 2):
        return {"n": n, "mean": float("nan"), "se": float("nan"),
                "t_stat": float("nan"), "p_value": 1.0}

    mean = float(np.mean(x))
    centered = x - mean
    variance_numerator = float(np.dot(centered, centered))
    for k in range(1, lag + 1):
        right = np.searchsorted(pos, pos + k)
        candidates = np.flatnonzero(right < n)
        if len(candidates):
            matched = candidates[pos[right[candidates]] == pos[candidates] + k]
            cross = float(np.dot(centered[matched], centered[right[matched]]))
        else:
            cross = 0.0
        weight = 1.0 - k / (lag + 1.0)
        variance_numerator += 2.0 * weight * cross
    variance_of_mean = max(variance_numerator, 0.0) / (n * n)
    se = float(np.sqrt(variance_of_mean))
    if se == 0:
        p_value = 1.0 if mean == 0 else 0.0
        t_stat = 0.0 if mean == 0 else float(np.sign(mean) * np.inf)
    else:
        t_stat = mean / se
        p_value = float(2.0 * student_t.sf(abs(t_stat), df=n - 1))
    return {"n": n, "mean": mean, "se": se, "t_stat": float(t_stat),
            "p_value": float(p_value)}

def holm_adjust(p_values: list[float]) -> list[float]:
    p = np.asarray(p_values, dtype=np.float64)
    if p.ndim != 1 or not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("Holm p-values must be finite values in [0, 1].")
    order = np.argsort(p, kind="stable")
    adjusted = np.empty(len(p), dtype=np.float64)
    running = 0.0
    m = len(p)
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * float(p[idx]))
        adjusted[idx] = min(running, 1.0)
    return adjusted.tolist()


def _chronological_blocks(frame: pd.DataFrame, n_blocks: int = 4) -> list[pd.DataFrame]:
    if n_blocks < 1:
        raise ValueError("n_blocks must be at least one.")
    ordered = frame.sort_values(
        ["origin_sequence_index", "decision_date"]
    ).reset_index(drop=True)
    index_blocks = np.array_split(np.arange(len(ordered)), n_blocks)
    return [ordered.iloc[index].copy() for index in index_blocks]


def evaluate_predictions(predictions: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute fixed eight-cell inference and four-block stability gates."""
    if "origin_sequence_index" not in predictions.columns:
        raise ValueError("Predictions are missing canonical origin sequence indices.")
    inference_rows = []
    stability_rows = []
    for cell in CELLS:
        target, stream, horizon = cell
        frame = predictions.loc[
            predictions["target_id"].eq(target)
            & predictions["stream"].eq(stream)
            & predictions["horizon"].eq(horizon)
        ].copy()
        frame = frame.sort_values(
            ["origin_sequence_index", "decision_date"]
        ).reset_index(drop=True)
        n = len(frame)
        if n:
            y = frame["label"].to_numpy(dtype=np.int64)
            c9_p = frame["c9_probability"].to_numpy(dtype=np.float64)
            base_p = frame["baseline_probability"].to_numpy(dtype=np.float64)
            c9_loss = _binary_log_loss(y, c9_p)
            base_loss = _binary_log_loss(y, base_p)
            c9_ll = float(np.mean(c9_loss))
            base_ll = float(np.mean(base_loss))
            brier = float(brier_score_loss(y, c9_p))
            baseline_brier = float(brier_score_loss(y, base_p))
            auc = float(roc_auc_score(y, c9_p)) if len(np.unique(y)) == 2 else float("nan")
            baseline_auc = float(roc_auc_score(y, base_p)) if len(np.unique(y)) == 2 else float("nan")
            # Positive values mean the component model reduces log loss.
            delta = base_loss - c9_loss
            positions = frame["origin_sequence_index"].to_numpy(dtype=np.int64)
            test = newey_west_mean_test(
                delta, lag=int(horizon) - 1, positions=positions
            )
            relative_improvement = (base_ll - c9_ll) / base_ll if base_ll > 0 else float("nan")
        else:
            c9_ll = base_ll = brier = baseline_brier = auc = baseline_auc = relative_improvement = float("nan")
            test = {"n": 0, "mean": float("nan"), "se": float("nan"),
                    "t_stat": float("nan"), "p_value": 1.0}
        inference_rows.append({
            "target_id": target, "stream": stream, "horizon": horizon,
            "oos_n": n, "c9_log_loss": c9_ll, "baseline_log_loss": base_ll,
            "relative_log_loss_improvement": relative_improvement,
            "brier_score": brier, "baseline_brier_score": baseline_brier,
            "roc_auc": auc, "baseline_roc_auc": baseline_auc,
            "mean_paired_loss_improvement": test["mean"],
            "hac_se": test["se"], "hac_t": test["t_stat"],
            "raw_p_value": test["p_value"],
            "all_models_converged": bool(
                n and frame["c9_converged"].all() and frame["baseline_converged"].all()
            ),
        })
        blocks = _chronological_blocks(frame, 4) if n else [pd.DataFrame() for _ in range(4)]
        block_improvements = []
        block_deteriorations = []
        block_valid = True
        for idx, block in enumerate(blocks, start=1):
            if len(block) < 100 or block["label"].nunique() < 2:
                positives = int(block["label"].eq(1).sum()) if n else 0
                negatives = int(block["label"].eq(0).sum()) if n else 0
                block_valid = False
                improvement = deterioration = float("nan")
            else:
                positives = int(block["label"].eq(1).sum())
                negatives = int(block["label"].eq(0).sum())
                if positives < 25 or negatives < 25:
                    block_valid = False
                yb = block["label"].to_numpy(dtype=np.int64)
                cl = float(np.mean(_binary_log_loss(yb, block["c9_probability"].to_numpy())))
                bl = float(np.mean(_binary_log_loss(yb, block["baseline_probability"].to_numpy())))
                improvement = (bl - cl) / bl if bl > 0 else float("nan")
                deterioration = (cl - bl) / bl if bl > 0 else float("nan")
                block_improvements.append(improvement > 0)
                block_deteriorations.append(deterioration)
            sequence_start = int(block["origin_sequence_index"].iloc[0]) if len(block) else None
            sequence_end = int(block["origin_sequence_index"].iloc[-1]) if len(block) else None
            sequence_span = (
                sequence_end - sequence_start + 1
                if sequence_start is not None and sequence_end is not None else 0
            )
            stability_rows.append({
                "target_id": target, "stream": stream, "horizon": horizon,
                "block": idx, "n": len(block), "sequence_start": sequence_start,
                "sequence_end": sequence_end,
                "missing_sequence_positions": max(sequence_span - len(block), 0),
                "positive": positives,
                "negative": negatives, "relative_improvement": improvement,
                "relative_deterioration": deterioration,
            })
        inference_rows[-1]["block_support_pass"] = bool(block_valid and len(blocks) == 4)
        inference_rows[-1]["positive_blocks"] = int(sum(block_improvements))
        inference_rows[-1]["max_block_deterioration"] = (
            float(np.nanmax(block_deteriorations)) if block_deteriorations else float("nan")
        )

    inference = pd.DataFrame(inference_rows)
    inference["holm_adjusted_p"] = holm_adjust(inference["raw_p_value"].tolist())
    inference["verdict"] = "KILLED"
    inference["verdict_reason"] = ""
    for i, row in inference.iterrows():
        reasons = []
        if row["oos_n"] < 500:
            reasons.append("TECHNICAL_FAILURE:OOS_SUPPORT_BELOW_500")
        if not bool(row["block_support_pass"]):
            reasons.append("TECHNICAL_FAILURE:FOUR_BLOCK_CLASS_SUPPORT")
        if not bool(row["all_models_converged"]):
            reasons.append("TECHNICAL_FAILURE:NONCONVERGED_MODEL")
        if not np.isfinite(row["relative_log_loss_improvement"]) or row["relative_log_loss_improvement"] < 0.02:
            reasons.append("STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT")
        if not np.isfinite(row["holm_adjusted_p"]) or row["holm_adjusted_p"] >= 0.05:
            reasons.append("STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05")
        if int(row["positive_blocks"]) < 3:
            reasons.append("STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE")
        if not np.isfinite(row["max_block_deterioration"]) or row["max_block_deterioration"] > 0.10:
            reasons.append("STABILITY_FAILURE:BLOCK_DETERIORATION_EXCEEDS_10_PERCENT")
        if not reasons:
            inference.at[i, "verdict"] = "SURVIVED"
            reasons = ["ALL_REGISTERED_GATES_PASSED"]
        inference.at[i, "verdict_reason"] = ";".join(reasons)
    return inference, pd.DataFrame(stability_rows)
