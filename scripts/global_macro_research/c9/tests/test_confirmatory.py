from __future__ import annotations

import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.exceptions import ConvergenceWarning

from scripts.global_macro_research.c9.features import (
    FEATURES_BY_CELL, build_feature_matrix,
)
from scripts.global_macro_research.c9.inference import (
    CELLS, _chronological_blocks, evaluate_predictions, holm_adjust,
    newey_west_mean_test,
)
from scripts.global_macro_research.c9.labels import build_labels
from scripts.global_macro_research.c9.model import (
    MATCHED_BASELINE_BY_CELL, _baseline_values,
    build_matched_baseline_features, fit_predict_probability,
)
from scripts.global_macro_research.c9.walk_forward import (
    build_cell_datasets, purged_training_mask, run_monthly_walk_forward,
)
from scripts.global_macro_research.c9.run_confirmatory import (
    _buy_hold_summary, _full_target_return_series, run_confirmatory,
)


def component_fixture(n: int = 180) -> pd.DataFrame:
    rows = []
    for target_idx, target in enumerate(("NASDAQ100_INDEX", "BTCUSDT_SPOT")):
        for i in range(n):
            start = pd.Timestamp("2018-01-01") + pd.Timedelta(days=i)
            end = start + pd.Timedelta(days=1)
            ret = 0.001 * np.sin(i / 9 + target_idx) + 0.0002 * np.cos(i / 4)
            rows.append({
                "target_id": target,
                "decision_date": (end + pd.Timedelta(days=1)).date().isoformat(),
                "interval_start_date": start.date().isoformat(),
                "interval_end_date": end.date().isoformat(),
                "status": "OK",
                "target_return": ret,
                "factor_component": 0.0007 * np.sin(i / 7 + target_idx),
                "residual_component": ret - 0.0007 * np.sin(i / 7 + target_idx),
            })
    return pd.DataFrame(rows)


def target_series_fixture(components: pd.DataFrame) -> pd.DataFrame:
    result = components[[
        "target_id", "interval_start_date", "interval_end_date", "target_return",
    ]].copy()
    result["available_decision_date"] = components["decision_date"].to_numpy()
    return result


class FullTargetSeriesTests(unittest.TestCase):
    def test_real_data_runner_requires_explicit_authorization(self):
        with self.assertRaises(PermissionError):
            run_confirmatory(authorized=False)

    def test_buy_hold_withholds_compound_metrics_on_interval_gap(self):
        target_series = pd.DataFrame([
            {
                "target_id": "NASDAQ100_INDEX",
                "interval_start_date": "2020-01-02",
                "interval_end_date": "2020-01-04",
                "target_return": 0.01,
            },
            {
                "target_id": "NASDAQ100_INDEX",
                "interval_start_date": "2020-01-05",
                "interval_end_date": "2020-01-06",
                "target_return": 0.02,
            },
        ])
        predictions = pd.DataFrame([
            {"target_id": "NASDAQ100_INDEX", "decision_date": "2020-01-03"},
            {"target_id": "NASDAQ100_INDEX", "decision_date": "2020-01-07"},
        ])
        result = _buy_hold_summary(target_series, predictions)
        row = result.loc[result["target_id"].eq("NASDAQ100_INDEX")].iloc[0]
        self.assertEqual(row["continuity_breaks"], 1)
        self.assertEqual(row["status"], "INCOMPLETE_TARGET_SERIES")
        self.assertTrue(pd.isna(row["cumulative_return"]))

    def test_buy_hold_source_keeps_target_only_intervals(self):
        rows = []
        for target in ("NASDAQ100_INDEX", "BTCUSDT_SPOT"):
            for i in range(3):
                start = pd.Timestamp("2020-01-03") + pd.Timedelta(days=i * 2)
                end = start + pd.Timedelta(days=1)
                decision = end + pd.Timedelta(days=1)
                rows.append({
                    "instrument_id": target,
                    "decision_date": decision.date().isoformat(),
                    "feature_status": "FRESH_PREVIOUS_CALENDAR_DAY",
                    "pit_eligibility": "DATE_BASED_APPROXIMATION",
                    "source_observation_date": end.date().isoformat(),
                    "feature_age_days": 1,
                    "feature_return": 0.01,
                    "feature_change_start_date": start.date().isoformat(),
                    "feature_change_end_date": end.date().isoformat(),
                    "feature_change_interval_days": 1,
                })
        panel = pd.DataFrame(rows)
        result = _full_target_return_series(panel)
        self.assertEqual(len(result), 6)
        self.assertEqual(result.groupby("target_id").size().to_dict(), {
            "BTCUSDT_SPOT": 3, "NASDAQ100_INDEX": 3,
        })
        self.assertTrue(np.allclose(result["target_return"], np.log1p(0.01)))


