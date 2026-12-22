from __future__ import annotations

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.diagnose_m3_support import (
    _fit_status,
)
from scripts.global_macro_research.h6.shared_state.coordinates import MACRO_FEATURES
from scripts.global_macro_research.h6.shared_state.hmm_inputs import fit_hmm_a


class M3PreflightTests(unittest.TestCase):
    def test_early_fold_without_complete_pca_rows_is_recorded_not_raised(self):
        previous = np.eye(2)
        train_raw = pd.DataFrame({"decision_date": ["2010-01-01"]})
        with patch(
            "scripts.global_macro_research.h6.shared_state.diagnose_m3_support.fit_hmm_a",
            side_effect=ValueError("Insufficient complete M0 coordinate rows for PCA"),
        ):
            result = _fit_status(train_raw, previous)

        self.assertEqual(result["status"], "PCA_UNAVAILABLE")
        self.assertIn("Insufficient complete M0 coordinate rows", result["reason"])
        self.assertEqual(result["scores"].shape, (1, 0))
        self.assertIs(result["aligned_components"], previous)
        self.assertIsNone(result["alignment"])

    def test_first_valid_basis_is_not_treated_as_adjacent_fold_comparison(self):
        class FakePCA:
            components_ = np.eye(2)

        class FakeTransform:
            pca = FakePCA()

        scores = np.asarray([[0.0, 0.0], [1.0, 1.0]])
        with (
            patch(
                "scripts.global_macro_research.h6.shared_state.diagnose_m3_support.fit_hmm_a",
                return_value=(FakeTransform(), scores),
            ),
            patch(
                "scripts.global_macro_research.h6.shared_state.diagnose_m3_support._align_factor_basis",
                return_value=(np.eye(2), np.eye(2), {
                    "mean_loading_cosine": 1.0,
                    "minimum_principal_cosine": 1.0,
                }),
            ),
        ):
            result = _fit_status(pd.DataFrame(index=range(2)), None)

        self.assertEqual(result["status"], "FITTED")
        self.assertIsNone(result["alignment"])
        self.assertTrue(np.array_equal(result["aligned_components"], np.eye(2)))

    def test_pca_dimension_change_is_reported_without_alignment(self):
        class FakePCA:
            components_ = np.eye(3)

        class FakeTransform:
            pca = FakePCA()

        scores = np.asarray([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]])
        with patch(
            "scripts.global_macro_research.h6.shared_state.diagnose_m3_support.fit_hmm_a",
            return_value=(FakeTransform(), scores),
        ):
            result = _fit_status(pd.DataFrame(index=range(2)), np.eye(2))

        self.assertEqual(result["status"], "FACTOR_DIMENSION_CHANGE")
        self.assertEqual(result["reason"], "previous=2 components; current=3 components")
        self.assertIsNone(result["alignment"])
        self.assertEqual(result["aligned_components"].shape, (3, 3))

    def test_m3_fixed_pca_dimension_is_eight(self):
        rng = np.random.default_rng(29)
        n_rows = 24
        scaled = pd.DataFrame({
            "complete_model_input": np.ones(n_rows, dtype=bool),
            **{
                f"block__{index}": rng.normal(size=n_rows)
                for index in range(6)
            },
            **{
                f"z__{name}": rng.normal(size=n_rows)
                for name in MACRO_FEATURES
            },
        })
        train_raw = pd.DataFrame(index=range(n_rows))
        with (
            patch(
                "scripts.global_macro_research.h6.shared_state.hmm_inputs.fit_robust_scaler",
                return_value=object(),
            ),
            patch(
                "scripts.global_macro_research.h6.shared_state.hmm_inputs.transform_block_coordinates",
                return_value=scaled,
            ),
        ):
            transform, scores = fit_hmm_a(train_raw, fixed_components=8)

        self.assertEqual(transform.pca.n_components_, 8)
        self.assertEqual(scores.shape, (n_rows, 8))


    def test_fixed_eight_pca_rejects_insufficient_effective_rank(self):
        n_rows = 24
        shared = np.linspace(-1.0, 1.0, n_rows)
        scaled = pd.DataFrame({
            "complete_model_input": np.ones(n_rows, dtype=bool),
            **{
                f"block__{index}": shared * (index + 1)
                for index in range(6)
            },
            **{
                f"z__{name}": shared * (index + 7)
                for index, name in enumerate(MACRO_FEATURES)
            },
        })
        train_raw = pd.DataFrame(index=range(n_rows))
        with (
            patch(
                "scripts.global_macro_research.h6.shared_state.hmm_inputs.fit_robust_scaler",
                return_value=object(),
            ),
            patch(
                "scripts.global_macro_research.h6.shared_state.hmm_inputs.transform_block_coordinates",
                return_value=scaled,
            ),
        ):
            with self.assertRaisesRegex(ValueError, "effective train coordinate rank"):
                fit_hmm_a(train_raw, fixed_components=8)


if __name__ == "__main__":
    unittest.main()
