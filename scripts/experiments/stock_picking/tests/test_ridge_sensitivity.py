from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.portfolio_test import (
    prepare_oos_signals,
    simulate_portfolio,
)
from scripts.experiments.stock_picking.ridge_sensitivity import (
    EXPOSURE_VALUES,
    TOP_N_VALUES,
    run_ridge_sensitivity,
    sensitivity_configurations,
)


def _synthetic_inputs():
    calendar = pd.bdate_range("2020-01-01", periods=45)
    secids = [f"S{i:02d}" for i in range(10)]
    signal_dates = calendar[:4]
    predictions = []
    features = []
    panel = []
    for date_index, date in enumerate(signal_dates):
        fold = f"wf{date_index + 1}"
        for rank, secid in enumerate(secids):
            predictions.append({
                "formation_date": date,
                "secid": secid,
                "horizon": 20,
                "target": "B",
                "fold_id": fold,
                "algorithm": "ridge",
                "prediction": float(10 - rank) + date_index * 0.001,
            })
            features.append({
                "formation_date": date,
                "secid": secid,
                "reference_rs_240_60_rank": float(rank) / 9.0,
            })
            panel.append({"tradedate": date, "secid": secid})
    prices = pd.DataFrame(
        {secid: np.full(len(calendar), 100.0) for secid in secids},
        index=calendar,
    )
    return (
        pd.DataFrame(predictions),
        pd.DataFrame(features),
        pd.DataFrame(panel),
        prices,
        calendar,
    )


class RidgeSensitivityTests(unittest.TestCase):
    def test_grid_has_exactly_eight_variants_and_one_current_baseline(self):
        configs = sensitivity_configurations()
        self.assertEqual(len(configs), 8)
        self.assertEqual({x["top_n"] for x in configs}, set(TOP_N_VALUES))
        self.assertEqual({x["exposure_fraction"] for x in configs}, set(EXPOSURE_VALUES))
        baselines = [x for x in configs if x["is_baseline"]]
        self.assertEqual(
            baselines,
            [{"top_n": 10, "exposure_fraction": 1.0, "is_baseline": True}],
        )

    def test_top5_and_top10_share_oos_signal_dates(self):
        predictions, features, panel, prices, calendar = _synthetic_inputs()
        top5, _, _, meta5 = prepare_oos_signals(
            predictions, features, panel, calendar, top_n=5
        )
        top10, _, _, meta10 = prepare_oos_signals(
            predictions, features, panel, calendar, top_n=10
        )
        self.assertEqual(set(top5), set(top10))
        self.assertEqual(meta5["signal_dates_used"], meta10["signal_dates_used"])
        self.assertTrue(all(len(weights) == 5 for weights in top5.values()))
        self.assertTrue(all(len(weights) == 10 for weights in top10.values()))

    def test_exposure_fraction_scales_new_vintage_allocation(self):
        calendar = pd.bdate_range("2020-01-01", periods=35)
        prices = pd.DataFrame(
            {"AAA": np.full(35, 100.0), "BBB": np.full(35, 100.0)},
            index=calendar,
        )
        signals = {
            calendar[i]: {"AAA": 0.5, "BBB": 0.5}
            for i in range(4)
        }
        full = simulate_portfolio(
            prices, calendar, signals, 0.0, "full", vintage_fraction=1.0
        )
        quarter = simulate_portfolio(
            prices, calendar, signals, 0.0, "quarter", vintage_fraction=0.25
        )
        active = full["signal_entries_due"].gt(0) | full["active_vintages"].gt(0)
        np.testing.assert_allclose(
            quarter.loc[active, "gross_exposure"].to_numpy(),
            full.loc[active, "gross_exposure"].to_numpy() * 0.25,
            atol=1e-10,
        )

    def test_runner_returns_eight_rows_and_current_baseline(self):
        inputs = _synthetic_inputs()
        metrics, paths, metadata = run_ridge_sensitivity(*inputs, cost_bps_per_side=10.0)
        self.assertEqual(len(metrics), 8)
        self.assertEqual(int(metrics["is_baseline"].sum()), 1)
        baseline = metrics.loc[metrics["is_baseline"]].iloc[0]
        self.assertEqual(int(baseline["top_n"]), 10)
        self.assertEqual(float(baseline["exposure_fraction"]), 1.0)
        self.assertEqual(metadata["variant_count"], 8)
        self.assertEqual(paths["strategy"].nunique(), 8)


if __name__ == "__main__":
    unittest.main()
