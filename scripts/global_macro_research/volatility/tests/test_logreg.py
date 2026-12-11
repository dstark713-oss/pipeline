from __future__ import annotations

import unittest
import sqlite3
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.global_macro_research.volatility.data import (
    ASSET_IDS, InstrumentSeries, build_feature_target_panel, load_decision_dates,
)
from scripts.global_macro_research.volatility.diagnostics import _pit_states, _temporal_diagnostics
from scripts.global_macro_research.volatility.validation import (
    _holm, _metrics, _permutation_pvalue, _purged_training, _sample_weights,
)


class LogRegResearchTests(unittest.TestCase):
    def make_series(self, n=100):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(n, "D"),
        )
        out = {}
        for j, iid in enumerate(ASSET_IDS):
            returns = np.full(n, np.nan)
            returns[1:] = 0.001 * (j + 1)
            closes = np.ones(n) * (100 + j)
            for k in range(1, n):
                closes[k] = closes[k - 1] * np.exp(returns[k])
            segments = np.zeros(n, dtype=int)
            out[iid] = InstrumentSeries(
                iid, dates, closes, segments, returns,
                np.full(n, "USABLE", dtype=object),
            )
        return out, dates

    def test_official_decision_calendar_requires_matching_processed_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decision.sqlite"
            conn = sqlite3.connect(path)
            conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.execute("CREATE TABLE decision_points (decision_date TEXT PRIMARY KEY, decision_timestamp_utc TEXT, convention TEXT)")
            conn.executemany("INSERT INTO metadata VALUES (?, ?)", [
                ("source_processing_version", "2026-12-09-fast-pass-v4"),
                ("source_inventory_fingerprint", "fingerprint-a"),
                ("sample_upper_bound_inclusive", "2026-12-01"),
            ])
            conn.executemany("INSERT INTO decision_points VALUES (?, ?, ?)", [
                ("2020-01-02", "2020-01-02T00:05:00+00:00", "test"),
                ("2020-01-03", "2020-01-03T00:05:00+00:00", "test"),
            ])
            conn.commit()
            conn.close()
            metadata = {
                "processing_version": "2026-12-09-fast-pass-v4",
                "source_inventory_fingerprint": "fingerprint-a",
                "sample_upper_bound_inclusive": "2026-12-01",
            }
            dates = load_decision_dates(path, metadata)
            self.assertEqual(dates.tolist(), [np.datetime64("2020-01-02"), np.datetime64("2020-01-03")])
            metadata["source_inventory_fingerprint"] = "fingerprint-b"
            with self.assertRaises(RuntimeError):
                load_decision_dates(path, metadata)

    def test_features_are_point_in_time_and_future_label_uses_path(self):
        series, dates = self.make_series()
        panel = build_feature_target_panel(series, dates)
        row = panel[
            (panel.instrument_id == ASSET_IDS[0])
            & (panel.decision_date == pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.feature_status, "OK")
        self.assertAlmostEqual(row.abs_return_1, 0.001)
        self.assertEqual(row.target_status_h5, "OK")
        self.assertEqual(row.target_5, 0)
        changed = dict(series)
        original = series[ASSET_IDS[0]]
        altered_returns = original.returns.copy()
        altered_returns[71:76] = 0.2
        changed[ASSET_IDS[0]] = InstrumentSeries(
            original.instrument_id, original.dates, original.closes,
            original.segments, altered_returns, original.statuses,
        )
        panel2 = build_feature_target_panel(changed, dates)
        row2 = panel2[
            (panel2.instrument_id == ASSET_IDS[0])
            & (panel2.decision_date == pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertAlmostEqual(row.log_rv_20, row2.log_rv_20)
        self.assertNotEqual(row.target_5, row2.target_5)

    def test_stale_calendar_decisions_are_deduplicated_by_last_known_close(self):
        series, dates = self.make_series()
        iid = ASSET_IDS[1]
        original = series[iid]
        take = np.arange(0, len(original.dates), 3)
        sparse_dates = original.dates[take]
        sparse_closes = original.closes[take]
        sparse_returns = np.full(len(take), np.nan)
        sparse_returns[1:] = np.log(sparse_closes[1:] / sparse_closes[:-1])
        series[iid] = InstrumentSeries(
            iid, sparse_dates, sparse_closes, original.segments[take],
            sparse_returns, original.statuses[take],
        )
        panel = build_feature_target_panel(series, dates)
        sub = panel[panel.instrument_id == iid]
        self.assertFalse(sub.source_close_date.duplicated().any())

    def test_continuity_break_invalidates_future_label(self):
        series, dates = self.make_series()
        iid = ASSET_IDS[0]
        original = series[iid]
        segments = original.segments.copy()
        segments[72:] = 1
        series[iid] = InstrumentSeries(
            iid, original.dates, original.closes, segments,
            original.returns, original.statuses,
        )
        panel = build_feature_target_panel(series, dates)
        row = panel[
            (panel.instrument_id == iid)
            & (panel.decision_date == pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.target_status_h5, "CONTINUITY_BREAK")
        self.assertTrue(pd.isna(row.target_5))

    def test_equal_asset_and_natural_row_weights(self):
        frame = pd.DataFrame({"instrument_id": ["A"] * 8 + ["B"] * 2})
        equal_weights = _sample_weights(frame, "equal_asset")
        self.assertAlmostEqual(equal_weights[:8].sum(), equal_weights[8:].sum())
        natural_weights = _sample_weights(frame, "natural_rows")
        self.assertTrue(np.all(natural_weights == 1.0))
        with self.assertRaises(ValueError):
            _sample_weights(frame, "unknown_mode")

    def test_purge_removes_targets_reaching_validation_start(self):
        frame = pd.DataFrame({
            "decision_date": pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"]),
            "target_end_close_date": pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-04"]),
        })
        kept = _purged_training(frame, pd.Timestamp("2020-01-04"))
        self.assertEqual(len(kept), 2)
        self.assertTrue((kept.target_end_close_date < pd.Timestamp("2020-01-04")).all())

    def test_balanced_accuracy_is_undefined_for_single_class_oos_sample(self):
        frame = pd.DataFrame({"actual_class": [0, 0, 0], "prob_increase": [0.1, 0.2, 0.3]})
        metrics = _metrics(frame)
        self.assertTrue(np.isnan(metrics["balanced_accuracy"]))
        self.assertTrue(np.isnan(metrics["mcc"]))


    def test_fft_permutation_matches_brute_force_circular_shift_test(self):
        rng = np.random.default_rng(123)
        n = 160
        frame = pd.DataFrame({
            "decision_date": pd.date_range("2020-01-01", periods=n, freq="D"),
            "prob_increase": rng.uniform(0.1, 0.9, n),
            "actual_class": rng.integers(0, 2, n),
        })
        repetitions, min_shift, seed = 997, 12, 31
        observed_p = _permutation_pvalue(
            frame, permutations=repetitions, min_shift=min_shift, seed=seed
        )

        ordered = frame.sort_values("decision_date")
        p_rank = ordered["prob_increase"].rank(method="average").to_numpy(float)
        y_rank = ordered["actual_class"].rank(method="average").to_numpy(float)
        observed = float(np.corrcoef(p_rank, y_rank)[0, 1])
        shifts = np.random.default_rng(seed).integers(
            min_shift, n - min_shift, size=repetitions
        )
        stats = np.array([
            np.corrcoef(np.roll(p_rank, int(shift)), y_rank)[0, 1]
            for shift in shifts
        ])
        expected_p = (int(np.count_nonzero(stats >= observed - 1e-12)) + 1) / (repetitions + 1)
        self.assertAlmostEqual(observed_p, expected_p, places=12)

    def test_permutation_pvalue_uses_requested_resolution(self):
        rng = np.random.default_rng(7)
        n = 180
        frame = pd.DataFrame({
            "decision_date": pd.date_range("2020-01-01", periods=n, freq="D"),
            "prob_increase": rng.uniform(size=n),
            "actual_class": rng.integers(0, 2, n),
        })
        p_value = _permutation_pvalue(frame, permutations=9999, min_shift=10, seed=4)
        self.assertGreaterEqual(p_value, 1 / 10000)
        self.assertLessEqual(p_value, 1.0)


    def test_temporal_diagnostics_uses_primary_forecasts_only(self):
        dates = pd.date_range("2020-01-01", periods=40, freq="D")
        frame = pd.DataFrame({
            "decision_date": list(dates) * 2,
            "instrument_id": ["IMOEX"] * 80,
            "horizon": [5] * 80,
            "wf_scheme": ["expanding"] * 40 + ["rolling_5y"] * 40,
            "weight_scheme": ["equal_asset"] * 80,
            "actual_class": [0, 1] * 40,
            "prob_increase": [0.2, 0.8] * 40,
        })
        result = _temporal_diagnostics(frame)
        annual = result[result.period_type == "calendar_year"]
        self.assertEqual(int(annual.iloc[0]["n"]), 40)

    def test_pit_state_thresholds_are_prior_only(self):
        n = 320
        dates = pd.date_range("2020-01-01", periods=n, freq="D")
        panel = pd.DataFrame({
            "decision_date": dates,
            "instrument_id": ["IMOEX"] * n,
            "feature_status": ["OK"] * n,
            "rv_past_5": np.linspace(0.01, 1.0, n),
            "rv_past_20": np.linspace(0.02, 2.0, n),
        })
        predictions = pd.DataFrame({
            "decision_date": dates[-40:],
            "instrument_id": ["IMOEX"] * 40,
            "horizon": [5] * 40,
            "wf_scheme": ["expanding"] * 40,
            "weight_scheme": ["equal_asset"] * 40,
            "actual_class": [0, 1] * 20,
            "prob_increase": [0.3, 0.7] * 20,
        })
        result = _pit_states(panel, predictions)
        self.assertFalse(result.empty)
        self.assertTrue(set(result.pit_vol_state).issubset({"LOW", "MID", "HIGH"}))

    def test_holm_correction_uses_full_confirmatory_family_size(self):
        adjusted = _holm([0.001, 0.02, np.nan], family_size=20)
        self.assertAlmostEqual(adjusted[0], 0.02)
        self.assertAlmostEqual(adjusted[1], 0.38)
        self.assertTrue(np.isnan(adjusted[2]))


if __name__ == "__main__":
    unittest.main()
