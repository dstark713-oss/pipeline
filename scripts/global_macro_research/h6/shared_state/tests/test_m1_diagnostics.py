from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.m1_diagnostics import (
    diagnose_gmm_fold,
    distribution_shift_diagnostics,
    kish_effective_sample_size,
    posterior_confidence_diagnostics,
    state_support_diagnostics,
)
from scripts.global_macro_research.h6.shared_state.m1_period_availability import (
    build_period_availability_tables,
    future_target_window_available,
    period_name,
)


class StateSupportDiagnosticsTests(unittest.TestCase):
    def test_kish_ess_is_scale_invariant_and_handles_zero_mass(self):
        weights = np.array([0.9, 0.8, 0.1])
        self.assertAlmostEqual(
            kish_effective_sample_size(weights),
            kish_effective_sample_size(weights * 10.0),
        )
        self.assertEqual(kish_effective_sample_size(np.zeros(3)), 0.0)

    def test_kish_ess_and_occupancy_are_computed_from_train_posterior(self):
        posterior = np.array([
            [0.9, 0.1],
            [0.8, 0.2],
            [0.1, 0.9],
        ])
        result = state_support_diagnostics(posterior).set_index("state_id")

        weights = posterior[:, 0]
        expected_ess = weights.sum() ** 2 / np.square(weights).sum()
        self.assertAlmostEqual(result.loc[0, "posterior_mass_share"], 0.6)
        self.assertEqual(result.loc[0, "hard_occupancy_count"], 2)
        self.assertAlmostEqual(result.loc[0, "hard_occupancy_share"], 2 / 3)
        self.assertAlmostEqual(result.loc[0, "kish_ess"], expected_ess)
        self.assertTrue(bool(result.loc[0, "unsupported_state"]))
        self.assertEqual(result.loc[0, "state_status"], "UNSUPPORTED_STATE")

    def test_unsupported_is_or_of_mass_and_ess_gates(self):
        posterior = np.vstack([
            np.array([[0.10, 0.90]]),
            np.tile(np.array([[0.999, 0.001]]), (99, 1)),
        ])
        result = state_support_diagnostics(posterior).set_index("state_id")
        self.assertFalse(bool(result.loc[0, "unsupported_state"]))
        self.assertTrue(bool(result.loc[1, "unsupported_state"]))
        self.assertIn("POSTERIOR_MASS_BELOW_5_PERCENT", result.loc[1, "unsupported_reasons"])
        self.assertIn("KISH_ESS_BELOW_60", result.loc[1, "unsupported_reasons"])

    def test_invalid_or_non_normalized_posterior_is_rejected(self):
        with self.assertRaises(ValueError):
            state_support_diagnostics(np.array([[0.7, 0.2]]))
        with self.assertRaises(ValueError):
            state_support_diagnostics(np.array([[1.1, -0.1]]))


class PosteriorConfidenceTests(unittest.TestCase):
    def test_registered_low_confidence_thresholds_for_k2_and_k3(self):
        k2 = posterior_confidence_diagnostics(np.array([
            [0.60, 0.40],
            [0.59, 0.41],
            [0.90, 0.10],
        ]))
        self.assertEqual(k2.threshold, 0.60)
        self.assertEqual(k2.low_confidence_count, 1)
        np.testing.assert_array_equal(k2.low_confidence_flags, [False, True, False])
        self.assertAlmostEqual(k2.low_confidence_share, 1 / 3)

        k3 = posterior_confidence_diagnostics(np.array([
            [0.50, 0.25, 0.25],
            [0.49, 0.30, 0.21],
            [0.80, 0.10, 0.10],
        ]))
        self.assertEqual(k3.threshold, 0.50)
        self.assertEqual(k3.low_confidence_count, 1)


class DistributionShiftTests(unittest.TestCase):
    def test_fold_wrapper_combines_support_confidence_and_domain_diagnostics(self):
        train_posterior = np.array([
            [0.9, 0.1],
            [0.8, 0.2],
            [0.1, 0.9],
        ])
        oos_posterior = np.array([
            [0.8, 0.2],
            [0.4, 0.6],
        ])
        result = diagnose_gmm_fold(
            train_posterior,
            oos_posterior,
            np.array([[0.0], [1.0], [2.0]]),
            np.array([[0.5], [10.0]]),
        )
        self.assertEqual(len(result.train_state_support), 2)
        self.assertEqual(result.oos_confidence.low_confidence_count, 0)
        np.testing.assert_array_equal(
            result.distribution_shift.oos_status, ["IN_DOMAIN", "OUT_OF_DOMAIN"]
        )

    def test_ood_threshold_uses_train_loo_q95_and_rms_nearest_distance(self):
        train = np.array([[0.0], [1.0], [2.0], [3.0]])
        oos = np.array([[0.5], [10.0]])
        result = distribution_shift_diagnostics(train, oos)
        self.assertAlmostEqual(result.train_loo_distance_threshold, 1.0)
        np.testing.assert_allclose(result.oos_nearest_train_distances, [0.5, 7.0])
        self.assertEqual(result.out_of_domain_count, 1)
        np.testing.assert_array_equal(result.oos_out_of_domain_flags, [False, True])
        np.testing.assert_array_equal(result.oos_status, ["IN_DOMAIN", "OUT_OF_DOMAIN"])
        self.assertEqual(result.out_of_domain_share, 0.5)
        self.assertEqual(result.coordinate_dimension, 1)

    def test_empty_oos_is_reported_without_inventing_distances(self):
        train = np.array([[0.0, 0.0], [1.0, 1.0]])
        result = distribution_shift_diagnostics(train, np.empty((0, 2)))
        self.assertEqual(result.n_oos, 0)
        self.assertEqual(result.out_of_domain_count, 0)
        self.assertTrue(np.isnan(result.out_of_domain_share))


