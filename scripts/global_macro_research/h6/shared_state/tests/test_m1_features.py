from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.m1_features import (
    FEATURE_COLUMNS,
    TARGET_ORDER,
    _rolling_metrics,
    fit_m1b_scaler,
    transform_m1b_features,
)


class TestM1BFeatures(unittest.TestCase):
    def _raw_frame(self, rows: int = 80) -> pd.DataFrame:
        frame = pd.DataFrame({"decision_date": pd.date_range("2020-01-01", periods=rows).astype(str)})
        x = np.arange(rows, dtype=float)
        for j, iid in enumerate(TARGET_ORDER):
            frame[f"__drift20__{iid}"] = np.sin(x / (4.0 + j)) + j * 0.01
            frame[f"__log_rv63__{iid}"] = np.log(0.1 + (x + 1.0) * (j + 1) / 1000.0)
            frame[f"__rv_expansion__{iid}"] = 0.2 + ((x + j) % 17) / 100.0
            frame[f"__downside_share__{iid}"] = 0.3 + ((x + 2 * j) % 19) / 100.0
        return frame

    def test_feature_pack_has_exactly_22_features_and_no_macro_inputs(self):
        frame = self._raw_frame()
        scaler = fit_m1b_scaler(frame.iloc[:60])
        transformed = transform_m1b_features(frame, scaler)
        self.assertEqual(len(FEATURE_COLUMNS), 22)
        self.assertEqual(list(transformed.columns[:-1]), list(FEATURE_COLUMNS))
        self.assertFalse(any("DXY" in name or "US10Y" in name or "US5Y" in name or "US13W" in name for name in FEATURE_COLUMNS))

    def test_scaler_is_train_only(self):
        frame = self._raw_frame()
        scaler = fit_m1b_scaler(frame.iloc[:60])
        before = transform_m1b_features(frame.iloc[:60], scaler)
        changed = frame.copy()
        changed.loc[60:, [c for c in changed.columns if c.startswith("__")]] = 1e6
        after = transform_m1b_features(changed.iloc[:60], scaler)
        pd.testing.assert_frame_equal(before, after)

    def test_rolling_metrics_require_contiguous_63_return_window(self):
        changes = np.full(100, 0.01, dtype=float)
        segments = np.zeros(100, dtype=int)
        metrics = _rolling_metrics(changes, segments, 80)
        self.assertTrue(np.isfinite(metrics).all())
        self.assertGreater(metrics[0], 0.0)
        self.assertAlmostEqual(metrics[2], 1.0, places=12)
        self.assertAlmostEqual(metrics[3], 0.0)

        broken = segments.copy()
        broken[50] = 1
        self.assertTrue(np.isnan(_rolling_metrics(changes, broken, 80)).all())

    def test_zero_realized_variance_is_unavailable(self):
        changes = np.zeros(100, dtype=float)
        segments = np.zeros(100, dtype=int)
        self.assertTrue(np.isnan(_rolling_metrics(changes, segments, 80)).all())


if __name__ == "__main__":
    unittest.main()
