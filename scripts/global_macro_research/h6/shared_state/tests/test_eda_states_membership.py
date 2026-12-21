from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.eda_states_membership import (
    fit_membership_transform, transform_memberships,
)
from scripts.global_macro_research.h6.shared_state.eda_states_design import (
    build_eda_design_matrix, design_feature_names, build_incremental_hmm_design,
)


def raw_frame(n=30):
    data = {"decision_date": pd.date_range("2024-01-01", periods=n).astype(str)}
    for j, iid in enumerate(TARGET_IDS):
        data[f"{iid}__tail_scale_63"] = np.linspace(.001, .1, n) + j * .0001
        data[f"{iid}__abs_return_persistence_126"] = np.linspace(-.2, .5, n) + j * .001
    return pd.DataFrame(data)


class EDAStatesMembershipTests(unittest.TestCase):
    def test_train_only_ecdf_and_out_of_range_saturation(self):
        train = raw_frame(20)
        transform = fit_membership_transform(train)
        oos = raw_frame(2)
        for iid in TARGET_IDS:
            oos.loc[0, f"{iid}__tail_scale_63"] = -1.0
            oos.loc[0, f"{iid}__abs_return_persistence_126"] = -1.0
            oos.loc[1, f"{iid}__tail_scale_63"] = 10.0
            oos.loc[1, f"{iid}__abs_return_persistence_126"] = 10.0
        result = transform_memberships(oos, transform)
        for iid in TARGET_IDS:
            self.assertEqual(result.loc[0, f"{iid}__u"], 0.0)
            self.assertEqual(result.loc[1, f"{iid}__u"], 1.0)
            self.assertTrue(result.loc[0, f"{iid}__tail_below_train_range"])
            self.assertTrue(result.loc[1, f"{iid}__tail_above_train_range"])

    def test_k2_k3_weights_sum_to_one_and_are_monotone(self):
        train = raw_frame(30)
        transform = fit_membership_transform(train)
        result = transform_memberships(train, transform)
        for iid in TARGET_IDS:
            for k, categories in ((2, ("low", "high")), (3, ("low", "mid", "high"))):
                matrix = result[[f"{iid}__K{k}__w_{c}" for c in categories]].to_numpy()
                np.testing.assert_allclose(matrix.sum(axis=1), 1.0, atol=1e-10)
                self.assertTrue(np.all((matrix >= 0) & (matrix <= 1)))
            high = result[f"{iid}__K2__w_high"].to_numpy()
            self.assertTrue(np.all(np.diff(high) >= 0))

    def test_design_has_fixed_coordinates_and_excludes_hard_labels(self):
        result = transform_memberships(raw_frame(), fit_membership_transform(raw_frame()))
        design = build_eda_design_matrix(result, 3)
        self.assertEqual(len(design_feature_names(3)), 20)
        self.assertEqual(len([c for c in design if c.startswith("src__")]), 20)
        self.assertFalse(any("hard_label" in c for c in design.columns))

    def test_empty_train_reference_marks_membership_unavailable(self):
        frame = raw_frame(5)
        for iid in TARGET_IDS:
            frame[f"{iid}__tail_scale_63"] = np.nan
            frame[f"{iid}__abs_return_persistence_126"] = np.nan
        transform = fit_membership_transform(frame)
        result = transform_memberships(raw_frame(2), transform)
        for iid in TARGET_IDS:
            self.assertFalse(result[f"{iid}__membership_available"].any())
            self.assertTrue(result[f"{iid}__K2__w_high"].isna().all())

    def test_missing_source_membership_preserves_row_and_column_positions(self):
        frame = raw_frame(12)
        transform = fit_membership_transform(frame)
        transformed = transform_memberships(frame, transform)
        transformed.loc[3, f"{TARGET_IDS[0]}__tail_scale_63"] = np.nan
        transformed.loc[3, f"{TARGET_IDS[0]}__K2__w_high"] = np.nan
        design = build_eda_design_matrix(transformed, 2)
        self.assertEqual(len(design), len(frame))
        self.assertFalse(bool(design.loc[3, "design_available"]))
        self.assertEqual(list(design_feature_names(2)), [c for c in design if c.startswith("src__")])

    def test_future_hmm_design_contains_eda_baseline_and_k_minus_one_posterior_terms(self):
        frame = raw_frame(8)
        transformed = transform_memberships(frame, fit_membership_transform(frame))
        posterior = np.tile(np.asarray([[.2, .3, .5]]), (len(frame), 1))
        design = build_incremental_hmm_design(transformed, 3, posterior)
        self.assertEqual(len([c for c in design if c.startswith("src__")]), 20)
        self.assertEqual(len([c for c in design if c.startswith("hmm__posterior_state_")]), 2)
        self.assertTrue(design["design_available"].all())


if __name__ == "__main__":
    unittest.main()
