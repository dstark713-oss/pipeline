from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS
from .eda_states_design import build_incremental_hmm_design
from .eda_states_inference import newey_west_joint_test

HORIZONS = (5, 20)
STATE_COUNTS = (2, 3)


def build_hmm_confirmatory_tests(oos_frame: pd.DataFrame, train_baselines: dict,
                                 branch: str) -> pd.DataFrame:
    if branch not in {"HMM-A", "HMM-B"}:
        raise ValueError("Unknown HMM branch")
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target_key = f"{iid}__H{horizon}"
            for k in STATE_COUNTS:
                features = [f"src__{source}__K{k}__w_{state}"
                            for source in TARGET_IDS
                            for state in (("high",) if k == 2 else ("mid", "high"))]
                hmm_features = [f"hmm__posterior_state_{state}" for state in range(k-1)]
                y_parts, x_parts, pos_parts = [], [], []
                for fold_id, group in oos_frame.groupby("fold_id", sort=True):
                    baseline = train_baselines.get((fold_id, k, iid, horizon), np.nan)
                    if not np.isfinite(baseline) or target_key not in group:
                        continue
                    selected = group.copy()
                    selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
                    selected = selected[selected[target_key].notna()].dropna(subset=features+hmm_features)
                    if selected.empty:
                        continue
                    design = selected[features+hmm_features].to_numpy(dtype=float)
                    y_parts.append(selected[target_key].to_numpy(dtype=float)-float(baseline))
                    x_parts.append(design)
                    pos_parts.append(selected["decision_index"].to_numpy(dtype=int))
                if y_parts:
                    y, x, positions = np.concatenate(y_parts), np.concatenate(x_parts), np.concatenate(pos_parts)
                    order = np.argsort(positions, kind="mergesort")
                    if len(np.unique(positions)) != len(positions):
                        raise ValueError("Duplicate OOS canonical positions")
                    result = _joint_hmm_only(y[order], x[order], positions[order], len(features), horizon-1,
                                             features, hmm_features)
