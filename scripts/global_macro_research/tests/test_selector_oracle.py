from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.global_macro_research.selector.oracle import (
    ACCEPTED_STATUSES,
    build_target_panel,
    load_forward_targets,
    load_ewma_forecasts,
)


def _targets() -> pd.DataFrame:
    rows = []
    values = {
        "2020-01-01": [0.10, -0.05, 0.0],
        "2020-01-02": [-0.02, 0.04, 0.01],
    }
    instruments = ["A", "B", "C"]
    for date, returns in values.items():
        for instrument, value in zip(instruments, returns):
            rows.append({
                "decision_date": pd.Timestamp(date),
                "instrument_id": instrument,
                "horizon_observations": 5,
                "target_status": "OK",
                "target_start_close_date": pd.Timestamp(date) - pd.Timedelta(days=1),
                "target_end_close_date": pd.Timestamp(date) + pd.Timedelta(days=7),
                "target_anchor_age_days": 1,
                "target_interval_calendar_days": 8,
                "target_return": value,
                "r_log": np.log1p(value),
                "u10": True,
                "u7": True,
            })
    return pd.DataFrame(rows)


def test_build_target_panel_preserves_zero_and_tied_quantile_ranks():
    frame = _targets()
    ewma = pd.DataFrame({
        "decision_date": frame["decision_date"],
        "instrument_id": frame["instrument_id"],
        "horizon_observations": frame["horizon_observations"],
        "forecast_rv": 0.04,
    })
    result = build_target_panel(frame, ewma)
    zero = result.loc[result["target_return"].eq(0)].iloc[0]
    assert bool(zero["exact_zero_return"])
    assert zero["t1_direction"] == 0
    assert np.isfinite(result["t4a_return_per_vol"]).all()
    # With one common positive sigma, Gaussian ES and sigma scaling have
    # identical cross-sectional ordering and a fixed ratio.
    nonzero = result["r_log"].ne(0)
    ratio = (
        result.loc[nonzero, "t4a_return_per_vol"]
        / result.loc[nonzero, "t4b_return_per_gaussian_es"]
    )
    assert np.isfinite(ratio).all()
    assert np.allclose(ratio, ratio.iloc[0])
    # Zero realized return remains a valid target and maps to zero under
    # both positive risk scales; the 0/0 ratio itself is undefined.
    assert result.loc[~nonzero, "t4a_return_per_vol"].eq(0).all()
    assert result.loc[~nonzero, "t4b_return_per_gaussian_es"].eq(0).all()


def test_load_forward_targets_reads_only_canonical_target_contract(tmp_path):
    db = tmp_path / "panel.sqlite"
    conn = sqlite3.connect(db)
    conn.execute("""
        CREATE TABLE forward_targets (
            decision_date TEXT NOT NULL,
            instrument_id TEXT NOT NULL,
            horizon_observations INTEGER NOT NULL,
            target_status TEXT NOT NULL,
            target_start_close_date TEXT,
            target_end_close_date TEXT,
            target_anchor_age_days INTEGER,
            target_interval_calendar_days INTEGER,
            target_return REAL,
            target_yield_change_bps REAL,
            PRIMARY KEY (decision_date, instrument_id, horizon_observations)
        )
    """)
    conn.execute("""
        INSERT INTO forward_targets VALUES
        ('2020-01-01','IMOEX',5,'OK','2019-12-31','2020-01-08',1,8,0.1,NULL),
        ('2020-01-01','BTCUSDT_SPOT',20,'OK','2019-12-31','2020-01-21',1,21,-0.1,NULL)
    """)
    conn.commit()
    conn.close()

    frame, metadata = load_forward_targets(db)
    assert len(frame) == 2
    assert set(frame["horizon_observations"]) == {5, 20}
    assert frame["r_log"].notna().all()
    assert metadata == {}


def test_load_ewma_forecasts_requires_unique_expanding_oos_keys(tmp_path):
    path = tmp_path / "predictions.csv"
    pd.DataFrame([
        {
            "decision_date": "2020-01-01", "instrument_id": "IMOEX",
            "horizon": 5, "wf_scheme": "expanding", "model": "EWMA_0_94",
            "forecast_rv": 0.02, "forecast_status": "OK",
        },
        {
            "decision_date": "2020-01-01", "instrument_id": "IMOEX",
            "horizon": 5, "wf_scheme": "rolling_5y", "model": "EWMA_0_94",
            "forecast_rv": 0.03, "forecast_status": "OK",
        },
    ]).to_csv(path, index=False)
    result = load_ewma_forecasts(path)
    assert len(result) == 1
    assert result.iloc[0]["forecast_rv"] == pytest.approx(0.02)


def test_build_target_panel_does_not_create_risk_targets_without_oos_forecast():
    result = build_target_panel(_targets(), ewma=None)
    assert result["t4a_return_per_vol"].isna().all()
    assert result["t4b_return_per_gaussian_es"].isna().all()
    assert result["t4c_lambda_1"].isna().all()
    assert set(result["t4_risk_source"]) == {"NOT_SUPPLIED"}


def test_calendar_overlap_uses_target_elapsed_time():
    from scripts.global_macro_research.selector.oracle import _calendar_overlap_days

    frame = pd.DataFrame({
        "target_interval_calendar_days": [20, 24, 28, 35, 40]
    })
    assert _calendar_overlap_days(frame, 20) == 38


def test_target_class_diagnostics_separates_direction_and_magnitude():
    from scripts.global_macro_research.selector.oracle import _target_class_diagnostics

    frame = build_target_panel(_targets(), None)
    frame["universe"] = "U7"
    diagnostics = _target_class_diagnostics(frame)
    assert len(diagnostics) == 2
    assert diagnostics["t1_exact_zero_count"].sum() == 1
    assert diagnostics["t2_top_tercile_n"].min() >= 1
    assert diagnostics["t2_bottom_tercile_n"].min() >= 1


