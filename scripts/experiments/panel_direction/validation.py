"""Leakage-safe expanding walk-forward infrastructure for panel-direction research.

This module defines chronological folds and non-model baselines only. It does not
fit predictive models or perform statistical/economic inference.
"""
from dataclasses import dataclass
from math import ceil
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import (
    DEFAULT_INITIAL_TRAIN_FRACTION,
    DEFAULT_TEST_FRACTION,
    HORIZONS,
    MODEL_CANDIDATES,
    MODEL_FEATURE_SPECS,
    SIGN_BASELINE_FEATURE,
)


@dataclass(frozen=True)
class WalkForwardFold:
    horizon: int
    fold: int
    train_indices: np.ndarray
    test_indices: np.ndarray
    train_start: pd.Timestamp
    train_end: pd.Timestamp
    purge_start: pd.Timestamp
    purge_end: pd.Timestamp
    test_start: pd.Timestamp
    test_end: pd.Timestamp
    n_train: int
    n_purged: int
    n_test: int


def validate_model_specifications():
    """Fail loudly if the pre-registered model/feature comparison family drifts."""
    expected = {
        "core",
        "core_plus_dd240",
        "core_plus_b20",
        "core_plus_down_share60",
        "core_plus_qs20",
        "core_plus_rho60",
    }
    if set(MODEL_FEATURE_SPECS) != expected:
        raise ValueError("MODEL_FEATURE_SPECS differs from the frozen six-spec comparison family.")
    if tuple(MODEL_CANDIDATES) != ("logistic_regression", "gradient_boosting"):
        raise ValueError("The two co-equal primary model candidates have changed.")
    if len(set(MODEL_FEATURE_SPECS)) != len(MODEL_FEATURE_SPECS):
        raise ValueError("Duplicate model feature specification names.")
    return True


def build_walk_forward_folds(
    targets: pd.DataFrame,
    horizon: int,
    initial_train_fraction: float = DEFAULT_INITIAL_TRAIN_FRACTION,
    test_fraction: float = DEFAULT_TEST_FRACTION,
):
    """Create expanding, non-overlapping OOS blocks with horizon-specific label maturity.

    Training labels must have target_date strictly before the first OOS formation
    date. Consequently, at least H formation sessions are purged immediately
    before each test block. No shuffle or random split is used.
    """
    if horizon not in HORIZONS:
        raise ValueError(f"Unsupported horizon: {horizon}")
    if not 0 < initial_train_fraction < 1:
        raise ValueError("initial_train_fraction must be between 0 and 1.")
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1.")
    required = {"date", "horizon", "target_date", "label_up"}
    missing = required.difference(targets.columns)
    if missing:
        raise ValueError(f"targets missing required columns: {sorted(missing)}")

    frame = targets.loc[targets["horizon"].eq(horizon)].copy().reset_index(drop=True)
    if frame.empty:
        raise ValueError(f"No target rows for horizon {horizon}.")
    frame["date"] = pd.to_datetime(frame["date"])
    frame["target_date"] = pd.to_datetime(frame["target_date"])
    if frame["date"].duplicated().any():
        raise ValueError(f"Expected one target row per formation date for H={horizon}.")

    dates = pd.DatetimeIndex(frame["date"].sort_values().unique())
    n_dates = len(dates)
    first_test = max(1, int(ceil(n_dates * initial_train_fraction)))
    if first_test >= n_dates:
        raise ValueError("Not enough dates remain for an out-of-sample block.")
    block_size = max(1, int(ceil(n_dates * test_fraction)))
    date_positions = {date: i for i, date in enumerate(dates)}
    row_positions = frame["date"].map(date_positions).to_numpy()
    valid_label = frame["label_up"].notna().to_numpy()
    folds = []
    fold_no = 0

    for start in range(first_test, n_dates, block_size):
        stop = min(start + block_size, n_dates)
        test_start = pd.Timestamp(dates[start])
        test_end = pd.Timestamp(dates[stop - 1])
        in_test = (row_positions >= start) & (row_positions < stop) & valid_label
        before_test = row_positions < start
        matured = frame["target_date"].lt(test_start).to_numpy()
        train_mask = before_test & matured & valid_label
        purged_mask = before_test & ~matured & valid_label
        train_idx = np.flatnonzero(train_mask)
        test_idx = np.flatnonzero(in_test)
        if not len(test_idx):
            continue
        if not len(train_idx):
            raise ValueError(f"No matured training labels available before fold {fold_no + 1}.")
        # Guard the invariant directly, not just via the date arithmetic above.
        if not frame.iloc[train_idx]["target_date"].lt(test_start).all():
            raise AssertionError("A training label is not mature before the OOS block.")
        fold_no += 1
        folds.append(
            WalkForwardFold(
                horizon=int(horizon),
                fold=fold_no,
                train_indices=train_idx,
                test_indices=test_idx,
                train_start=pd.Timestamp(frame.iloc[train_idx]["date"].min()),
                train_end=pd.Timestamp(frame.iloc[train_idx]["date"].max()),
                purge_start=pd.Timestamp(dates[max(0, start - int(horizon))]),
                purge_end=pd.Timestamp(dates[start - 1]),
                test_start=test_start,
                test_end=test_end,
                n_train=len(train_idx),
                n_purged=int(purged_mask.sum()),
                n_test=len(test_idx),
            )
        )
    if not folds:
        raise ValueError(f"No usable walk-forward folds for H={horizon}.")
    return folds


