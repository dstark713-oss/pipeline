from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.volatility.data import InstrumentSeries
from scripts.global_macro_research.stage3_c4_qr_pot import (
    FEATURE_COLUMNS,
    _training_rows,
    build_c4_feature_panel,
    fit_pot_gpd,
    fit_quantile_regression,
    forecast_origin_models,
    own_history_features,
    predict_pot_gpd,
    predict_quantile_regression,
)


def _qr_frame(n=240, seed=19):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 3))
    noise = rng.standard_t(5, size=n) * 0.2
    y = 0.5 + 0.25 * x[:, 0] + 0.15 * x[:, 1] - 0.1 * x[:, 2] + noise
    frame = pd.DataFrame(x, columns=FEATURE_COLUMNS)
    frame["standardized_loss"] = y
    return frame


class Stage3C4QuantileRegressionTests(unittest.TestCase):
    def test_features_use_only_last_twenty_returns(self):
        values = np.asarray([100.0] + [0.01] * 20)
        result = own_history_features(values, 0.0001)
        self.assertTrue(np.isfinite(list(result.values())).all())
        self.assertAlmostEqual(
            result["downside_share_rv20"], 0.0, places=14
        )
        self.assertAlmostEqual(
            result["log_rv5_rv20"], np.log(0.25), places=14
        )

    def test_feature_panel_is_invariant_to_future_returns(self):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-02-10"),
            dtype="datetime64[D]",
        )
        returns = np.full(len(dates), np.nan)
        returns[1:] = 0.001
        closes = np.full(len(dates), 100.0)
        segments = np.zeros(len(dates), dtype=int)
        base = InstrumentSeries(
            "IMOEX", dates, closes, segments, returns,
            np.full(len(dates), "USABLE", dtype=object),
        )
        altered_returns = returns.copy()
        altered_returns[21:] = 0.5
        altered = InstrumentSeries(
            "IMOEX", dates, closes, segments, altered_returns,
            np.full(len(dates), "USABLE", dtype=object),
        )
        panel = pd.DataFrame([{
            "instrument_id": "IMOEX",
            "source_close_date": pd.Timestamp(dates[20]),
            "ewma_daily_variance_h5": 0.0001,
        }])
        first = build_c4_feature_panel(panel, {"IMOEX": base})
        second = build_c4_feature_panel(panel, {"IMOEX": altered})
        for column in FEATURE_COLUMNS:
            self.assertAlmostEqual(first.loc[0, column], second.loc[0, column], places=14)

    def test_features_require_contiguous_twenty_observations(self):
        result = own_history_features(np.asarray([0.01] * 19), 0.0001)
        self.assertTrue(all(np.isnan(value) for value in result.values()))

    def test_qr_fit_and_prediction_have_correct_return_sign(self):
        fit = fit_quantile_regression(_qr_frame())
        self.assertEqual(fit["status"], "OK")
        features = {name: 0.0 for name in FEATURE_COLUMNS}
        forecast = predict_quantile_regression(fit, features, 0.02)
        self.assertEqual(forecast["status"], "OK")
        self.assertLess(forecast["var_lower"], 0.0)
        self.assertTrue(np.isnan(forecast["es_lower"]))
        self.assertEqual(forecast["es_status"], "NOT_ESTIMATED_BY_QR")

    def test_qr_insufficient_history_is_explicit(self):
        fit = fit_quantile_regression(_qr_frame(80))
        self.assertEqual(fit["status"], "INSUFFICIENT_TRAIN_ROWS")

    def test_qr_missing_origin_feature_is_not_imputed(self):
        fit = fit_quantile_regression(_qr_frame())
        features = {name: 0.0 for name in FEATURE_COLUMNS}
        features[FEATURE_COLUMNS[0]] = np.nan
        forecast = predict_quantile_regression(fit, features, 0.02)
        self.assertEqual(forecast["status"], "MISSING_ORIGIN_FEATURES")