class MatchedBaselineTests(unittest.TestCase):
    def test_baseline_vectors_match_component_feature_counts(self):
        self.assertEqual(set(MATCHED_BASELINE_BY_CELL), set(FEATURES_BY_CELL))
        for cell, names in MATCHED_BASELINE_BY_CELL.items():
            self.assertEqual(len(names), len(FEATURES_BY_CELL[cell]))

    def test_stage2_return_blocks_and_sigma_match_registered_formulas(self):
        history = list(np.arange(1, 241, dtype=float))
        values = _baseline_values(history)
        self.assertAlmostEqual(values["RET_BLOCK_0_5"], sum(range(236, 241)))
        self.assertAlmostEqual(values["RET_BLOCK_5_20"], sum(range(221, 236)))
        self.assertAlmostEqual(values["RET_BLOCK_20_60"], sum(range(181, 221)))
        self.assertAlmostEqual(values["RET_BLOCK_60_120"], sum(range(121, 181)))
        self.assertAlmostEqual(values["RET_BLOCK_120_240"], sum(range(1, 121)))
        self.assertAlmostEqual(values["RET_BLOCK_0_20"], sum(range(221, 241)))
        self.assertAlmostEqual(values["RET_BLOCK_0_60"], sum(range(181, 241)))
        self.assertAlmostEqual(
            values["SIGMA_60"],
            np.sqrt(np.square(np.arange(181, 241, dtype=float)).sum()),
        )

    def test_baseline_uses_raw_target_history_and_stage4_families(self):
        frame = component_fixture(150)
        baseline = build_matched_baseline_features(frame, target_series_fixture(frame))
        nq = baseline.loc[
            baseline["target_id"].eq("NASDAQ100_INDEX")
            & baseline["stream"].eq("FACTOR")
        ].reset_index(drop=True)
        self.assertEqual(nq.loc[0, "baseline_reason_code"], "INSUFFICIENT_LOOKBACK")
        self.assertTrue(np.isfinite(nq.loc[119, "RET_BLOCK_0_5"]))
        self.assertTrue(np.isfinite(nq.loc[119, "RET_BLOCK_20_60"]))
        self.assertTrue(np.isfinite(nq.loc[119, "SIGMA_60"]))
        self.assertEqual(len(baseline), len(frame) * 2)

    def test_future_target_returns_do_not_change_prior_baseline_features(self):
        frame = component_fixture(150)
        original = build_matched_baseline_features(frame, target_series_fixture(frame))
        changed = frame.copy()
        changed.loc[
            (changed["target_id"] == "NASDAQ100_INDEX")
            & (changed.index >= 100), "target_return"
        ] += 10.0
        revised = build_matched_baseline_features(changed, target_series_fixture(changed))
        key = (
            original["target_id"].eq("NASDAQ100_INDEX")
            & original["stream"].eq("FACTOR")
            & original["decision_date"].eq(frame.loc[99, "decision_date"])
        )
        other = (
            revised["target_id"].eq("NASDAQ100_INDEX")
            & revised["stream"].eq("FACTOR")
            & revised["decision_date"].eq(frame.loc[99, "decision_date"])
        )
        columns = list(MATCHED_BASELINE_BY_CELL[("NASDAQ100_INDEX", "FACTOR", 5)])
        np.testing.assert_allclose(
            original.loc[key, columns].to_numpy(dtype=float),
            revised.loc[other, columns].to_numpy(dtype=float),
        )

    def test_baseline_includes_pit_available_target_only_intervals(self):
        target = "NASDAQ100_INDEX"
        series_rows = []
        origin_rows = []
        for i in range(140):
            start = pd.Timestamp("2020-01-01") + pd.Timedelta(days=i)
            end = start + pd.Timedelta(days=1)
            ret = (i + 1) / 10000.0
            series_rows.append({
                "target_id": target,
                "interval_start_date": start.date().isoformat(),
                "interval_end_date": end.date().isoformat(),
                "available_decision_date": (end + pd.Timedelta(days=1)).date().isoformat(),
                "target_return": ret,
            })
            if i % 2 == 0:
                origin_rows.append({
                    "target_id": target,
                    "decision_date": (end + pd.Timedelta(days=3)).date().isoformat(),
                    "interval_start_date": start.date().isoformat(),
                    "interval_end_date": end.date().isoformat(),
                })
        baseline = build_matched_baseline_features(
            pd.DataFrame(origin_rows), pd.DataFrame(series_rows)
        )
        origin = origin_rows[60]
        selected = baseline.loc[
            baseline["stream"].eq("FACTOR")
            & baseline["decision_date"].eq(origin["decision_date"])
        ].iloc[0]
        # At this origin, two target-only intervals after the common origin
        # have already become PIT-available and belong in the 5-return block.
        expected = sum((i + 1) / 10000.0 for i in range(118, 123))
        self.assertAlmostEqual(selected["RET_BLOCK_0_5"], expected, places=12)

    def test_missing_feature_origin_keeps_canonical_sequence_gap(self):
        components = component_fixture(180)
        features = build_feature_matrix(components)
        labels = build_labels(components)
        baseline = build_matched_baseline_features(
            components, target_series_fixture(components)
        )
        missing_origin = components.loc[
            components["target_id"].eq("NASDAQ100_INDEX")
        ].iloc[140]
        features = features.loc[
            ~(
                features["target_id"].eq("NASDAQ100_INDEX")
                & features["stream"].eq("FACTOR")
                & features["decision_date"].eq(missing_origin["decision_date"])
            )
        ].copy()
        datasets = build_cell_datasets(features, labels, baseline, components)
        indices = datasets[("NASDAQ100_INDEX", "FACTOR", 5)][
            "origin_sequence_index"
        ].to_numpy()
        self.assertTrue(np.any(np.diff(indices) > 1))

    def test_exact_dataset_alignment_for_all_eight_cells(self):
        components = component_fixture(180)
        features = build_feature_matrix(components)
        labels = build_labels(components)
        baseline = build_matched_baseline_features(components, target_series_fixture(components))
        datasets = build_cell_datasets(features, labels, baseline, components)
        self.assertEqual(set(datasets), set(FEATURES_BY_CELL))
        for cell, frame in datasets.items():
            self.assertFalse(frame.duplicated([
                "target_id", "stream", "decision_date", "origin_interval_end_date"
            ]).any())
            self.assertTrue(np.isfinite(frame["label"]).all())
            self.assertGreater(len(frame), 0)