def fold_manifest(folds):
    """Return a compact, serializable description of fold boundaries and counts."""
    return pd.DataFrame(
        [
            {
                "horizon": f.horizon,
                "fold": f.fold,
                "train_start": f.train_start,
                "train_end": f.train_end,
                "purge_start": f.purge_start,
                "purge_end": f.purge_end,
                "test_start": f.test_start,
                "test_end": f.test_end,
                "train_n": f.n_train,
                "purged_n": f.n_purged,
                "test_n": f.n_test,
            }
            for f in folds
        ]
    )


def build_fold_assignments(targets, folds_by_horizon):
    """Persist exact train, purge and OOS date membership for every fold."""
    rows = []
    for horizon, folds in normalized_folds.items():
        frame = targets.loc[targets["horizon"].eq(horizon)].copy().reset_index(drop=True)
        frame["date"] = pd.to_datetime(frame["date"])
        frame["target_date"] = pd.to_datetime(frame["target_date"])
        valid = frame["label_up"].notna()
        for fold in folds:
            roles = pd.Series("not_in_fold", index=frame.index, dtype="object")
            roles.iloc[fold.train_indices] = "train"
            roles.iloc[fold.test_indices] = "test"
            before_test = frame["date"].lt(fold.test_start)
            immature = frame["target_date"].ge(fold.test_start)
            purged_idx = np.flatnonzero((before_test & immature & valid).to_numpy())
            roles.iloc[purged_idx] = "purged"
            selected = roles.isin(["train", "purged", "test"])
            part = frame.loc[selected, ["date", "horizon", "target_date", "label_up"]].copy()
            part["fold"] = int(fold.fold)
            part["role"] = roles.loc[selected].to_numpy()
            rows.append(part)
    if not rows:
        raise ValueError("No fold assignments were generated.")
    return pd.concat(rows, ignore_index=True).sort_values(
        ["horizon", "fold", "date"]
    ).reset_index(drop=True)


