from __future__ import annotations

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_evaluation import (
    BASELINES,
    CHALLENGERS,
    _calendar_blocks,
    MODEL_IDS,
    evaluate_c4_oos,
    exceedance_cluster_count,
    fz0_score,
    holm_adjust,
    nonoverlapping_calendar_block_count,
    paired_moving_block_bootstrap,
    pinball_loss,
)
from scripts.global_macro_research.volatility.data import ASSET_IDS


class Stage3C4ScoringTests(unittest.TestCase):
    def test_pinball_loss_uses_positive_loss_quantile_convention(self):
        actual = np.asarray([2.0, 0.0, 3.0])
        forecast = np.asarray([1.0, 1.0, 2.0])
        result = pinball_loss(actual, forecast, 0.95)
        np.testing.assert_allclose(result, [0.95, 0.05, 0.95])

    def test_fz0_requires_positive_ordered_var_es_and_scores(self):
        result = fz0_score(
            np.asarray([0.0, 3.0]),
            np.asarray([1.0, 1.0]),
            np.asarray([2.0, 2.0]),
        )
        self.assertEqual(result.shape, (2,))
        with self.assertRaises(ValueError):
            fz0_score(np.asarray([1.0]), np.asarray([2.0]), np.asarray([1.0]))

    def test_holm_adjustment_retains_family_slots(self):
        adjusted = holm_adjust([0.01, 0.04, 1.0, 0.03])
        np.testing.assert_allclose(adjusted, [0.04, 0.09, 1.0, 0.09])

    def test_nonoverlapping_calendar_blocks_are_counted_without_wrap(self):
        dates = pd.date_range("2020-01-01", periods=121, freq="D")
        self.assertEqual(nonoverlapping_calendar_block_count(dates), 3)
        self.assertEqual(nonoverlapping_calendar_block_count(dates[:40]), 1)

    def test_exceedance_clusters_require_h_nonbreach_origins(self):
        flags = np.asarray([True, False, False, False, False, True, False, False, False, False, False, True])
        self.assertEqual(exceedance_cluster_count(flags, horizon=5), 2)

    def test_paired_bootstrap_is_deterministic_and_does_not_wrap(self):
        dates = pd.date_range("2020-01-01", periods=1_281, freq="D")
        values = np.ones(len(dates), dtype=float) * 0.2
        kwargs = dict(repetitions=80, seed=29)
        first = paired_moving_block_bootstrap(dates.to_numpy(), values, **kwargs)
        second = paired_moving_block_bootstrap(dates.to_numpy(), values, **kwargs)
        self.assertEqual(first.status, "OK")
        self.assertEqual(first.p_one_sided, second.p_one_sided)
        self.assertAlmostEqual(first.ci_lower, 0.2)
        self.assertAlmostEqual(first.ci_upper, 0.2)
        self.assertGreaterEqual(first.eligible_moving_blocks, 2)

    def test_moving_blocks_do_not_wrap_last_observations_to_first(self):
        dates = pd.date_range("2020-01-01", periods=100, freq="D")
        blocks = _calendar_blocks(dates.to_numpy(), 40)
        self.assertTrue(blocks)
        for block in blocks:
            selected = dates[block]
            self.assertLess((selected.max() - selected.min()).days, 40)
            self.assertTrue(np.all(np.diff(selected.to_numpy()).astype("timedelta64[D]").astype(int) >= 0))

    def test_bootstrap_insufficient_support_is_explicit(self):
        dates = pd.date_range("2020-01-01", periods=300, freq="D")
        result = paired_moving_block_bootstrap(
            dates.to_numpy(), np.ones(len(dates)), repetitions=20
        )
        self.assertEqual(result.status, "INSUFFICIENT")
        self.assertEqual(result.p_one_sided, 1.0)


def _synthetic_forecasts() -> pd.DataFrame:
    dates = pd.date_range("2019-01-01", periods=1_281, freq="D")
    records = []
    for iid in ASSET_IDS:
        for horizon in (5, 20):
            for i, date in enumerate(dates):
                # Approximately nominal 5% breaches against the common -2% lower-return VaR.
                target = -0.04 if i % 20 == 0 else 0.001
                for model in MODEL_IDS:
                    records.append({
                        "decision_date": date,
                        "instrument_id": iid,
                        "horizon": horizon,
                        "model": model,
                        "status": "OK",
                        "var_lower": -0.02,
                        "es_lower": -0.03,
                        "target_return": target,
                    })
    return pd.DataFrame.from_records(records)


class Stage3C4EvaluationTests(unittest.TestCase):
    def test_fixed_comparison_and_calibration_families_are_complete(self):
        result = evaluate_c4_oos(_synthetic_forecasts(), bootstrap_repetitions=20)
        self.assertEqual(len(result["comparisons"]), 120)
        self.assertEqual(len(result["calibration"]), 60)
        self.assertEqual(len(result["model_metrics"]), 100)
        self.assertEqual(len(result["verdicts"]), 60)
        self.assertTrue(result["calibration"]["status"].eq("OK").all())
        pot_h20 = result["verdicts"].loc[
            result["verdicts"]["model"].eq("POT_GPD")
            & result["verdicts"]["horizon"].eq(20)
        ]
        self.assertTrue(pot_h20["verdict"].eq("INSUFFICIENT").all())
        non_pot = result["verdicts"].loc[
            ~(
                result["verdicts"]["model"].eq("POT_GPD")
                & result["verdicts"]["horizon"].eq(20)
            )
        ]
        self.assertTrue(non_pot["verdict"].eq("KILLED").all())
        pot_h20_comparisons = result["comparisons"].loc[
            result["comparisons"]["challenger"].eq("POT_GPD")
            & result["comparisons"]["horizon"].eq(20)
        ]
        self.assertFalse(pot_h20_comparisons["support_ok"].any())
        self.assertTrue(pot_h20_comparisons["p_one_sided_raw"].eq(1.0).all())

    def test_insufficient_temporal_support_skips_bootstrap_for_fixed_families(self):
        frame = _synthetic_forecasts()
        frame = frame.loc[frame["decision_date"] < pd.Timestamp("2019-02-01")].copy()
        with patch("scripts.global_macro_research.stage3_c4_evaluation.paired_moving_block_bootstrap") as bootstrap:
            result = evaluate_c4_oos(frame, bootstrap_repetitions=9_999)
        bootstrap.assert_not_called()
        self.assertEqual(len(result["comparisons"]), 120)
        self.assertEqual(len(result["calibration"]), 60)
        self.assertTrue(result["comparisons"]["p_one_sided_raw"].eq(1.0).all())
        self.assertTrue(result["calibration"]["p_one_sided_raw"].eq(1.0).all())

    def test_evaluator_rejects_duplicate_forecast_keys(self):
        frame = _synthetic_forecasts().iloc[:5].copy()
        frame = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
        with self.assertRaises(ValueError):
            evaluate_c4_oos(frame, bootstrap_repetitions=10)

    def test_fixed_model_registry_is_the_approved_five(self):
        self.assertEqual(len(MODEL_IDS), 5)
        self.assertEqual(len(BASELINES), 2)
        self.assertEqual(len(CHALLENGERS), 3)


if __name__ == "__main__":
    unittest.main()