class WalkForwardTests(unittest.TestCase):
    def test_purge_requires_label_endpoint_strictly_before_fold(self):
        frame = pd.DataFrame({
            "decision_date": pd.to_datetime([
                "2020-01-01", "2020-01-10", "2020-02-01", "2020-02-02"
            ]),
            "future_end_date": pd.to_datetime([
                "2020-01-20", "2020-02-01", "2020-02-10", "2020-02-11"
            ]),
        })
        mask = purged_training_mask(frame, "2020-02")
        self.assertEqual(mask.tolist(), [True, False, False, False])

    def test_zero_support_is_preserved_as_empty_result_not_silent_skip(self):
        frame = pd.DataFrame({
            "decision_date": pd.Series(dtype="datetime64[ns]"),
            "future_end_date": pd.Series(dtype="datetime64[ns]"),
        })
        frame.attrs["component_features"] = ("X",)
        frame.attrs["baseline_features"] = ("B",)
        with tempfile.TemporaryDirectory() as temp:
            result = run_monthly_walk_forward(
                {("NASDAQ100_INDEX", "FACTOR", 5): frame},
                Path(temp),
                {"run": "EMPTY"},
            )
            self.assertTrue(result.empty)
            self.assertTrue((Path(temp) / "manifest.json").exists())

    def test_checkpoint_resume_and_manifest_guard(self):
        n = 900
        dates = pd.date_range("2018-01-01", periods=n, freq="D")
        frame = pd.DataFrame({
            "decision_date": dates,
            "future_end_date": dates + pd.Timedelta(days=5),
            "origin_interval_end_date": dates.strftime("%Y-%m-%d"),
            "origin_sequence_index": np.arange(n),
            "future_start_date": (dates + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            "label": np.arange(n) % 2,
            "MOM5": np.sin(np.arange(n) / 10),
            "BASE_MOM": np.cos(np.arange(n) / 11),
        })
        frame.attrs["component_features"] = ("MOM5",)
        frame.attrs["baseline_features"] = ("BASE_MOM",)
        datasets = {("NASDAQ100_INDEX", "FACTOR", 5): frame}
        fake = lambda train_x, train_y, test_x: (
            np.full(len(test_x), 0.55), True, ""
        )
        with tempfile.TemporaryDirectory() as temp:
            checkpoint_dir = Path(temp)
            with patch(
                "scripts.global_macro_research.c9.walk_forward.fit_predict_probability",
                side_effect=fake,
            ):
                first = run_monthly_walk_forward(datasets, checkpoint_dir, {"run": "A"})
                second = run_monthly_walk_forward(datasets, checkpoint_dir, {"run": "A"})
                self.assertGreater(len(first), 0)
                self.assertEqual(len(first), len(second))
                self.assertTrue(first["n_train"].ge(756).all())
                self.assertEqual(
                    first["decision_date"].tolist(),
                    second["decision_date"].tolist(),
                )
                self.assertTrue(
                    first.apply(
                        lambda row: str(pd.Period(row["decision_date"], freq="M"))
                        == row["fold_month"],
                        axis=1,
                    ).all()
                )
                with self.assertRaises(RuntimeError):
                    run_monthly_walk_forward(datasets, checkpoint_dir, {"run": "B"})

    def test_nonconverged_fit_is_explicitly_flagged(self):
        class NonConvergedModel:
            classes_ = np.array([0, 1])
            n_iter_ = np.array([2000])

            def fit(self, x, y):
                warnings.warn("synthetic nonconvergence", ConvergenceWarning)
                return self

            def predict_proba(self, x):
                return np.tile([0.5, 0.5], (len(x), 1))

        x = np.zeros((756, 1), dtype=float)
        y = np.arange(756) % 2
        with patch(
            "scripts.global_macro_research.c9.model.LogisticRegression",
            return_value=NonConvergedModel(),
        ):
            _, converged, message = fit_predict_probability(x, y, np.zeros((2, 1)))
        self.assertFalse(converged)
        self.assertIn("synthetic nonconvergence", message)

    def test_model_scaler_is_fitted_on_train_only(self):
        captured = {}
        class RecordingScaler(RobustScaler):
            def fit(self, x, y=None):
                captured["median"] = np.median(np.asarray(x), axis=0)
                return super().fit(x, y)

        rng = np.random.default_rng(42)
        x = rng.normal(size=(800, 2))
        y = (x[:, 0] + 0.2 * x[:, 1] > 0).astype(int)
        test_x = np.full((3, 2), 1e9)
        with patch(
            "scripts.global_macro_research.c9.model.RobustScaler",
            RecordingScaler,
        ):
            p, converged, _ = fit_predict_probability(x, y, test_x)
        np.testing.assert_allclose(captured["median"], np.median(x, axis=0))
        self.assertEqual(len(p), 3)
        self.assertTrue(converged)


class InferenceTests(unittest.TestCase):
    def test_holm_adjustment_is_monotone_and_bounded(self):
        adjusted = holm_adjust([0.01, 0.04, 0.03, 0.002])
        self.assertEqual(len(adjusted), 4)
        self.assertTrue(all(0 <= p <= 1 for p in adjusted))
        self.assertGreaterEqual(adjusted[0], 0.01)
        self.assertGreaterEqual(adjusted[1], 0.04)

    def test_newey_west_detects_large_positive_mean(self):
        result = newey_west_mean_test(np.tile([0.2, 0.3], 300), lag=4)
        self.assertGreater(result["mean"], 0)
        self.assertLess(result["p_value"], 0.05)

    def test_hac_does_not_compress_missing_origin_positions(self):
        values = np.array([1.0, -1.0, 1.0, -1.0])
        gapped = newey_west_mean_test(
            values, lag=1, positions=np.array([0, 2, 4, 6])
        )
        compressed = newey_west_mean_test(values, lag=1)
        self.assertAlmostEqual(gapped["se"], 0.5, places=12)
        self.assertAlmostEqual(compressed["se"], 0.25, places=12)

    def test_chronological_blocks_remain_dataframes(self):
        frame = pd.DataFrame({
            "origin_sequence_index": np.arange(12),
            "decision_date": pd.date_range("2020-01-01", periods=12),
            "label": np.arange(12) % 2,
        })
        blocks = _chronological_blocks(frame, 4)
        self.assertEqual(len(blocks), 4)
        self.assertTrue(all(isinstance(block, pd.DataFrame) for block in blocks))
        self.assertEqual([len(block) for block in blocks], [3, 3, 3, 3])

    def test_fixed_eight_cell_family_and_survival_gates(self):
        rows = []
        for target, stream, horizon in CELLS:
            for i in range(600):
                y = i % 2
                rows.append({
                    "target_id": target, "stream": stream, "horizon": horizon,
                    "decision_date": (pd.Timestamp("2010-01-01") + pd.Timedelta(days=i)).date().isoformat(),
                    "origin_sequence_index": i,
                    "label": y,
                    "c9_probability": 0.9 if y else 0.1,
                    "baseline_probability": 0.5,
                    "c9_converged": True, "baseline_converged": True,
                })
        inference, stability = evaluate_predictions(pd.DataFrame(rows))
        self.assertEqual(len(inference), 8)
        self.assertEqual(len(stability), 32)
        self.assertTrue(inference["verdict"].eq("SURVIVED").all())


if __name__ == "__main__":
    unittest.main()
