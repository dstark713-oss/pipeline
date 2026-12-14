from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.global_macro_research.h1_pooled_rs import (
    ASSET_IDS, _feature_and_target, annual_summary, block_bootstrap_mean,
    evaluate_dates, holm,
)


class H1PooledRSTests(unittest.TestCase):
    def test_holm_fixed_family(self):
        raw = [0.001, 0.02, 0.03, 0.04, 0.05, 0.06]
        adjusted = holm(raw, family_size=6)
        self.assertEqual(len(adjusted), 6)
        self.assertTrue(all(a >= p for a, p in zip(adjusted, raw)))
        self.assertEqual(adjusted[0], 0.006)

    def test_block_bootstrap_is_deterministic_and_detects_positive_mean(self):
        x = np.full(240, 0.25)
        a = block_bootstrap_mean(x, repetitions=300, block=20, seed=7)
        b = block_bootstrap_mean(x, repetitions=300, block=20, seed=7)
        self.assertEqual(a, b)
        self.assertGreater(a["mean"], 0)
        self.assertGreater(a["ci95_low"], 0)
        self.assertLess(a["p_one_sided"], 0.02)

    def test_evaluation_computes_top5_spreads_and_excludes_cutoff_ties(self):
        rows = []
        date = pd.Timestamp("2025-01-02")
        for i, iid in enumerate(ASSET_IDS):
            rows.append({
                "decision_date": date, "instrument_id": iid,
                "feature_eligible": True, "rs20": float(10 - i),
                "rs60": float(10 - i),
                "future_return_h5": float(10 - i),
                "future_return_h20": float(10 - i),
            })
        daily, coverage = evaluate_dates(pd.DataFrame(rows))
        self.assertEqual(len(daily), 2)
        h5 = daily.loc[daily.horizon.eq(5)].iloc[0]
        self.assertGreater(h5["rs20_top5_all_spread"], 0)
        self.assertGreater(h5["rs20_top5_bottom5_spread"], 0)
        self.assertEqual(h5["top5_hit_rate"], 1.0)
        self.assertEqual(len(coverage), 2)

        tied = pd.DataFrame(rows)
        tied.loc[tied.instrument_id.eq(ASSET_IDS[5]), "rs20"] = 6.0
        tied_daily, _ = evaluate_dates(tied)
        tied_h5 = tied_daily.loc[tied_daily.horizon.eq(5)].iloc[0]
        self.assertTrue(bool(tied_h5["rs20_cutoff_tie"]))
        self.assertTrue(np.isnan(tied_h5["rs20_top5_all_spread"]))

    def test_feature_target_panel_uses_strict_prior_and_continuity(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "decision.sqlite"
            conn = sqlite3.connect(db)
            conn.executescript("""
                CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE features (
                    decision_date TEXT, instrument_id TEXT, feature_status TEXT,
                    source_observation_date TEXT, feature_age_days INTEGER,
                    pit_eligibility TEXT
                );
                CREATE TABLE forward_targets (
                    decision_date TEXT, instrument_id TEXT, horizon_observations INTEGER,
                    target_status TEXT, target_start_close_date TEXT,
                    target_end_close_date TEXT, target_return REAL
                );
            """)
            dates = np.arange(
                np.datetime64("2020-01-01"),
                np.datetime64("2020-01-01") + np.timedelta64(100, "D"),
            )
            decision_dates = dates[21:75]
            series = {}
            for j, iid in enumerate(ASSET_IDS):
                returns = np.full(len(dates), np.nan)
                returns[1:] = 0.001 * (j + 1)
                closes = np.exp(np.cumsum(np.nan_to_num(returns)))
                segments = np.zeros(len(dates), dtype=int)
                series[iid] = SimpleNamespace(
                    instrument_id=iid, dates=dates, closes=closes,
                    segments=segments, returns=returns,
                    statuses=np.asarray(["USABLE"] * len(dates), dtype=object),
                )
                for d in decision_dates:
                    idx = int(np.searchsorted(dates, d, side="left") - 1)
                    conn.execute(
                        "INSERT INTO features VALUES (?, ?, ?, ?, ?, ?)",
                        (str(d), iid, "FRESH_PREVIOUS_CALENDAR_DAY",
                         str(dates[idx]), 1, "DATE_BASED_APPROXIMATION"),
                    )
                    for horizon in (5, 20):
                        conn.execute(
                            "INSERT INTO forward_targets VALUES (?, ?, ?, ?, ?, ?, ?)",
                            (str(d), iid, horizon, "OK", str(dates[idx]),
                             str(dates[idx + horizon]), float(np.expm1(horizon * 0.001 * (j + 1)))),
                        )
            conn.commit()
            conn.close()

            panel = _feature_and_target(series, decision_dates, db)
            first = panel.loc[
                panel.decision_date.eq(pd.Timestamp(decision_dates[0]))
                & panel.instrument_id.eq(ASSET_IDS[0])
            ].iloc[0]
            self.assertTrue(bool(first.feature_eligible))
            self.assertAlmostEqual(first.rs20, 0.02, places=10)
            self.assertAlmostEqual(first.future_return_h5, 0.005, places=10)
            self.assertAlmostEqual(first.future_return_h20, 0.02, places=10)
            self.assertEqual(first.target_status_h5, "OK")
            self.assertEqual(first.target_end_close_date_h5, pd.Timestamp(dates[25]))
            self.assertEqual(first.source_close_date, pd.Timestamp(dates[20]))

    def test_annual_summary_is_date_level(self):
        dates = pd.to_datetime([
            "2024-01-01", "2024-06-29", "2025-01-01", "2025-06-30"
        ])
        daily = pd.DataFrame({
            "decision_date": dates, "horizon": [5, 20, 5, 20],
            "rank_ic_rs20": [0.1, -0.1, 0.2, 0.1],
            "rs20_top5_all_spread": [0.01, -0.01, 0.02, 0.01],
            "rs20_top5_bottom5_spread": [0.02, -0.02, 0.03, 0.02],
            "top5_hit_rate": [0.8, 0.4, 0.8, 0.6],
        })
        result = annual_summary(daily)
        self.assertEqual(len(result), 4)
        self.assertEqual(
            list(zip(result.horizon.tolist(), result.year.tolist())),
            [(5, 2024), (5, 2025), (20, 2024), (20, 2025)],
        )
        self.assertTrue((result.n_dates == 1).all())
        self.assertIn("mean_rank_ic_rs20", result.columns)


if __name__ == "__main__":
    unittest.main()
