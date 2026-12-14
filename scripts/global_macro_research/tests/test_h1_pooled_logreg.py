from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h1_pooled_logreg import (
    ASSET_IDS, build_model_panel, cutoff_tie, evaluate, percentile_rank, training_dates_for_month,
)


class H1PooledLogRegTests(unittest.TestCase):
    def raw(self, dates, future=None, rs20=None, rs60=None):
        rows = []
        labels = dict(zip(ASSET_IDS, ["IMOEX", "BTC", "ETH", "NASDAQ100", "SP500",
                                      "COPPER", "BRENT", "GOLD", "RGBI", "CNYRUB"]))
        for j, date in enumerate(pd.to_datetime(dates)):
            y = np.asarray(future[j] if future is not None else np.arange(10), float)
            a = np.asarray(rs20[j] if rs20 is not None else np.arange(10), float)
            b = np.asarray(rs60[j] if rs60 is not None else np.arange(10)[::-1], float)
            for i, iid in enumerate(ASSET_IDS):
                rows.append({
                    "decision_date": date, "instrument_id": iid, "feature_eligible": True,
                    "rs20": a[i], "rs60": b[i], "future_return_h20": y[i],
                    "source_close_date": date - pd.Timedelta(days=1),
                    "target_end_close_date_h20": date + pd.Timedelta(days=20),
                })
        return pd.DataFrame(rows)

    def test_percentile_formula_and_average_ties(self):
        x = np.array([1, 1, 2, 3, 4, 5, 6, 7, 8, 9], float)
        expected = np.array([0.5/9, 0.5/9, 2/9, 3/9, 4/9, 5/9, 6/9, 7/9, 8/9, 1])
        np.testing.assert_allclose(percentile_rank(x), expected)

    def test_top_five_labels_and_cutoff_tie_exclusion(self):
        dates = ["2020-01-02", "2020-01-03"]
        values = [np.arange(10), np.array([0, 1, 2, 3, 4, 4, 6, 7, 8, 9])]
        panel = build_model_panel(self.raw(dates, future=values))
        first = panel.loc[panel.decision_date.eq(pd.Timestamp(dates[0]))]
        second = panel.loc[panel.decision_date.eq(pd.Timestamp(dates[1]))]
        self.assertEqual(int(first.target_top5.sum()), 5)
        self.assertEqual(int((first.target_top5 == 0).sum()), 5)
        self.assertTrue(second.target_top5.isna().all())

    def test_h20_maturity_purge(self):
        dates = pd.date_range("2020-01-01", periods=5, freq="MS")
        panel = build_model_panel(self.raw(dates))
        train = training_dates_for_month(panel, pd.Timestamp("2020-05-01"))
        # April 1 + 20 days is matured before May 1; May is not in the training window.
        self.assertEqual(set(train.decision_date.unique()), set(pd.to_datetime(dates[:4])))

    def test_rank_ic_retained_when_score_cutoff_tied(self):
        panel = build_model_panel(self.raw(["2025-01-02"]))
        # evaluate() expects calibrated probability-scale predictions because
        # it also computes LogLoss/Brier. Keep the 5th/6th score cutoff tied.
        # Assign by instrument ID, then verify the exact cross-section that
        # evaluate() will consume. The tie is deliberately at ranks 5 and 6.
        score_by_id = dict(zip(ASSET_IDS, [0.95, 0.85, 0.75, 0.65, 0.55,
                                           0.55, 0.35, 0.25, 0.15, 0.05]))
        panel["score_logreg"] = panel["instrument_id"].map(score_by_id)
        ordered_scores = panel.set_index("instrument_id").reindex(ASSET_IDS)["score_logreg"].to_numpy(float)
        self.assertTrue(cutoff_tie(ordered_scores))
        self.assertTrue(np.all((ordered_scores >= 0.0) & (ordered_scores <= 1.0)))
        panel["train_prevalence"] = 0.5
        daily, proper, instrument, class_diagnostics = evaluate(panel)
        self.assertEqual(len(daily), 1)
        self.assertTrue(np.isfinite(daily.iloc[0].rank_ic_delta))
        self.assertTrue(np.isnan(daily.iloc[0].top5_all_delta))
        self.assertEqual(proper["n_dates"], 1)
        self.assertEqual(len(instrument), 10)
        self.assertGreater(len(class_diagnostics), 0)


if __name__ == "__main__":
    unittest.main()