def build_baseline_oos_predictions(targets, features, folds_by_horizon):
    """Generate OOS prevalence and sign-last-block probabilities on identical rows.

    Accept either a horizon->folds mapping or a single-horizon fold sequence.
    The prevalence probability is estimated from matured training labels only.
    The sign baseline maps the latest completed R(0,5) block to 0/1; when that
    feature is missing it falls back to the training prevalence probability.
    """
    if isinstance(folds_by_horizon, dict):
        normalized_folds = folds_by_horizon
    else:
        normalized_folds = list(folds_by_horizon)
        if not normalized_folds:
            raise ValueError("folds_by_horizon cannot be an empty fold sequence.")
        horizons = {int(fold.horizon) for fold in normalized_folds}
        if len(horizons) != 1:
            raise ValueError("A fold sequence must contain exactly one horizon.")
        normalized_folds = {horizons.pop(): normalized_folds}

    required_features = {"date", SIGN_BASELINE_FEATURE}
    missing = required_features.difference(features.columns)
    if missing:
        raise ValueError(f"features missing baseline columns: {sorted(missing)}")
    merged = targets.copy().reset_index(drop=True)
    merged["date"] = pd.to_datetime(merged["date"])
    feature_frame = features[["date", SIGN_BASELINE_FEATURE]].copy()
    feature_frame["date"] = pd.to_datetime(feature_frame["date"])
    if feature_frame["date"].duplicated().any():
        raise ValueError("Feature matrix must contain one row per date.")
    merged = merged.merge(feature_frame, on="date", how="left", validate="many_to_one")
    rows = []

    for horizon, folds in folds_by_horizon.items():
        h_rows = merged.loc[merged["horizon"].eq(horizon)].reset_index(drop=True)
        for fold in folds:
            train_y = h_rows.iloc[fold.train_indices]["label_up"].astype(float)
            prevalence = float(train_y.mean())
            test = h_rows.iloc[fold.test_indices]
            last_block = pd.to_numeric(test[SIGN_BASELINE_FEATURE], errors="coerce")
            sign_available = last_block.notna() & np.isfinite(last_block)
            sign_prediction = np.where(last_block.fillna(0).to_numpy() > 0, 1.0, 0.0)
            sign_prediction = np.where(sign_available.to_numpy(), sign_prediction, prevalence)
            for i, (_, row) in enumerate(test.iterrows()):
                rows.append(
                    {
                        "date": row["date"],
                        "horizon": int(horizon),
                        "fold": int(fold.fold),
                        "target_date": row["target_date"],
                        "label_up": int(row["label_up"]),
                        "p_up_prevalence": prevalence,
                        "p_up_sign_last_block": float(sign_prediction[i]),
                        "sign_baseline_available": bool(sign_available.iloc[i]),
                    }
                )
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("No OOS baseline predictions were generated.")
    return result.sort_values(["horizon", "date"]).reset_index(drop=True)


def make_fold_preprocessor(scale=True):
    """Create a fresh preprocessing pipeline; callers must fit it on train only."""
    steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale:
        steps.append(("scaler", StandardScaler()))
    return Pipeline(steps)


def fit_transform_fold(train_features, test_features, feature_columns, scale=True):
    """Fit imputation/scaling on train only and transform train and OOS rows."""
    missing = set(feature_columns).difference(train_features.columns)
    missing_test = set(feature_columns).difference(test_features.columns)
    if missing or missing_test:
        raise ValueError(
            f"Missing requested features; train={sorted(missing)}, test={sorted(missing_test)}"
        )
    x_train = train_features.loc[:, feature_columns].replace([np.inf, -np.inf], np.nan)
    x_test = test_features.loc[:, feature_columns].replace([np.inf, -np.inf], np.nan)
    all_missing = x_train.columns[x_train.isna().all()].tolist()
    if all_missing:
        raise ValueError(f"Features entirely missing in this training fold: {all_missing}")
    transformer = make_fold_preprocessor(scale=scale)
    train_array = transformer.fit_transform(x_train)
    test_array = transformer.transform(x_test)
    return train_array, test_array, transformer


def build_validation_plan(targets, initial_train_fraction=DEFAULT_INITIAL_TRAIN_FRACTION,
                          test_fraction=DEFAULT_TEST_FRACTION):
    """Build and return the frozen chronological fold plan for all target horizons."""
    validate_model_specifications()
    folds_by_horizon = {
        int(h): build_walk_forward_folds(
            targets, int(h), initial_train_fraction, test_fraction
        )
        for h in HORIZONS
    }
    manifest = pd.concat(
        [fold_manifest(folds) for folds in folds_by_horizon.values()],
        ignore_index=True,
    )
    return folds_by_horizon, manifest