def test_moving_block_bootstrap_is_reproducible():
    from scripts.global_macro_research.selector.oracle import _moving_block_ci

    values = np.arange(50, dtype=float)
    left = _moving_block_ci(values, 20, 200, 29)
    right = _moving_block_ci(values, 20, 200, 29)
    assert left == right
    assert left["n_dates"] == 50
    assert left["ci_low"] <= left["mean"] <= left["ci_high"]


def test_rank_metrics_uses_matched_hindsight_on_identical_cross_section():
    from scripts.global_macro_research.selector.oracle import _rank_metrics

    frame = pd.DataFrame({
        "valid_target": [True, True, True],
        "r_log": [0.20, 0.10, -0.10],
        # The score selects the 0.10 return, not the realized best 0.20.
        "candidate_score": [0.1, 0.9, 0.2],
    })
    result = _rank_metrics(frame, "candidate_score")
    assert result["n"] == 3
    assert result["top1_realized_log_return"] == pytest.approx(0.10)
    assert result["matched_hindsight_top1_return"] == pytest.approx(0.20)
    assert result["matched_hindsight_top_minus_mean_log_return"] == pytest.approx(
        0.20 - frame["r_log"].mean()
    )
    assert result["selection_regret_vs_matched_hindsight"] == pytest.approx(0.10)
    assert result["selection_regret_vs_matched_hindsight"] >= 0


def test_selected_top1_negative_is_not_same_as_all_candidates_negative():
    from scripts.global_macro_research.selector.oracle import _rank_metrics

    frame = pd.DataFrame({
        "valid_target": [True, True],
        "r_log": [0.10, -0.20],
        "candidate_score": [0.1, 0.9],
    })
    result = _rank_metrics(frame, "candidate_score")
    assert result["selected_top1_negative"] is True
    assert result["all_candidates_negative"] is False


def test_markdown_report_defaults_to_docs_not_data():
    from scripts.global_macro_research.selector.oracle import (
        DEFAULT_REPORT, _validate_report_path,
    )

    assert "docs" in DEFAULT_REPORT.parts
    assert DEFAULT_REPORT.name == "selector_stage_ii_oracle_report.md"
    assert "data" not in DEFAULT_REPORT.parts
    with pytest.raises(ValueError, match="under docs"):
        _validate_report_path(Path("data/gm_dataset/selector_oracle/report.md"))


def test_coverage_diagnostics_separates_target_and_h3b_gaps():
    from scripts.global_macro_research.selector.oracle import _coverage_diagnostics

    targets = _targets()
    ewma = pd.DataFrame([{
        "decision_date": targets.iloc[0]["decision_date"],
        "instrument_id": targets.iloc[0]["instrument_id"],
        "horizon_observations": 5,
        "forecast_rv": 0.04,
    }])
    panel = build_target_panel(targets, ewma)
    panel["universe"] = "U7"
    coverage = _coverage_diagnostics(panel)
    row = coverage.loc[coverage["instrument_id"].eq("A")].iloc[0]
    assert row["rows"] == 2
    assert row["valid_targets"] == 2
    assert row["t4_eligible_targets"] == 1
    assert row["valid_targets_without_h3b"] == 1
    assert row["h3b_pct_of_valid_targets"] == pytest.approx(50.0)


def test_t3_distribution_reports_log_and_simple_return_moments():
    from scripts.global_macro_research.selector.oracle import _t3_distribution

    panel = build_target_panel(_targets(), None)
    panel["universe"] = "U7"
    result = _t3_distribution(panel)
    assert len(result) == 1
    row = result.iloc[0]
    assert row["n"] == 6
    assert row["mean_log_return"] == pytest.approx(panel["r_log"].mean())
    assert row["positive_share_pct"] == pytest.approx(50.0)


def test_t3_distribution_counts_accepted_returns_invalid_for_log_transform():
    from scripts.global_macro_research.selector.oracle import _t3_distribution

    targets = _targets()
    targets.loc[0, "target_return"] = -1.0
    targets.loc[0, "r_log"] = np.nan
    panel = build_target_panel(targets, None)
    panel["universe"] = "U7"
    result = _t3_distribution(panel).iloc[0]
    assert result["n"] == 5
    assert result["nonpositive_gross_wealth_rows"] == 1



def test_paired_target_bootstrap_detects_constant_improvement():
    from scripts.global_macro_research.selector.oracle import _paired_target_bootstrap

    baseline = np.asarray([0.01, -0.02, 0.03, -0.01, 0.02, 0.01] * 4)
    candidate = baseline + 0.005
    rows = _paired_target_bootstrap(
        baseline, candidate, block_length=3, repetitions=200, seed=17,
    )
    mean_row = next(row for row in rows if row["metric"] == "mean_log_return_diff")
    assert mean_row["difference_candidate_minus_t2"] == pytest.approx(0.005)
    assert mean_row["ci_low"] > 0
    assert mean_row["ci_high"] >= mean_row["ci_low"]


def test_holm_adjustment_is_monotone_and_bounded():
    from scripts.global_macro_research.selector.oracle import _holm_adjust

    p = pd.Series([0.01, 0.04, 0.03, 0.50])
    adjusted = _holm_adjust(p)
    assert adjusted.between(0, 1).all()
    assert adjusted.iloc[0] <= adjusted.iloc[2] <= adjusted.iloc[1] <= adjusted.iloc[3]
