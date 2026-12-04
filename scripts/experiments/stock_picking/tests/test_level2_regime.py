# scripts/experiments/stock_picking/tests/test_level2_regime.py
import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.level2_regime import (
    build_regime_panel,
    pair_oos_metrics,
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
        close = pd.DataFrame(
            100 * np.exp(np.cumsum(returns, axis=0)),
            index=dates, columns=securities,
        )
        result = build_regime_panel(panel, close, dates)
        self.assertTrue(result.loc[:259, "regime"].isna().all())
        self.assertTrue(result.loc[260:, "regime"].notna().all())
        self.assertTrue(set(result.loc[260:, "regime"].unique()).issubset({
            "positive_breadth_high_dispersion",
            "positive_breadth_low_dispersion",
            "negative_breadth_high_dispersion",
            "negative_breadth_low_dispersion",
        }))
        # At t=260 the threshold uses smoothed dispersion observations 20..259.
        expected = result.dispersion_20.iloc[20:260].median()
        self.assertAlmostEqual(result.dispersion_threshold_240.iloc[260], expected)


    def test_threshold_uses_previous_240_valid_smoothed_observations_with_gaps(self):
        dates = pd.bdate_range("2020-01-01", periods=400)
        securities = ["AAA", "BBB", "CCC", "DDD"]
        panel = pd.DataFrame([
            {"tradedate": date, "secid": secid}
            for i, date in enumerate(dates) if i != 50
            for secid in securities
        ])
        rng = np.random.default_rng(77)
        returns = rng.normal(0.0001, 0.01, size=(len(dates), len(securities)))
        close = pd.DataFrame(
            100 * np.exp(np.cumsum(returns, axis=0)),
            index=dates, columns=securities,
        )

        result = build_regime_panel(panel, close, dates)

        # One missing cross-section invalidates 20 smoothed observations,
        # but must not force another 240 consecutive calendar rows of warm-up.
        self.assertTrue(pd.isna(result.dispersion_threshold_240.iloc[278]))
        self.assertTrue(pd.notna(result.dispersion_threshold_240.iloc[279]))
        history = result.loc[:278, "dispersion_20"].dropna().tail(240)
        self.assertEqual(len(history), 240)
        self.assertAlmostEqual(
            result.dispersion_threshold_240.iloc[279],
            history.median(),
        )

    def test_pairing_uses_only_frozen_oos_selector_and_rs(self):
        rows = []
        for fold, date in zip(("wf1", "wf2", "wf3", "wf4"), pd.bdate_range("2021-01-01", periods=4)):
            rows += [
                dict(fold_id=fold, formation_date=date, target="B", horizon=20,
                     algorithm="ridge", feature_spec="combined_all", top10_lift_over_cohort=0.6),
                dict(fold_id=fold, formation_date=date, target="B", horizon=20,
                     algorithm="external_reference", feature_spec="frozen_rs_240_60",
                     top10_lift_over_cohort=0.5),
                dict(fold_id="final_lockbox", formation_date=date, target="B", horizon=20,
                     algorithm="ridge", feature_spec="combined_all", top10_lift_over_cohort=1.0),
            ]
        paired = pair_oos_metrics(pd.DataFrame(rows))
        self.assertEqual(len(paired), 4)
        self.assertTrue(np.allclose(paired.delta, 0.1))
        self.assertEqual(set(paired.fold_id), {"wf1", "wf2", "wf3", "wf4"})

    def test_unmatched_selector_dates_fail_closed(self):
        rows = [
            dict(fold_id="wf1", formation_date="2021-01-01", target="B", horizon=20,
                 algorithm="ridge", feature_spec="combined_all", top10_lift_over_cohort=0.6),
            dict(fold_id="wf2", formation_date="2021-01-04", target="B", horizon=20,
                 algorithm="external_reference", feature_spec="frozen_rs_240_60",
                 top10_lift_over_cohort=0.5),
        ]
        with self.assertRaisesRegex(ValueError, "date sets differ"):
            pair_oos_metrics(pd.DataFrame(rows))

    def test_regime_inference_and_bootstrap_outputs(self):
        rows = []
        rng = np.random.default_rng(42)
        for fi, fold in enumerate(("wf1", "wf2", "wf3", "wf4")):
            dates = pd.bdate_range("2022-01-03", periods=160) + pd.Timedelta(days=fi * 250)
            for i, date in enumerate(dates):
                breadth, dispersion = (i // 40) % 2, (i // 20) % 2
                regime = (
                    "positive_breadth_high_dispersion" if breadth and dispersion else
                    "positive_breadth_low_dispersion" if breadth else
                    "negative_breadth_high_dispersion" if dispersion else
                    "negative_breadth_low_dispersion"
                )
                rows.append(dict(
                    fold_id=fold, formation_date=date,
                    delta=0.01 + 0.004 * breadth - 0.002 * dispersion
                    + 0.003 * breadth * dispersion + rng.normal(0, 0.01),
                    breadth_positive=breadth, dispersion_high=dispersion, regime=regime,
                ))
        model, regimes, contrasts, bootstrap = run_regime_inference(pd.DataFrame(rows))
        self.assertEqual(model["n_oos_dates"], 640)
        self.assertEqual(len(regimes), 4)
        self.assertEqual(len(contrasts), 3)
        self.assertEqual(set(bootstrap.block_length), {120, 240, 300})
        self.assertEqual(len(bootstrap), 21)
        self.assertTrue(model["sample_ok"])


if __name__ == "__main__":
    unittest.main()