class PeriodAvailabilityTests(unittest.TestCase):
    def test_period_boundaries_are_fixed(self):
        self.assertEqual(period_name("2019-12-31"), "pre_2020")
        self.assertEqual(period_name("2020-01-01"), "2020_2021")
        self.assertEqual(period_name("2021-12-31"), "2020_2021")
        self.assertEqual(period_name("2022-01-01"), "2022_2023")
        self.assertEqual(period_name("2023-12-31"), "2022_2023")
        self.assertEqual(period_name("2024-01-01"), "2024_onward")

    def test_future_target_availability_requires_h_contiguous_changes(self):
        class Series:
            dates = np.array(
                ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-04",
                 "2020-01-05", "2020-01-06", "2020-01-07"],
                dtype="datetime64[D]",
            )
            changes = np.array([np.nan, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
            segments = np.array([1, 1, 1, 1, 1, 1, 1])
            source_times = np.array([
                "2020-01-01T00:00:00Z", "2020-01-02T00:00:00Z",
                "2020-01-03T00:00:00Z", "2020-01-04T00:00:00Z",
                "2020-01-05T00:00:00Z", "2020-01-06T00:00:00Z",
                "2020-01-07T00:00:00Z",
            ])

        available, end_date = future_target_window_available(Series, "2020-01-01", 5)
        self.assertTrue(available)
        self.assertEqual(end_date, "2020-01-06")

        Series.segments = np.array([1, 1, 1, 2, 2, 2, 2])
        available, end_date = future_target_window_available(Series, "2020-01-01", 5)
        self.assertFalse(available)
        self.assertIsNone(end_date)

    def test_source_observation_after_decision_time_on_same_date_is_future_data(self):
        class Series:
            dates = np.array(
                ["2019-12-31", "2020-01-01", "2020-01-02",
                 "2020-01-03", "2020-01-04", "2020-01-05", "2020-01-06"],
                dtype="datetime64[D]",
            )
            changes = np.array([np.nan, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
            segments = np.array([1, 1, 1, 1, 1, 1, 1])
            source_times = np.array([
                "2019-12-31T23:59:00Z", "2020-01-01T12:00:00Z",
                "2020-01-02T12:00:00Z", "2020-01-03T12:00:00Z",
                "2020-01-04T12:00:00Z", "2020-01-05T12:00:00Z",
                "2020-01-06T12:00:00Z",
            ])

        available, end_date = future_target_window_available(Series, "2020-01-01", 5)
        self.assertTrue(available)
        self.assertEqual(end_date, "2020-01-05")

    def test_period_tables_intersect_model_and_target_availability(self):
        dates = np.array(["2019-12-31", "2020-01-01", "2024-01-01"], dtype="datetime64[D]")
        eligibility = {
            "M1-A": np.array([True, True, False]),
            "M1-B-K2": np.array([True, False, True]),
            "M1-B-K3": np.array([False, False, True]),
        }
        target = pd.DataFrame({
            "decision_date": ["2019-12-31", "2020-01-01", "2024-01-01"],
            "IMOEX__H5": [True, True, True],
            "IMOEX__H20": [False, True, True],
        })
        for instrument in (
            "RGBI", "CNYRUB_TOM", "SP500_INDEX", "NASDAQ100_INDEX",
            "BTCUSDT_SPOT", "ETHUSDT_SPOT", "BRENT_FUT_YAHOO",
            "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO",
        ):
            target[f"{instrument}__H5"] = [False, False, False]
            target[f"{instrument}__H20"] = [False, False, False]

        model, profiles = build_period_availability_tables(dates, eligibility, target)
        pre = model[(model.period == "pre_2020") & (model.branch == "M1-A")].iloc[0]
        self.assertEqual(pre.eligible_model_input_dates, 1)
        profile = profiles[
            (profiles.period == "pre_2020")
            & (profiles.branch == "M1-A")
            & (profiles.instrument_id == "IMOEX")
            & (profiles.horizon == 5)
        ].iloc[0]
        self.assertEqual(profile.potential_profile_observations, 1)


if __name__ == "__main__":
    unittest.main()
