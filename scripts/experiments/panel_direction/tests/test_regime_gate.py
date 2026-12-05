import unittest
import numpy as np
import pandas as pd

from scripts.experiments.panel_direction.regime_gate import (
    build_panel_state,
    run_trend_volatility_test,
    _block_bootstrap,
)


class TrendVolatilityGateTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.bdate_range("2010-01-01", periods=1800)

    def test_threshold_uses_only_previous_756_sessions(self):
        rng = np.random.default_rng(10)
        ratio = pd.Series(rng.uniform(0.5, 1.5, len(self.dates)), index=self.dates)
        returns = pd.Series(rng.normal(0.0002, 0.01, len(self.dates)), index=self.dates)
        base = build_panel_state(returns, ratio)
        changed = ratio.copy()
        changed.iloc[1200:] = 100.0
        altered = build_panel_state(returns, changed)
        pd.testing.assert_series_equal(
            base.loc[base.date.eq(self.dates[1199]), "prior_v20_60_q80"].reset_index(drop=True),
            altered.loc[altered.date.eq(self.dates[1199]), "prior_v20_60_q80"].reset_index(drop=True),
        )

    def test_state_rule_and_warmup(self):
        ratio = pd.Series(1.0, index=self.dates)
        returns = pd.Series(0.001, index=self.dates)
        ratio.iloc[900] = 3.0
        returns.iloc[900] = -0.02
        states = build_panel_state(returns, ratio)
        self.assertTrue(states.state.iloc[:756].isna().all())
        self.assertEqual(states.state.iloc[1000], "risk_on")
        self.assertEqual(states.state.iloc[900], "risk_off")
        self.assertTrue(states.signal_available.iloc[900])

    def test_rejects_misaligned_or_duplicate_indexes(self):
        r = pd.Series(0.001, index=self.dates)
        v = pd.Series(1.0, index=self.dates[1:])
        with self.assertRaises(ValueError):
            build_panel_state(r, v)
        dup = pd.DatetimeIndex(list(self.dates[:-1]) + [self.dates[-2]])
        with self.assertRaises(ValueError):
            build_panel_state(pd.Series(0.001, index=dup), pd.Series(1.0, index=dup))

    def test_positive_effect_and_bootstrap_determinism(self):
        rng = np.random.default_rng(42)
        n = 2200
        dates = pd.bdate_range("2010-01-01", periods=n)
        # Exogenous state process with long enough history for the frozen threshold.
        ratio = pd.Series(rng.lognormal(0, 0.15, n), index=dates)
        panel_r = pd.Series(rng.normal(0.0002, 0.008, n), index=dates)
        states = build_panel_state(panel_r, ratio)
        state_on = states.state.eq("risk_on").to_numpy()
        future = rng.normal(-0.0001, 0.006, n) + state_on * 0.003
        targets = pd.DataFrame({
            "date": dates,
            "horizon": 20,
            "target_date": dates + pd.offsets.BDay(20),
            "target_return": future,
            "coverage": 0.98,
        })
        result = run_trend_volatility_test(states, targets, bootstrap_replicates=100)
        self.assertGreater(result["primary"]["delta"], 0)
        self.assertEqual(result["metadata"]["horizon"], 20)
        self.assertEqual(len(result["timeline"]), len(states))
        a = _block_bootstrap(result["timeline"], 60, replicates=100, seed=7)
        b = _block_bootstrap(result["timeline"], 60, replicates=100, seed=7)
        self.assertEqual(a, b)

    def test_rejects_non_h20_targets(self):
        states = pd.DataFrame({
            "date": self.dates, "trend20": 0.01, "v20_60": 1.0,
            "prior_v20_60_q80": 1.2, "state": "risk_on", "signal_available": True,
        })
        targets = pd.DataFrame({
            "date": self.dates, "horizon": 5,
            "target_date": self.dates + pd.offsets.BDay(5),
            "target_return": 0.01, "coverage": 1.0,
        })
        with self.assertRaises(ValueError):
            run_trend_volatility_test(states, targets, bootstrap_replicates=100)


if __name__ == "__main__":
    unittest.main()