class Stage3C4POTTests(unittest.TestCase):
    def test_pot_train_only_fit_produces_finite_var_and_es(self):
        rng = np.random.default_rng(42)
        losses = rng.pareto(3.0, 2_000) + 1.0
        train = pd.DataFrame({"standardized_loss": losses})
        fit = fit_pot_gpd(train)
        self.assertEqual(fit["status"], "OK")
        self.assertEqual(fit["threshold_quantile"], 0.90)
        self.assertGreaterEqual(fit["n_exceedances"], 30)
        forecast = predict_pot_gpd(fit, 0.025)
        self.assertEqual(forecast["status"], "OK")
        self.assertLess(forecast["es_lower"], forecast["var_lower"])
        self.assertLess(forecast["var_lower"], 0.0)

    def test_pot_threshold_is_frozen_at_ninety_percent(self):
        train = pd.DataFrame({"standardized_loss": np.linspace(0.0, 1.0, 500)})
        with self.assertRaises(ValueError):
            fit_pot_gpd(train, threshold_quantile=0.95)

    def test_pot_insufficient_exceedances_is_explicit(self):
        train = pd.DataFrame({"standardized_loss": np.linspace(0.0, 1.0, 100)})
        fit = fit_pot_gpd(train, min_exceedances=30)
        self.assertEqual(fit["status"], "INSUFFICIENT_EXCEEDANCES")

    def test_pot_infinite_es_is_not_clipped(self):
        # A heavy Pareto tail can yield xi >= 1; directly exercise the transform contract.
        fit = {
            "status": "OK",
            "loss_var_05_standardized": 4.0,
            "loss_es_05_standardized": np.nan,
            "es_status": "INFINITE_ES",
            "threshold_u": 1.0,
            "threshold_quantile": 0.9,
            "p_u": 0.1,
            "xi": 1.2,
            "beta": 1.0,
            "n_train": 1000,
            "n_exceedances": 100,
        }
        forecast = predict_pot_gpd(fit, 0.02)
        self.assertEqual(forecast["es_status"], "INFINITE_ES")
        self.assertTrue(np.isnan(forecast["es_lower"]))
        self.assertAlmostEqual(forecast["var_lower"], -0.08)


class Stage3C4FoldAndOriginTests(unittest.TestCase):
    def _panel(self):
        dates = pd.date_range("2020-01-01", periods=5, freq="MS")
        rows = []
        for i, date in enumerate(dates):
            row = {
                "decision_date": date,
                "instrument_id": "IMOEX",
                "target_status_h5": "OK",
                "target_end_close_date_h5": date + pd.Timedelta(days=5),
                "ewma_scale_h5": 0.02,
                "standardized_loss_h5": float(i),
                "target_status_h20": "OK",
                "target_end_close_date_h20": date + pd.Timedelta(days=20),
                "ewma_scale_h20": 0.04,
                "standardized_loss_h20": float(i),
            }
            row.update({name: float(i + j + 1) for j, name in enumerate(FEATURE_COLUMNS)})
            rows.append(row)
        return pd.DataFrame(rows)

    def test_training_rows_enforce_target_end_purge(self):
        panel = self._panel()
        fold_start = pd.Timestamp("2020-03-01")
        train = _training_rows(panel, "IMOEX", 5, fold_start)
        self.assertTrue((train["decision_date"] < fold_start).all())
        self.assertTrue((train["target_end_close_date_h5"] < fold_start).all())
        self.assertEqual(len(train), 2)

    def test_training_rows_exclude_current_fold_origin_even_if_label_end_is_earlier(self):
        panel = self._panel()
        fold_start = pd.Timestamp("2020-03-01")
        malformed = panel.iloc[[0]].copy()
        malformed["decision_date"] = fold_start
        malformed["target_end_close_date_h5"] = fold_start - pd.Timedelta(days=1)
        panel = pd.concat([panel, malformed], ignore_index=True)
        train = _training_rows(panel, "IMOEX", 5, fold_start)
        self.assertFalse(train["decision_date"].eq(fold_start).any())

    def test_origin_adapter_emits_two_models_and_two_horizons(self):
        panel = self._panel()
        # A fitted QR/POT object is injected to isolate the forecast assembler.
        qr_fit = {
            "status": "OK",
            "feature_means": [0.0, 0.0, 0.0],
            "feature_scales": [1.0, 1.0, 1.0],
            "coefficients": [1.0, 0.0, 0.0, 0.0],
        }
        pot_fit = {
            "status": "OK",
            "loss_var_05_standardized": 2.0,
            "loss_es_05_standardized": 3.0,
            "es_status": "OK",
            "threshold_u": 1.0,
            "threshold_quantile": 0.9,
            "p_u": 0.1,
            "xi": 0.2,
            "beta": 0.5,
            "n_train": 100,
            "n_exceedances": 10,
        }
        fitted = {
            5: {"QUANTILE_REGRESSION": qr_fit, "POT_GPD": pot_fit},
            20: {"QUANTILE_REGRESSION": qr_fit, "POT_GPD": pot_fit},
        }
        output = forecast_origin_models(panel, "IMOEX", pd.Timestamp("2020-01-01"), fitted)
        self.assertEqual(len(output), 4)
        self.assertEqual(
            {(row["model"], row["horizon"]) for row in output},
            {
                ("QUANTILE_REGRESSION", 5),
                ("POT_GPD", 5),
                ("QUANTILE_REGRESSION", 20),
                ("POT_GPD", 20),
            },
        )


if __name__ == "__main__":
    unittest.main()
