from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.m1_models import (
    GMM_N_INIT,
    GMM_RANDOM_STATE,
    GMM_REG_COVAR,
    MAX_PCA_COMPONENTS,
    PCA_VARIANCE_TARGET,
    fit_gmm,
    fit_m1a_pca,
    monthly_expanding_folds,
)


class MonthlyFoldTests(unittest.TestCase):
    def test_monthly_folds_expand_only_with_prior_months(self):
        dates = pd.date_range("2020-01-01", "2020-03-31", freq="D").astype(str)
        folds = monthly_expanding_folds(dates)
        self.assertEqual([fold.fold_id for fold in folds], ["2020-02", "2020-03"])
        self.assertEqual(folds[0].train_indices[0], 0)
        self.assertTrue(np.all(folds[0].train_indices < folds[0].test_indices[0]))
        self.assertTrue(np.all(folds[1].train_indices < folds[1].test_indices[0]))
        self.assertEqual(folds[0].train_cutoff, "2020-01-31")
        self.assertEqual(folds[0].test_start, "2020-02-01")

    def test_duplicate_or_unsorted_dates_are_rejected(self):
        with self.assertRaises(ValueError):
            monthly_expanding_folds(["2020-01-01", "2020-01-01"])
        with self.assertRaises(ValueError):
            monthly_expanding_folds(["2020-01-02", "2020-01-01"])


class PCARepresentationTests(unittest.TestCase):
    def test_pca_uses_train_only_and_caps_at_eight_components(self):
        rng = np.random.default_rng(29)
        latent = rng.normal(size=(120, 4))
        loadings = rng.normal(size=(4, 71))
        train = latent @ loadings + rng.normal(scale=0.01, size=(120, 71))
        test_latent = rng.normal(size=(20, 4))
        test = test_latent @ loadings + rng.normal(scale=0.01, size=(20, 71))
        result = fit_m1a_pca(train, test)
        self.assertLessEqual(result.n_components, MAX_PCA_COMPONENTS)
        self.assertGreaterEqual(result.n_components, 1)
        self.assertEqual(result.train_scores.shape, (120, result.n_components))
        self.assertEqual(result.test_scores.shape, (20, result.n_components))
        self.assertGreaterEqual(
            result.explained_variance_ratio,
            PCA_VARIANCE_TARGET - 1e-12
        )

        altered_test = test + 1e6
        second = fit_m1a_pca(train, altered_test)
        np.testing.assert_allclose(result.pca.components_, second.pca.components_)
        np.testing.assert_allclose(result.train_scores, second.train_scores)


    def test_pca_falls_back_to_eight_when_ninety_percent_is_not_reached(self):
        rng = np.random.default_rng(13)
        train = rng.normal(size=(120, 71))
        test = rng.normal(size=(10, 71))
        result = fit_m1a_pca(train, test)
        self.assertEqual(result.n_components, 8)
        self.assertLess(result.explained_variance_ratio, PCA_VARIANCE_TARGET)

    def test_pca_fails_instead_of_silently_using_fewer_than_eight_components(self):
        with self.assertRaises(ValueError):
            fit_m1a_pca(np.ones((7, 71)), np.ones((2, 71)))


class GMMTests(unittest.TestCase):
    def test_registered_gmm_parameters_and_posterior(self):
        rng = np.random.default_rng(11)
        train = np.vstack([
            rng.normal(loc=-2.0, scale=0.4, size=(80, 5)),
            rng.normal(loc=2.0, scale=0.4, size=(80, 5)),
        ])
        test = rng.normal(size=(25, 5))
        result = fit_gmm(train, test, 2)
        self.assertEqual(result.k, 2)
        self.assertEqual(result.model.covariance_type, "diag")
        self.assertEqual(result.model.reg_covar, GMM_REG_COVAR)
        self.assertEqual(result.model.random_state, GMM_RANDOM_STATE)
        self.assertEqual(result.model.n_init, GMM_N_INIT)
        self.assertEqual(result.test_posterior.shape, (25, 2))
        np.testing.assert_allclose(result.test_posterior.sum(axis=1), 1.0, atol=1e-8)

    def test_only_k2_and_k3_are_allowed(self):
        with self.assertRaises(ValueError):
            fit_gmm(np.ones((20, 3)), np.ones((5, 3)), 4)

    def test_empty_oos_partition_returns_empty_posterior(self):
        rng = np.random.default_rng(7)
        train = rng.normal(size=(60, 4))
        result = fit_gmm(train, np.empty((0, 4)), 3)
        self.assertEqual(result.test_posterior.shape, (0, 3))


if __name__ == "__main__":
    unittest.main()
