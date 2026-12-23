from __future__ import annotations

import hashlib
import json
import os
import pickle
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from .features import FEATURES_BY_CELL
from .model import (
    MATCHED_BASELINE_BY_CELL, MIN_TRAIN_OBSERVATIONS,
    fit_predict_probability,
)

ORIGIN_KEYS = [
    "target_id", "stream", "decision_date", "origin_interval_end_date",
]


def _normalize_dates(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    result = frame.copy()
    for column in columns:
        result[column] = pd.to_datetime(result[column]).dt.strftime("%Y-%m-%d")
    return result


def build_cell_datasets(
    component_features: pd.DataFrame,
    labels: pd.DataFrame,
    baseline_features: pd.DataFrame,
    components: pd.DataFrame,
) -> dict[tuple[str, str, int], pd.DataFrame]:
    """Exact one-to-one feature/label alignment with canonical origin positions."""
    sequence_keys = [
        "target_id", "decision_date", "interval_start_date", "interval_end_date",
    ]
    sequence = _normalize_dates(
        components.loc[:, sequence_keys],
        ["decision_date", "interval_start_date", "interval_end_date"],
    )
    sequence["target_id"] = sequence["target_id"].astype(str)
    if sequence.duplicated(sequence_keys).any():
        raise ValueError("Duplicate canonical component origins.")
    sequence = sequence.sort_values(
        ["target_id", "interval_end_date", "interval_start_date", "decision_date"]
    ).reset_index(drop=True)
    sequence["origin_sequence_index"] = sequence.groupby("target_id").cumcount()
    output = {}
    for cell, component_names in FEATURES_BY_CELL.items():
        target, stream, horizon = cell
        baseline_names = MATCHED_BASELINE_BY_CELL[cell]
        cf = component_features.loc[
            component_features["target_id"].eq(target)
            & component_features["stream"].eq(stream)
        ].copy()
        cf = _normalize_dates(
            cf, ["decision_date", "interval_start_date", "interval_end_date"]
        )
        cf["target_id"] = cf["target_id"].astype(str)
        cf["stream"] = cf["stream"].astype(str)
        cf = cf.merge(
            sequence,
            on=sequence_keys,
            how="left",
            validate="many_to_one",
        )
        if cf["origin_sequence_index"].isna().any():
            raise ValueError(f"Component feature origins missing canonical sequence index: {target}/{stream}.")
        cf = cf.rename(columns={"interval_end_date": "origin_interval_end_date"})
        cf = cf.loc[:, ORIGIN_KEYS + ["origin_sequence_index"] + list(component_names)]
        bf = baseline_features.loc[
            baseline_features["target_id"].eq(target)
            & baseline_features["stream"].eq(stream)
        ].copy()
        bf = _normalize_dates(
            bf, ["decision_date", "interval_start_date", "interval_end_date"]
        )
        bf["target_id"] = bf["target_id"].astype(str)
        bf["stream"] = bf["stream"].astype(str)
        bf = bf.rename(columns={"interval_end_date": "origin_interval_end_date"})
        bf = bf.loc[:, ORIGIN_KEYS + list(baseline_names)]
        lab = labels.loc[
            labels["target_id"].eq(target)
            & labels["stream"].eq(stream)
            & labels["horizon"].eq(horizon)
            & labels["label_status"].eq("OK")
        ].copy()
        lab = _normalize_dates(lab, ["decision_date", "origin_interval_end_date"])
        lab["target_id"] = lab["target_id"].astype(str)
        lab["stream"] = lab["stream"].astype(str)
        lab = lab.loc[:, ORIGIN_KEYS + [
            "label", "future_end_date", "future_start_date", "future_return_sum",
        ]]
        for name, frame in (("component features", cf), ("baseline features", bf), ("labels", lab)):
            if frame.duplicated(ORIGIN_KEYS).any():
                raise ValueError(f"Duplicate {name} origins in {target}/{stream}/H{horizon}.")
        if len(component_names) != len(baseline_names):
            raise ValueError(f"Matched feature count differs in {target}/{stream}/H{horizon}.")
        merged = cf.merge(bf, on=ORIGIN_KEYS, how="inner", validate="one_to_one")
        merged = merged.merge(lab, on=ORIGIN_KEYS, how="inner", validate="one_to_one")
        component_x = merged.loc[:, list(component_names)].to_numpy(dtype=np.float64)
        baseline_x = merged.loc[:, list(baseline_names)].to_numpy(dtype=np.float64)
        valid = (
            np.isfinite(component_x).all(axis=1)
            & np.isfinite(baseline_x).all(axis=1)
            & merged["label"].notna().to_numpy()
            & merged["future_end_date"].notna().to_numpy()
        )
        merged = merged.loc[valid].copy()
        merged["label"] = merged["label"].astype(np.int64)
        merged["decision_date"] = pd.to_datetime(merged["decision_date"])
        merged["future_end_date"] = pd.to_datetime(merged["future_end_date"])
        merged = merged.sort_values(["decision_date", "origin_interval_end_date"]).reset_index(drop=True)
        merged.attrs["component_features"] = tuple(component_names)
        merged.attrs["baseline_features"] = tuple(baseline_names)
        output[cell] = merged
    return output


def _atomic_pickle(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=path.stem + "_", suffix=".tmp", dir=path.parent)
    os.close(fd)
    tmp = Path(name)
    try:
        with tmp.open("wb") as handle:
            pickle.dump(payload, handle, protocol=pickle.HIGHEST_PROTOCOL)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def _manifest_hash(manifest: dict) -> str:
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def purged_training_mask(frame: pd.DataFrame, month: str) -> pd.Series:
    """Training origins and their complete forward labels must precede test month."""
    month_start = pd.Period(month, freq="M").start_time
    return frame["decision_date"].lt(month_start) & frame["future_end_date"].lt(month_start)


def run_monthly_walk_forward(
    datasets: dict[tuple[str, str, int], pd.DataFrame],
    checkpoint_dir: Path,
    manifest: dict,
) -> pd.DataFrame:
    """Run all cells in chronological monthly folds with atomic fold checkpoints."""
    months = sorted({
        month
        for frame in datasets.values()
        for month in frame["decision_date"].dt.to_period("M").astype(str).unique()
    })
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = checkpoint_dir / "manifest.json"
    manifest_hash = _manifest_hash(manifest)
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing.get("manifest_hash") != manifest_hash or existing.get("manifest") != manifest:
            raise RuntimeError("Checkpoint manifest mismatch; refusing to mix runs.")
    else:
        fd, temp_name = tempfile.mkstemp(
            prefix="manifest_", suffix=".tmp", dir=checkpoint_dir
        )
        os.close(fd)
        temp_manifest = Path(temp_name)
        try:
            temp_manifest.write_text(json.dumps({
                "manifest_hash": manifest_hash, "manifest": manifest,
            }, indent=2, sort_keys=True), encoding="utf-8")
            os.replace(temp_manifest, manifest_path)
        except Exception:
            temp_manifest.unlink(missing_ok=True)
            raise

    existing_files = sorted(checkpoint_dir.glob("fold_*.pkl"))
    completed = []
    for path in existing_files:
        month = path.stem.removeprefix("fold_")
        if month not in months:
            raise RuntimeError(f"Checkpoint contains unknown fold {month}.")
        completed.append(month)
    expected_prefix = months[:len(completed)]
    if completed != expected_prefix:
        raise RuntimeError("Checkpoint history is not a contiguous chronological prefix.")
    prior_rows = []
    for month, path in zip(completed, existing_files):
        with path.open("rb") as handle:
            payload = pickle.load(handle)
        if payload.get("manifest_hash") != manifest_hash or payload.get("month") != month:
            raise RuntimeError(f"Corrupt or incompatible checkpoint: {path.name}")
        prior_rows.extend(payload.get("rows", []))

    for month in months[len(completed):]:
        fold_rows = []
        for (target, stream, horizon), frame in datasets.items():
            test_mask = frame["decision_date"].dt.to_period("M").astype(str).eq(month)
            if not test_mask.any():
                continue
            train_mask = purged_training_mask(frame, month)
            train = frame.loc[train_mask]
            test = frame.loc[test_mask]
            if len(train) < MIN_TRAIN_OBSERVATIONS:
                continue
            component_names = list(frame.attrs["component_features"])
            baseline_names = list(frame.attrs["baseline_features"])
            y_train = train["label"].to_numpy(dtype=np.int64)
            y_test = test["label"].to_numpy(dtype=np.int64)
            c9_p, c9_ok, c9_warning = fit_predict_probability(
                train[component_names].to_numpy(dtype=np.float64),
                y_train,
                test[component_names].to_numpy(dtype=np.float64),
            )
            base_p, base_ok, base_warning = fit_predict_probability(
                train[baseline_names].to_numpy(dtype=np.float64),
                y_train,
                test[baseline_names].to_numpy(dtype=np.float64),
            )
            for i, (_, row) in enumerate(test.iterrows()):
                fold_rows.append({
                    "target_id": target, "stream": stream, "horizon": horizon,
                    "decision_date": row["decision_date"].date().isoformat(),
                    "origin_interval_end_date": row["origin_interval_end_date"],
                    "origin_sequence_index": int(row["origin_sequence_index"]),
                    "future_start_date": row["future_start_date"],
                    "future_end_date": row["future_end_date"],
                    "label": int(y_test[i]),
                    "c9_probability": float(c9_p[i]),
                    "baseline_probability": float(base_p[i]),
                    "fold_month": month,
                    "n_train": int(len(train)),
                    "n_test": int(len(test)),
                    "c9_converged": bool(c9_ok),
                    "baseline_converged": bool(base_ok),
                    "c9_convergence_warning": c9_warning,
                    "baseline_convergence_warning": base_warning,
                })
        path = checkpoint_dir / f"fold_{month}.pkl"
        _atomic_pickle(path, {
            "manifest_hash": manifest_hash,
            "month": month,
            "rows": fold_rows,
        })
        prior_rows.extend(fold_rows)
    result = pd.DataFrame(prior_rows)
    if result.empty:
        return pd.DataFrame(columns=[
            "target_id", "stream", "horizon", "decision_date",
            "origin_sequence_index", "label", "c9_probability",
            "baseline_probability", "fold_month",
        ])
    return result.sort_values(
        ["target_id", "stream", "horizon", "decision_date"]
    ).reset_index(drop=True)
