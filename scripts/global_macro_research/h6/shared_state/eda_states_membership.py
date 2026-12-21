from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd

from .data import TARGET_IDS

MEMBERSHIP_VERSION = "eda_states_membership_v1"
ECDF_TOLERANCE = 1e-10


@dataclass(frozen=True)
class MembershipTransform:
    references: dict[str, dict[str, np.ndarray]]
    sample_counts: dict[str, dict[str, int]]
    version: str = MEMBERSHIP_VERSION


def _ecdf_reference(values: np.ndarray, label: str) -> np.ndarray:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        raise ValueError(f"No finite training observations for {label}")
    return np.sort(x, kind="mergesort")


def _rank(sorted_reference: np.ndarray, values: np.ndarray):
    x = np.asarray(values, dtype=float)
    valid = np.isfinite(x)
    result = np.full(len(x), np.nan, dtype=float)
    below = np.zeros(len(x), dtype=bool)
    above = np.zeros(len(x), dtype=bool)
    ref = np.asarray(sorted_reference, dtype=float)
    if not len(ref):
        raise ValueError("ECDF reference cannot be empty")
    result[valid] = np.searchsorted(ref, x[valid], side="right") / len(ref)
    below[valid] = x[valid] < ref[0]
    above[valid] = x[valid] > ref[-1]
    return result, below, above


def fit_membership_transform(train_raw: pd.DataFrame) -> MembershipTransform:
    references: dict[str, dict[str, np.ndarray]] = {}
    counts: dict[str, dict[str, int]] = {}
    for iid in TARGET_IDS:
        tail_key = f"{iid}__tail_scale_63"
        persistence_key = f"{iid}__abs_return_persistence_126"
        tail = pd.to_numeric(train_raw[tail_key], errors="coerce").to_numpy(dtype=float)
        persistence = pd.to_numeric(train_raw[persistence_key], errors="coerce").to_numpy(dtype=float)
        tail_ref = _ecdf_reference(tail, f"{iid} tail")
        persistence_ref = _ecdf_reference(persistence, f"{iid} persistence")
        valid = np.isfinite(tail) & np.isfinite(persistence)
        ut, _, _ = _rank(tail_ref, tail[valid])
        up, _, _ = _rank(persistence_ref, persistence[valid])
        score = 0.5 * ut + 0.5 * up
        score_ref = _ecdf_reference(score, f"{iid} composite")
        references[iid] = {
            "tail": tail_ref, "persistence": persistence_ref, "composite": score_ref,
        }
        counts[iid] = {
            "tail": int(len(tail_ref)), "persistence": int(len(persistence_ref)),
            "composite": int(len(score_ref)),
        }
    return MembershipTransform(references, counts)


def _memberships(u: np.ndarray, k: int) -> dict[str, np.ndarray]:
    if k == 2:
        return {"low": 1.0 - u, "high": u}
    if k == 3:
        return {
            "low": np.maximum(1.0 - 2.0 * u, 0.0),
            "mid": 1.0 - np.abs(2.0 * u - 1.0),
            "high": np.maximum(2.0 * u - 1.0, 0.0),
        }
    raise ValueError("Only K=2 and K=3 are registered")


def transform_memberships(frame: pd.DataFrame, transform: MembershipTransform) -> pd.DataFrame:
    out = frame.copy()
    for iid in TARGET_IDS:
        tail = pd.to_numeric(frame[f"{iid}__tail_scale_63"], errors="coerce").to_numpy(dtype=float)
        persistence = pd.to_numeric(frame[f"{iid}__abs_return_persistence_126"], errors="coerce").to_numpy(dtype=float)
        valid = np.isfinite(tail) & np.isfinite(persistence)
        ut, tail_below, tail_above = _rank(transform.references[iid]["tail"], tail)
        up, persistence_below, persistence_above = _rank(transform.references[iid]["persistence"], persistence)
        score = 0.5 * ut + 0.5 * up
        u, score_below, score_above = _rank(transform.references[iid]["composite"], score)
        valid &= np.isfinite(u)
        u[~valid] = np.nan
        out[f"{iid}__u_tail"] = ut
        out[f"{iid}__u_persistence"] = up
        out[f"{iid}__risk_condition_score"] = score
        out[f"{iid}__u"] = u
        out[f"{iid}__membership_available"] = valid
        out[f"{iid}__tail_below_train_range"] = tail_below
        out[f"{iid}__tail_above_train_range"] = tail_above
        out[f"{iid}__persistence_below_train_range"] = persistence_below
        out[f"{iid}__persistence_above_train_range"] = persistence_above
        out[f"{iid}__score_below_train_range"] = score_below
        out[f"{iid}__score_above_train_range"] = score_above
        for k in (2, 3):
            values = _memberships(u, k)
            categories = ("low", "high") if k == 2 else ("low", "mid", "high")
            matrix = np.column_stack([values[c] for c in categories])
            row_valid = valid & np.isfinite(matrix).all(axis=1)
            if row_valid.any():
                if (matrix[row_valid] < -ECDF_TOLERANCE).any() or (matrix[row_valid] > 1 + ECDF_TOLERANCE).any():
                    raise RuntimeError("Membership weights escaped [0, 1]")
                if not np.allclose(matrix[row_valid].sum(axis=1), 1.0, atol=ECDF_TOLERANCE, rtol=0.0):
                    raise RuntimeError("Membership weights do not sum to one")
            for category in categories:
                column = f"{iid}__K{k}__w_{category}"
                out[column] = values[category]
                out.loc[~valid, column] = np.nan
            out[f"{iid}__K{k}__hard_label_display_only"] = np.where(
                row_valid, np.argmax(matrix, axis=1), np.nan
            )
    out.attrs["membership_version"] = transform.version
    return out


def serialize_transform(transform: MembershipTransform) -> dict:
    return {
        "version": transform.version,
        "sample_counts": transform.sample_counts,
        "references": {
            iid: {key: values.tolist() for key, values in refs.items()}
            for iid, refs in transform.references.items()
        },
    }
