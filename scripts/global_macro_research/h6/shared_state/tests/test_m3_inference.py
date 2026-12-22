from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.m3_inference import build_m3_confirmatory_tests
from scripts.global_macro_research.h6.shared_state.m3_walk_forward import (
    _align_factor_basis,
    _predict_profiles,
)


class M3InferenceTests(unittest.TestCase):
    def test_adjacent_factor_basis_rotation_is_aligned(self):
        rng = np.random.default_rng(20261223)
        previous, _ = np.linalg.qr(rng.normal(size=(8, 8)))
        current_rotation, _ = np.linalg.qr(rng.normal(size=(8, 8)))
        current = current_rotation @ previous
        rotation, aligned, diagnostics = _align_factor_basis(previous, current)
        self.assertTrue(np.allclose(aligned, previous, atol=1e-10))
        self.assertTrue(np.allclose(rotation @ current, previous, atol=1e-10))
        self.assertAlmostEqual(diagnostics["minimum_principal_cosine"], 1.0, places=10)

    def test_factor_basis_dimension_change_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "incompatible PCA factor dimensions"):
            _align_factor_basis(np.eye(3), np.eye(2))

    def test_exact_20_joint_factor_hypotheses_and_hac_lags(self):
        rng = np.random.default_rng(20261223)
        n = 520
        x0 = rng.normal(size=n)
        x1 = rng.normal(size=n)
        frame = pd.DataFrame({
            "fold_id": "2021-01",
            "decision_index": np.arange(n),
            "decision_date": pd.date_range("2021-01-01", periods=n).astype(str),
            "m3__factor_0": x0,
            "m3__factor_1": x1,
        })
        for iid in TARGET_IDS:
            for horizon in (5, 20):
                frame[f"{iid}__H{horizon}"] = (
                    0.1 * x0 - 0.05 * x1 + rng.normal(size=n)
                )
        baselines = {
            ("2021-01", iid, horizon): 0.0
            for iid in TARGET_IDS for horizon in (5, 20)
        }
        result = build_m3_confirmatory_tests(frame, baselines)
        self.assertEqual(len(result), 20)
        self.assertEqual(result.test_id.nunique(), 20)
        self.assertTrue((result[result.horizon == 5].hac_lag == 4).all())
        self.assertTrue((result[result.horizon == 20].hac_lag == 19).all())
        self.assertTrue((result.degrees_of_freedom == 2).all())

    def test_profile_predictions_flag_out_of_domain_without_dropping_prediction(self):
        frame = pd.DataFrame({
            "fold_id": ["2022-01", "2022-01"],
            "decision_date": ["2022-01-01", "2022-01-02"],
            "decision_index": [0, 1],
            "period": ["2020_2021", "2020_2021"],
            "m3__factor_0": [0.0, 3.0],
            "m3__factor_1": [0.0, 0.0],
        })
        fits = {}
        for iid in TARGET_IDS:
            for horizon in (5, 20):
                fits[(iid, horizon)] = {
                    "status": "FITTED",
                    "baseline": 0.0,
                    "n_train": 100,
                    "train_period_support": {
                        "pre_2020": 100, "2020_2021": 100,
                        "2022_2023": 100, "2024_onward": 100,
                    },
                    "models": {
                        q: {"intercept": 0.0, "coef": np.array([1.0, 0.5])}
                        for q in (0.25, 0.50, 0.75)
                    },
                    "train_min": np.array([-1.0, -1.0]),
                    "train_max": np.array([1.0, 1.0]),
                }
        result = _predict_profiles(frame, fits, ["m3__factor_0", "m3__factor_1"])
        selected = result[(result.instrument_id == TARGET_IDS[0]) & (result.horizon == 5)]
        self.assertEqual(selected.status.tolist(), ["OK", "OUT_OF_DOMAIN"])
        self.assertTrue(np.isfinite(selected.q50).all())
        self.assertTrue(selected.actual.isna().all())
        self.assertEqual(selected.out_of_domain.tolist(), [False, True])


if __name__ == "__main__":
    unittest.main()
