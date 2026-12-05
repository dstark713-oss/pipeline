import unittest
import numpy as np
import pandas as pd

from scripts.experiments.panel_direction.config import MODEL_FEATURE_SPECS
from scripts.experiments.panel_direction.validation import (
    build_walk_forward_folds,
    fold_manifest,
    build_baseline_oos_predictions,
    build_fold_assignments,
    fit_transform_fold,
    validate_model_specifications,
)


def synthetic_targets(n_dates=200):
    calendar = pd.bdate_range("2020-01-01", periods=n_dates + 61)
    rows = []
    for horizon in (5, 20, 60):
        for i in range(n_dates):
            rows.append(
                {
                    "date": calendar[i],
                    "horizon": horizon,
                    "target_date": calendar[i + horizon],
                    "label_up": int((i % 3) != 0),
                }
            )
    return pd.DataFrame(rows)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.targets = synthetic_targets()

    def test_expanding_folds_are_chronological_and_non_overlapping(self):
        folds = build_walk_forward_folds(self.targets, 20, 0.5, 0.1)
        self.assertGreaterEqual(len(folds), 4)
        previous_end = None
        previous_train_n = 0
        h20 = self.targets.loc[self.targets.horizon.eq(20)].reset_index(drop=True)
        for fold in folds:
            test_dates = h20.iloc[fold.test_indices].date
            self.assertTrue(test_dates.is_monotonic_increasing)
            self.assertEqual(test_dates.min(), fold.test_start)
            self.assertEqual(test_dates.max(), fold.test_end)
            train = h20.iloc[fold.train_indices]
            self.assertTrue((train.target_date < fold.test_start).all())
            self.assertGreaterEqual(fold.n_purged, 20)
            if previous_end is not None:
                self.assertGreater(fold.test_start, previous_end)
                self.assertGreaterEqual(fold.n_train, previous_train_n)
            previous_end = fold.test_end
            previous_train_n = fold.n_train

    def test_maturity_is_horizon_specific(self):
        h5 = build_walk_forward_folds(self.targets, 5, 0.5, 0.1)[0]
        h60 = build_walk_forward_folds(self.targets, 60, 0.5, 0.1)[0]
        self.assertGreater(h5.n_train, h60.n_train)
        self.assertGreaterEqual(h5.n_purged, 5)
        self.assertGreaterEqual(h60.n_purged, 60)

    def test_exact_fold_assignments_cover_train_purge_and_test(self):
        folds = {h: build_walk_forward_folds(self.targets, h, 0.5, 0.1) for h in (5, 20, 60)}
        assignments = build_fold_assignments(self.targets, folds)
        self.assertEqual(set(assignments.role.unique()), {"train", "purged", "test"})
        for (horizon, fold), group in assignments.groupby(["horizon", "fold"]):
            self.assertTrue((group.loc[group.role.eq("train"), "target_date"] <
                             group.loc[group.role.eq("test"), "date"].min()).all())
            self.assertGreaterEqual((group.role == "purged").sum(), horizon)
            self.assertEqual((group.role == "test").sum(), folds[int(horizon)][int(fold)-1].n_test)

    def test_baselines_share_identical_oos_rows(self):
        features = pd.DataFrame(
            {
                "date": pd.bdate_range("2020-01-01", periods=200),
                "r_0_5": np.where(np.arange(200) % 2 == 0, 0.01, -0.01),
            }
        )
        folds = {h: build_walk_forward_folds(self.targets, h, 0.5, 0.1) for h in (5, 20, 60)}
        pred = build_baseline_oos_predictions(self.targets, features, folds)
        expected = sum(f.n_test for group in folds.values() for f in group)
        self.assertEqual(len(pred), expected)
        self.assertTrue(pred.p_up_prevalence.between(0, 1).all())
        self.assertTrue(pred.p_up_sign_last_block.between(0, 1).all())
        self.assertEqual(pred.groupby(["horizon", "date"]).size().max(), 1)

    def test_baseline_builder_rejects_mixed_horizon_fold_sequence(self):
        folds = (
            build_walk_forward_folds(self.targets, 5, 0.5, 0.1)[:1]
            + build_walk_forward_folds(self.targets, 20, 0.5, 0.1)[:1]
        )
        features = pd.DataFrame(
            {
                "date": pd.bdate_range("2020-01-01", periods=200),
                "r_0_5": np.zeros(200),
            }
        )
        with self.assertRaisesRegex(ValueError, "exactly one horizon"):
            build_baseline_oos_predictions(self.targets, features, folds)

    def test_missing_sign_feature_falls_back_to_train_prevalence(self):
        features = pd.DataFrame(
            {
                "date": pd.bdate_range("2020-01-01", periods=200),
                "r_0_5": np.nan,
            }
        )
        folds = {5: build_walk_forward_folds(self.targets, 5, 0.5, 0.1)}
        pred = build_baseline_oos_predictions(self.targets, features, folds[5])
        self.assertFalse(pred.sign_baseline_available.any())
        np.testing.assert_allclose(
            pred.p_up_sign_last_block.to_numpy(),
            pred.p_up_prevalence.to_numpy(),
        )

    def test_preprocessing_is_fit_on_train_only(self):
        train = pd.DataFrame({"x": [1.0, 2.0, 3.0], "z": [2.0, 4.0, 6.0]})
        test = pd.DataFrame({"x": [1000.0], "z": [2000.0]})
        x_train, x_test, pipeline = fit_transform_fold(train, test, ["x", "z"], scale=True)
        np.testing.assert_allclose(pipeline.named_steps["scaler"].mean_, [2.0, 4.0])
        self.assertGreater(x_test[0, 0], 100.0)
        self.assertEqual(x_train.shape, (3, 2))

    def test_all_missing_train_feature_fails_closed(self):
        train = pd.DataFrame({"x": [np.nan, np.nan]})
        test = pd.DataFrame({"x": [1.0]})
        with self.assertRaisesRegex(ValueError, "entirely missing"):
            fit_transform_fold(train, test, ["x"])

    def test_comparison_family_is_frozen(self):
        self.assertTrue(validate_model_specifications())
        self.assertEqual(len(MODEL_FEATURE_SPECS), 6)
        self.assertEqual(len(set(MODEL_FEATURE_SPECS)), 6)
        self.assertEqual(tuple(MODEL_FEATURE_SPECS["core"]), (
            "r_0_5", "r_5_20", "r_20_60", "r_60_120", "s_xs", "v60", "v20_60"
        ))

    def test_manifest_has_only_boundaries_and_counts(self):
        folds = build_walk_forward_folds(self.targets, 5, 0.5, 0.1)
        manifest = fold_manifest(folds)
        self.assertIn("purged_n", manifest.columns)
        self.assertTrue((manifest.test_n > 0).all())


if __name__ == "__main__":
    unittest.main()
