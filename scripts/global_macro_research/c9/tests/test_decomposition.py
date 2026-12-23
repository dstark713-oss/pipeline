from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.c9.config import FACTOR_IDS
from scripts.global_macro_research.c9.decomposition import expanding_ols_decomposition
from scripts.global_macro_research.c9.validation import validate_real_data_ols


class ExpandingOLSDecompositionTests(unittest.TestCase):
    def _frame(self, n=520, seed=17, collinear=False):
        rng = np.random.default_rng(seed)
        x = rng.normal(size=(n, 4))
        if collinear:
            x[:, 3] = 2.0 * x[:, 0]
        beta = np.asarray([0.7, -0.3, 0.2, 0.5])
        noise = rng.normal(scale=0.01, size=n)
        y = 0.0015 + x @ beta + noise
        frame = pd.DataFrame(x, columns=FACTOR_IDS)
        frame["target_return"] = y
        frame["decision_date"] = pd.date_range("2020-01-01", periods=n).astype(str)
        frame["interval_start_date"] = pd.date_range("2019-12-31", periods=n).astype(str)
        frame["interval_end_date"] = frame["decision_date"]
        return frame, x, y

    def test_current_observation_is_excluded_from_its_own_fit(self):
        frame, x, y = self._frame()
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        first = result.iloc[504]
        self.assertEqual(first["training_observations"], 504)
        direct = np.linalg.lstsq(
            np.column_stack([np.ones(504), x[:504]]), y[:504], rcond=None
        )[0]
        actual = np.asarray([first[f"beta_{factor}"] for factor in FACTOR_IDS])
        np.testing.assert_allclose(actual, direct[1:], rtol=1e-8, atol=1e-8)
        self.assertAlmostEqual(first["intercept"], direct[0], places=8)
        self.assertEqual(first["status"], "OK")

    def test_factor_plus_residual_reconstructs_target_and_intercept_is_residual(self):
        frame, _, _ = self._frame()
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        valid = result.loc[result["status"].eq("OK")]
        np.testing.assert_allclose(
            valid["factor_component"] + valid["residual_component"],
            valid["target_return"], rtol=0, atol=1e-12,
        )
        row = valid.iloc[0]
        self.assertAlmostEqual(
            row["residual_component"],
            row["target_return"] - row["factor_component"],
            places=12,
        )
        self.assertNotEqual(row["intercept"], 0.0)

    def test_insufficient_history_is_explicit_and_not_fitted(self):
        frame, _, _ = self._frame(n=100)
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        self.assertTrue(result["status"].eq("INSUFFICIENT_HISTORY").all())
        self.assertTrue(result["factor_component"].isna().all())

    def test_rank_deficiency_is_not_silently_regularized(self):
        frame, _, _ = self._frame(collinear=True)
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        self.assertEqual(result.iloc[504]["status"], "RANK_DEFICIENT")
        self.assertTrue(np.isnan(result.iloc[504]["factor_component"]))

    def test_condition_number_gate_is_applied(self):
        frame, _, _ = self._frame()
        result = expanding_ols_decomposition(
            frame, "TEST", min_history=504, max_condition_number=1.01
        )
        self.assertEqual(result.iloc[504]["status"], "CONDITION_NUMBER_EXCEEDED")

    def test_real_data_checkpoint_validator_matches_direct_lstsq(self):
        frame, _, _ = self._frame(n=530)
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        checks = validate_real_data_ols(frame, result, "TEST")
        self.assertEqual(len(checks), 3)
        self.assertTrue(all(check["status"] == "PASS" for check in checks))
        self.assertEqual(
            [check["training_observations"] for check in checks],
            [504, 517, 529],
        )

    def test_expanding_coefficients_match_direct_ols_at_later_checkpoint(self):
        frame, x, y = self._frame(n=530)
        result = expanding_ols_decomposition(frame, "TEST", min_history=504)
        row = result.iloc[520]
        direct = np.linalg.lstsq(
            np.column_stack([np.ones(520), x[:520]]), y[:520], rcond=None
        )[0]
        actual = np.asarray([row[f"beta_{factor}"] for factor in FACTOR_IDS])
        np.testing.assert_allclose(actual, direct[1:], rtol=1e-8, atol=1e-8)


if __name__ == "__main__":
    unittest.main()
