from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.c9.component_eda import analyze_components
from scripts.global_macro_research.c9.config import FACTOR_IDS, TARGET_IDS


def fixture(n=300):
    rng = np.random.default_rng(42)
    rows = []
    for target in TARGET_IDS:
        factor = rng.normal(0, .01, n)
        residual = rng.normal(0, .015, n)
        for i in range(n):
            row = {
                "target_id": target,
                "interval_end_date": str(pd.Timestamp("2020-01-01") + pd.Timedelta(days=i)),
                "target_return": factor[i] + residual[i],
                "factor_component": factor[i],
                "residual_component": residual[i],
                "condition_number": 1.5 + .01 * (i % 5),
                "status": "OK",
            }
            for j, name in enumerate(FACTOR_IDS):
                row[f"beta_{name}"] = (j + 1) * .1 + rng.normal(0, .01)
            rows.append(row)
    return pd.DataFrame(rows)


class ComponentEDATests(unittest.TestCase):
    def test_expected_diagnostic_tables_and_stream_counts(self):
        result = analyze_components(fixture())
        self.assertEqual(set(result), {
            "stream_summary", "annual_stability", "rolling_stability",
            "rolling_summary", "component_relationships", "coefficient_stability",
            "coefficient_annual_stability",
        })
        self.assertEqual(len(result["stream_summary"]), 4)
        self.assertEqual(len(result["component_relationships"]), 2)
        self.assertEqual(len(result["coefficient_stability"]), 8)
        self.assertEqual(len(result["coefficient_annual_stability"]), 8)
        self.assertTrue((result["stream_summary"]["n"] == 300).all())

    def test_variance_identity(self):
        result = analyze_components(fixture())
        errors = result["component_relationships"]["variance_identity_error"].to_numpy()
        np.testing.assert_allclose(errors, 0, atol=1e-14, rtol=0)

    def test_rejects_missing_columns_and_no_successful_rows(self):
        frame = fixture().drop(columns=["beta_SP500_INDEX"])
        with self.assertRaises(ValueError):
            analyze_components(frame)
        frame = fixture()
        frame["status"] = "INSUFFICIENT_HISTORY"
        with self.assertRaises(ValueError):
            analyze_components(frame)


if __name__ == "__main__":
    unittest.main()
