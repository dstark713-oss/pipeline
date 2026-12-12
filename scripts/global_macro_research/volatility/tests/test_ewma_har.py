from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.volatility.compare_ewma_har import (
    _holm, _moving_block_test, _paired_rows, compare_predictions,
)


class EWMAvsHARTests(unittest.TestCase):
    def make_predictions(self, n_dates: int = 120) -> pd.DataFrame:
        rows = []
        dates = pd.date_range("2021-01-01", periods=n_dates, freq="D")
        for wf in ("expanding", "rolling_5y"):
            for horizon in (5, 20):
                for i, date in enumerate(dates):
                    actual = 0.005 + (i % 7) * 0.001
                    forecasts = {
                        "EWMA_0_94": actual * 0.80,
                        "HAR_RV": actual * 1.10,
                    }
                    for model, forecast in forecasts.items():
                        rows.append({
                            "decision_date": date, "instrument_id": "TEST",
                            "horizon": horizon, "wf_scheme": wf, "model": model,
                            "actual_rv": actual, "forecast_rv": forecast,
                            "forecast_status": "OK",
                        })
        return pd.DataFrame(rows)

    def test_pairing_uses_common_date_instrument_and_valid_forecasts(self):
        frame = self.make_predictions()
        mask = (
            frame.decision_date.eq(pd.Timestamp("2021-01-05"))
            & frame.model.eq("HAR_RV")
            & frame.horizon.eq(5)
            & frame.wf_scheme.eq("expanding")
        )
        frame.loc[mask, "forecast_status"] = "HAR_FIT_FAILED"
        paired = _paired_rows(frame, 5, "expanding")
        self.assertEqual(len(paired), 119)
        self.assertFalse(paired.decision_date.eq(pd.Timestamp("2021-01-05")).any())

    def test_direct_comparison_is_reproducible_and_holm_adjusts_two_horizons(self):
        frame = self.make_predictions()
        result_a = compare_predictions(frame, repetitions=120, seed=77)
        result_b = compare_predictions(frame, repetitions=120, seed=77)
        self.assertEqual(len(result_a), 4)
        np.testing.assert_allclose(
            result_a.delta_qlike_ewma_minus_har,
            result_b.delta_qlike_ewma_minus_har,
        )
        primary = result_a.loc[result_a.wf_scheme.eq("expanding")]
        self.assertTrue((primary.delta_qlike_ewma_minus_har > 0).all())
        self.assertTrue(primary.holm_p_primary_two_horizons.notna().all())
        self.assertTrue((primary.n_matched_rows == 120).all())

    def test_holm_two_test_family(self):
        adjusted = _holm([0.01, 0.04])
        self.assertAlmostEqual(adjusted[0], 0.02)
        self.assertAlmostEqual(adjusted[1], 0.04)

    def test_bootstrap_requires_two_full_blocks(self):
        paired = self.make_predictions(60)
        matched = _paired_rows(paired, 5, "expanding")
        with self.assertRaisesRegex(ValueError, "at least 80 unique dates"):
            _moving_block_test(matched, repetitions=100)


if __name__ == "__main__":
    unittest.main()
