# scripts/experiments/stock_picking/tests/test_level2_regime.py
import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.level2_regime import (
    HORIZONS,
    REGIMES,
    build_forward_outcomes,
    build_regime_panel,
    run_regime_inference,
)


class Level2RegimeTests(unittest.TestCase):
    def test_regime_warmup_and_strict_historical_threshold(self):
        dates = pd.bdate_range("2020-01-01", periods=400)
        securities = ["AAA", "BBB", "CCC", "DDD"]
        panel = pd.DataFrame([
            {"tradedate": date, "secid": secid}
            for date in dates for secid in securities
        ])
        rng = np.random.default_rng(12)
        returns = rng.normal(0.0002, 0.01, size=(len(dates), len(securities)))
        close = pd.DataFrame(100 * np.exp(np.cumsum(returns, axis=0)), index=dates, columns=securities)
        result = build_regime_panel(panel, close, dates)
        self.assertTrue(result.loc[:259, "regime"].isna().all())
        self.assertTrue(result.loc[260:, "regime"].notna().all())
        expected = result.dispersion_20.iloc[20:260].median()
        self.assertAlmostEqual(result.dispersion_threshold_240.iloc[260], expected)

    def test_forward_returns_use_frozen_formation_date_cohort(self):
        dates = pd.bdate_range("2021-01-01", periods=100)
        panel = pd.DataFrame([
            {"tradedate": dates[10], "secid": "AAA"},
            {"tradedate": dates[10], "secid": "BBB"},
            # BBB is deliberately absent from later PIT membership, but remains
            # part of the frozen formation-date cohort for this outcome.
            {"tradedate": dates[11], "secid": "AAA"},
        ])
        close = pd.DataFrame(
            {"AAA": np.arange(100, 200), "BBB": np.arange(100, 200) * 2.0},
            index=dates,
        )
        result = build_forward_outcomes(panel, close, dates)
        row = result[result.formation_date.eq(dates[10])].iloc[0]
        self.assertAlmostEqual(row.forward_return_5, np.mean([5 / 110, 5 / 220]))
        self.assertEqual(row.forward_valid_n_5, 2)

    def test_regime_inference_tests_four_regime_forward_return_equality(self):
        rows = []
        rng = np.random.default_rng(42)
        shifts = [0.0, 0.002, 0.006, 0.012]
        for horizon in HORIZONS:
            for regime_i, regime in enumerate(REGIMES):
                for i in range(180):
                    rows.append({
                        "formation_date": pd.Timestamp("2010-01-01") + pd.Timedelta(days=len(rows)),
                        "regime": regime,
                        f"forward_return_{horizon}": shifts[regime_i] + rng.normal(0, 0.01),
                        f"forward_coverage_{horizon}": 0.95,
                    })
        summary, estimates, contrasts = run_regime_inference(pd.DataFrame(rows))
        self.assertEqual(len(summary), 3)
        self.assertEqual(len(estimates), 12)
        self.assertEqual(len(contrasts), 18)
        self.assertTrue(summary.sample_ok.all())
        self.assertTrue((summary.omnibus_p_raw < 0.05).all())
        self.assertTrue(set(contrasts.p_holm_6.notna()), {True})

    def test_missing_regime_cell_fails_closed(self):
        rows = []
        for regime in REGIMES[:3]:
            for i in range(120):
                rows.append({
                    "formation_date": pd.Timestamp("2020-01-01") + pd.Timedelta(days=len(rows)),
                    "regime": regime,
                    "forward_return_5": 0.001,
                    "forward_coverage_5": 1.0,
                })
        with self.assertRaisesRegex(ValueError, "All four regimes"):
            from scripts.experiments.stock_picking.level2_regime import _infer_horizon
            _infer_horizon(pd.DataFrame(rows), 5)


if __name__ == "__main__":
    unittest.main()
