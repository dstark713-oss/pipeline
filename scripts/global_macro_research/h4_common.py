from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from .volatility.data import (
    DEFAULT_DB,
    DEFAULT_DECISION_DB,
    PROCESSING_VERSION,
    InstrumentSeries,
    load_decision_dates,
)

ROOT = Path(__file__).resolve().parents[2]
INSTRUMENT_ID = "CNYRUB_TOM"
HORIZONS = (5, 20, 60)
PRIMARY_HORIZON = 20
MIN_TRAIN_ROWS = 756
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_REPETITIONS = 9999
BOOTSTRAP_SEED = 29


def load_h4_inputs(
    input_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
) -> tuple[dict, InstrumentSeries, np.ndarray]:
    """Read only CNYRUB_TOM and the canonical decision calendar."""
    if not input_db.exists():
        raise FileNotFoundError(f"Processed SQLite not found: {input_db}")
    conn = sqlite3.connect(input_db.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        if metadata.get("processing_version") != PROCESSING_VERSION:
            raise RuntimeError(
                f"Expected processing version {PROCESSING_VERSION}, "
                f"got {metadata.get('processing_version')}"
            )
        rows = conn.execute(
            """SELECT instrument_id, observation_date, close, status, continuity_segment
               FROM observations
               WHERE instrument_id = ?
               ORDER BY observation_date, source_candle_time""",
            (INSTRUMENT_ID,),
        ).fetchall()
    finally:
        conn.close()
    if not rows:
        raise RuntimeError(f"No observations found for {INSTRUMENT_ID}")
    usable = [dict(row) for row in rows if row["status"] == "USABLE" and row["close"] is not None]
    # If multiple usable records share a date, retain the final source-candle row.
    by_date = {}
    for row in usable:
        date_key = str(np.datetime64(row["observation_date"], "D"))
        by_date[date_key] = row
    usable = [by_date[key] for key in sorted(by_date)]
    dates = np.asarray([row["observation_date"] for row in usable], dtype="datetime64[D]")
    closes = np.asarray([row["close"] for row in usable], dtype=float)
    segments = np.asarray([row["continuity_segment"] for row in usable], dtype=int)
    if len(dates) < 2:
        raise RuntimeError(f"Insufficient usable observations for {INSTRUMENT_ID}")
    returns = np.full(len(dates), np.nan, dtype=float)
    valid = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
    indices = np.flatnonzero(valid) + 1
    returns[indices] = np.log(closes[indices] / closes[indices - 1])
    series = InstrumentSeries(
        INSTRUMENT_ID,
        dates,
        closes,
        segments,
        returns,
        np.asarray([row["status"] for row in usable], dtype=object),
    )
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    return metadata, series, decision_dates


def build_feature_target_panel(
    series: InstrumentSeries,
    decision_dates: np.ndarray,
    feature_name: str,
    feature_fn: Callable,
    feature_kind: str,
) -> pd.DataFrame:
    """Strict-prior feature and future cumulative log-return labels for one feature module."""
    rows = []
    seen_source_dates: set[str] = set()
    for raw_decision in decision_dates:
        decision = np.datetime64(raw_decision, "D")
        prior = int(np.searchsorted(series.dates, decision, side="left") - 1)
        future = int(np.searchsorted(series.dates, decision, side="left"))
        if prior < 0:
            continue
        source_date = series.dates[prior]
        source_key = str(source_date)
        if source_key in seen_source_dates:
            continue
        seen_source_dates.add(source_key)

        if feature_kind == "returns":
            feature = feature_fn(series.returns, prior)
        elif feature_kind == "price":
            feature = feature_fn(series.closes, series.segments, prior)
        else:
            raise ValueError(f"Unknown feature_kind: {feature_kind}")

        row = {
            "decision_date": pd.Timestamp(decision),
            "instrument_id": series.instrument_id,
            "source_close_date": pd.Timestamp(source_date),
            feature_name: float(feature),
        }
        for horizon in HORIZONS:
            end = future + horizon - 1
            value, status, end_date = np.nan, "NO_FUTURE_HORIZON", pd.NaT
            if future < len(series.dates) and end < len(series.dates):
                future_returns = series.returns[future : future + horizon]
                end_date = pd.Timestamp(series.dates[end])
                if (
                    len(future_returns) == horizon
                    and np.isfinite(future_returns).all()
                    and series.segments[prior] == series.segments[end]
                ):
                    value = float(future_returns.sum())
                    status = "OK"
                else:
                    status = "CONTINUITY_BREAK_OR_INVALID_RETURN"
            row[f"future_return_h{horizon}"] = value
            row[f"target_end_close_date_h{horizon}"] = end_date
            row[f"target_status_h{horizon}"] = status
        rows.append(row)

    panel = pd.DataFrame(rows)
    if panel.empty:
        raise RuntimeError("H4 feature/target panel is empty")
    panel["decision_date"] = pd.to_datetime(panel["decision_date"])
    panel["source_close_date"] = pd.to_datetime(panel["source_close_date"])
    for horizon in HORIZONS:
        panel[f"target_end_close_date_h{horizon}"] = pd.to_datetime(
            panel[f"target_end_close_date_h{horizon}"]
        )
    return panel.sort_values("decision_date").reset_index(drop=True)


def _ols_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray) -> np.ndarray:
    x_train = np.asarray(x_train, dtype=float).reshape(-1)
    y_train = np.asarray(y_train, dtype=float).reshape(-1)
    x_test = np.asarray(x_test, dtype=float).reshape(-1)
    design = np.column_stack([np.ones(len(x_train)), x_train])
    coefficients, *_ = np.linalg.lstsq(design, y_train, rcond=None)
    return coefficients[0] + coefficients[1] * x_test


def walk_forward(
    panel: pd.DataFrame,
    feature_name: str,
    min_train_rows: int = MIN_TRAIN_ROWS,
) -> pd.DataFrame:
    """Monthly expanding OLS; training labels must end before the test month starts."""
    output = []
    all_decision_dates = (
        pd.to_datetime(panel.decision_date).drop_duplicates().sort_values().reset_index(drop=True)
    )
    for horizon in HORIZONS:
        target_col = f"future_return_h{horizon}"
        end_col = f"target_end_close_date_h{horizon}"
        z = panel.copy()
        z[end_col] = pd.to_datetime(z[end_col], errors="coerce")
        valid = (
            np.isfinite(z[feature_name].to_numpy(float))
            & np.isfinite(z[target_col].to_numpy(float))
            & z[end_col].notna().to_numpy()
        )
        z = z.loc[valid].sort_values("decision_date").copy()
        z["fold_month"] = z.decision_date.dt.to_period("M")
        timeline_start = None
        timeline_positions = {}
        for month in sorted(z.fold_month.unique()):
            test = z.loc[z.fold_month.eq(month)].copy()
            cutoff = test.decision_date.min()
            train = z.loc[
                z.decision_date.lt(cutoff) & z[end_col].lt(cutoff)
            ].copy()
            if len(train) < min_train_rows:
                continue
            if timeline_start is None:
                timeline_start = cutoff
                timeline = all_decision_dates.loc[all_decision_dates.ge(timeline_start)]
                timeline_positions = {date: index for index, date in enumerate(timeline)}
            x_train = train[feature_name].to_numpy(float)
            y_train = train[target_col].to_numpy(float)
            x_test = test[feature_name].to_numpy(float)
            model_prediction = _ols_predict(x_train, y_train, x_test)
            train_mean = float(y_train.mean())
            for index, (_, row) in enumerate(test.iterrows()):
                output.append({
                    "model": feature_name,
                    "instrument_id": INSTRUMENT_ID,
                    "horizon": horizon,
                    "decision_date": row.decision_date,
                    "source_close_date": row.source_close_date,
                    "target_end_date": row[end_col],
                    "train_max_target_end_date": pd.Timestamp(train[end_col].max()),
                    "timeline_position": int(timeline_positions[row.decision_date]),
                    "timeline_length": int(len(timeline_positions)),
                    "actual": float(row[target_col]),
                    "forecast_model": float(model_prediction[index]),
                    "forecast_zero": 0.0,
                    "forecast_expanding_mean": train_mean,
                    "train_n": int(len(train)),
                    "fold_month": str(month),
                })
    result = pd.DataFrame(output)
    if result.empty:
        raise RuntimeError(
            f"No H4 OOS forecasts for {feature_name}; check history and min_train_rows"
        )
    return result.sort_values(["horizon", "decision_date"]).reset_index(drop=True)


def metric_row(actual: np.ndarray, forecast: np.ndarray) -> dict:
    y = np.asarray(actual, dtype=float)
    p = np.asarray(forecast, dtype=float)
    valid = np.isfinite(y) & np.isfinite(p)
    y, p = y[valid], p[valid]
    if not len(y):
        return {
            "n": 0, "mse": np.nan, "rmse": np.nan, "mae": np.nan,
            "pearson_ic": np.nan, "directional_accuracy": np.nan,
        }
    mse = float(np.mean(np.square(y - p)))
    ic = (
        float(np.corrcoef(y, p)[0, 1])
        if len(y) > 2 and np.std(y) > 0 and np.std(p) > 0 else np.nan
    )
    return {
        "n": int(len(y)),
        "mse": mse,
        "rmse": float(np.sqrt(mse)),
        "mae": float(np.mean(np.abs(y - p))),
        "pearson_ic": ic,
        "directional_accuracy": float(np.mean((y > 0) == (p > 0))),
    }


def _block_indices(n: int, repetitions: int, block: int, rng: np.random.Generator) -> np.ndarray:
    blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(repetitions, blocks))
    offsets = np.arange(block)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(repetitions, -1)[:, :n]


def paired_loss_bootstrap(
    loss_delta: np.ndarray,
    repetitions: int = BOOTSTRAP_REPETITIONS,
    block: int = BOOTSTRAP_BLOCK,
    seed: int = BOOTSTRAP_SEED,
) -> dict:
    """Circular moving-block bootstrap of model-minus-baseline squared-error loss."""
    values = np.asarray(loss_delta, dtype=float)
    valid_mask = np.isfinite(values)
    n = int(valid_mask.sum())
    timeline_n = len(values)
    observed = float(np.nanmean(values)) if n else np.nan
    if timeline_n < 2 * block or n < 2:
        return {
            "n": n, "timeline_n": timeline_n, "delta_mse": observed,
            "ci95_low": np.nan, "ci95_high": np.nan, "p_value": np.nan,
            "valid_reps": 0, "effective_n_median": np.nan,
        }
    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan, dtype=float)
    effective_n = np.zeros(repetitions, dtype=int)
    for start in range(0, repetitions, 256):
        count = min(256, repetitions - start)
        indices = _block_indices(timeline_n, count, block, rng)
        sampled = values[indices]
        counts = np.isfinite(sampled).sum(axis=1)
        sums = np.nansum(sampled, axis=1)
        batch_values = np.divide(
            sums, counts, out=np.full(count, np.nan), where=counts > 0
        )
        boot[start : start + count] = batch_values
        effective_n[start : start + count] = counts
    finite = boot[np.isfinite(boot)]
    if not len(finite):
        low = high = p_value = np.nan
    else:
        low, high = np.quantile(finite, [0.025, 0.975])
        centered = finite - observed
        p_value = (
            np.count_nonzero(np.abs(centered) >= abs(observed)) + 1
        ) / (len(finite) + 1)
    return {
        "n": n, "timeline_n": timeline_n, "delta_mse": observed,
        "ci95_low": float(low), "ci95_high": float(high),
        "p_value": float(p_value), "valid_reps": int(len(finite)),
        "effective_n_median": float(np.median(effective_n[np.isfinite(boot)]))
        if len(finite) else np.nan,
    }


def holm(p_values: list[float], family_size: int = 4) -> list[float]:
    values = np.asarray(p_values, dtype=float)
    adjusted = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    order = valid[np.argsort(values[valid])]
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (family_size - rank) * values[index])
        adjusted[index] = min(1.0, running)
    return adjusted.tolist()


def evaluate_predictions(
    predictions: pd.DataFrame,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    metrics = []
    annual = []
    paired = []
    forecast_columns = {
        "trend_model": "forecast_model",
        "zero": "forecast_zero",
        "expanding_mean": "forecast_expanding_mean",
    }
    for (model, horizon), group in predictions.groupby(["model", "horizon"]):
        for label, column in forecast_columns.items():
            row = metric_row(group.actual.to_numpy(float), group[column].to_numpy(float))
            metrics.append({"model": model, "horizon": int(horizon), "forecast": label, **row})
            dated = group.assign(year=pd.to_datetime(group.decision_date).dt.year)
            for year, year_group in dated.groupby("year"):
                annual.append({
                    "model": model, "horizon": int(horizon), "forecast": label,
                    "year": int(year),
                    **metric_row(year_group.actual.to_numpy(float), year_group[column].to_numpy(float)),
                })
        for baseline in ("zero", "expanding_mean"):
            baseline_col = forecast_columns[baseline]
            delta = (
                np.square(group.forecast_model.to_numpy(float) - group.actual.to_numpy(float))
                - np.square(group[baseline_col].to_numpy(float) - group.actual.to_numpy(float))
            )
            timeline_delta = np.full(int(group.timeline_length.max()), np.nan)
            timeline_delta[group.timeline_position.to_numpy(int)] = delta
            if int(horizon) == PRIMARY_HORIZON:
                infer = paired_loss_bootstrap(
                    timeline_delta,
                    repetitions=bootstrap_repetitions,
                    seed=BOOTSTRAP_SEED + (0 if baseline == "zero" else 101),
                )
            else:
                infer = {
                    "n": int(np.isfinite(delta).sum()), "timeline_n": int(len(timeline_delta)),
                    "delta_mse": float(np.mean(delta)),
                    "ci95_low": np.nan, "ci95_high": np.nan,
                    "p_value": np.nan, "valid_reps": 0, "effective_n_median": np.nan,
                }
            paired.append({
                "model": model, "horizon": int(horizon), "baseline": baseline,
                "test_family": "primary" if int(horizon) == PRIMARY_HORIZON else "secondary",
                **infer,
            })
    paired_frame = pd.DataFrame(paired)
    primary_mask = paired_frame.horizon.eq(PRIMARY_HORIZON)
    primary_p = paired_frame.loc[primary_mask, "p_value"].tolist()
    paired_frame["holm_p_family4"] = np.nan
    paired_frame.loc[primary_mask, "holm_p_family4"] = holm(primary_p, family_size=4)
    return pd.DataFrame(metrics), pd.DataFrame(annual), paired_frame


def write_report(
    path: Path,
    predictions: pd.DataFrame,
    metrics: pd.DataFrame,
    annual: pd.DataFrame,
    paired: pd.DataFrame,
    feature_descriptions: dict[str, str],
    bootstrap_repetitions: int,
) -> None:
    def fmt(value):
        return "NA" if pd.isna(value) else f"{value:.7g}"

    lines = [
        "# H4-A — CNY/RUB own-series trend baseline",
        "",
        "Status: generated from the local user run; results require review.",
        "",
        "## Frozen question",
        "",
        "Does a simple own-series trend feature contain out-of-sample information about future CNY/RUB cumulative log return?",
        "",
        "This is a directional/return-prediction research test, not a risk-management evaluation or a trading strategy.",
        "",
        "## Feature modules",
        "",
    ]
    for model, description in feature_descriptions.items():
        lines.append(f"- {model}: {description}")
    lines += [
        "",
        "Momentum and linear-regression-slope features are computed in separate modules and evaluated independently. No combined model is fitted.",
        "",
        "## Frozen protocol",
        "",
        f"- Instrument: {INSTRUMENT_ID} only; strict-prior features from the canonical decision calendar.",
        "- Targets: future cumulative log returns H5, H20 and H60; H20 is primary, H5/H60 secondary.",
        f"- Monthly expanding walk-forward; minimum {MIN_TRAIN_ROWS} complete training rows.",
        "- Training rows must have decision_date before the test month and the full forward target interval must end before the test month starts.",
        "- Each feature enters a separate one-dimensional OLS forecast with intercept; no feature scaling, tuning or OOS parameter search.",
        "- Baselines: zero-return forecast and expanding historical mean, evaluated on the same OOS dates.",
        f"- Primary inference: paired squared-error loss, circular moving-block bootstrap ({bootstrap_repetitions} reps, block {BOOTSTRAP_BLOCK}, seed {BOOTSTRAP_SEED}); Holm family size 4 across two models × two baselines at H20.",
        "- H5/H60 metrics and loss differences are secondary/descriptive; they do not add to the confirmatory family.",
        "- Annual metrics are descriptive stability diagnostics; no annual significance fishing.",
        "- Any bootstrap repetition count below the frozen 9,999 is a smoke/debug run and is not inferential.",
        "",
        "## OOS metrics",
        "",
        "| Feature module | Horizon | Forecast | N | MSE | RMSE | MAE | Pearson IC | Directional accuracy |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in metrics.sort_values(["model", "horizon", "forecast"]).itertuples():
        lines.append(
            f"| {row.model} | H{row.horizon} | {row.forecast} | {row.n} | {fmt(row.mse)} | "
            f"{fmt(row.rmse)} | {fmt(row.mae)} | {fmt(row.pearson_ic)} | {fmt(row.directional_accuracy)} |"
        )
    lines += [
        "",
        "## Paired incremental loss: trend model minus baseline",
        "",
        "Negative ΔMSE favors the trend model. Primary H20 tests use block-bootstrap intervals and Holm correction; secondary horizons are descriptive.",
        "",
        "| Feature module | H | Baseline | valid N | timeline N | median bootstrap N | ΔMSE | 95% block CI | raw p | Holm p (family=4) |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in paired.sort_values(["model", "horizon", "baseline"]).itertuples():
        ci = f"[{fmt(row.ci95_low)}, {fmt(row.ci95_high)}]" if row.horizon == PRIMARY_HORIZON else "secondary"
        lines.append(
            f"| {row.model} | H{row.horizon} | {row.baseline} | {row.n} | {row.timeline_n} | "
            f"{fmt(row.effective_n_median)} | {fmt(row.delta_mse)} | {ci} | "
            f"{fmt(row.p_value)} | {fmt(row.holm_p_family4)} |"
        )
    lines += [
        "",
        "## Annual stability",
        "",
        "Annual metrics are descriptive and must be read with their sample sizes. They are not independent confirmations.",
        "",
        "| Feature module | H | Forecast | Year | N | MSE | RMSE | Pearson IC | Directional accuracy |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in annual.sort_values(["model", "horizon", "forecast", "year"]).itertuples():
        lines.append(
            f"| {row.model} | H{row.horizon} | {row.forecast} | {row.year} | {row.n} | "
            f"{fmt(row.mse)} | {fmt(row.rmse)} | {fmt(row.pearson_ic)} | {fmt(row.directional_accuracy)} |"
        )
    lines += [
        "",
        "## Interpretation guardrails",
        "",
        "- A lower point MSE is not sufficient for survival; use the paired interval and Holm-adjusted primary p-value.",
        "- A result concentrated in one calendar period is not robust evidence of persistent trend information.",
        "- No high-volatility interaction, autocorrelation, path-quality feature, classifier, tree or boosting model is included in H4-A.",
        "- No strategy returns, position sizing, risk-module or portfolio conclusions are produced.",
        f"- OOS prediction rows: {len(predictions)}.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_h4_a(
    input_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
    output_dir: Path = ROOT / "data" / "gm_dataset" / "h4_a",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h4_a_trend_report.md",
    min_train_rows: int = MIN_TRAIN_ROWS,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> dict:
    from . import h4_momentum, h4_linreg_slope

    if min_train_rows < 2:
        raise ValueError("min_train_rows must be at least 2")
    if bootstrap_repetitions < 1:
        raise ValueError("bootstrap_repetitions must be positive")
    started = time.perf_counter()
    metadata, series, decision_dates = load_h4_inputs(input_db, decision_panel_db)
    feature_specs = [
        (
            h4_momentum.FEATURE_NAME, h4_momentum.feature_value, "returns",
            "sum of the last 20 usable close-to-close log returns",
        ),
        (
            h4_linreg_slope.FEATURE_NAME, h4_linreg_slope.feature_value, "price",
            "OLS slope of log close against time over the last 60 usable closes",
        ),
    ]
    all_predictions = []
    all_panels = []
    descriptions = {}
    for feature_name, feature_fn, feature_kind, description in feature_specs:
        panel = build_feature_target_panel(
            series, decision_dates, feature_name, feature_fn, feature_kind
        )
        predictions = walk_forward(panel, feature_name, min_train_rows)
        all_panels.append(panel)
        all_predictions.append(predictions)
        descriptions[feature_name] = description

    combined = pd.concat(all_predictions, ignore_index=True)
    metrics, annual, paired = evaluate_predictions(combined, bootstrap_repetitions)
    output_dir.mkdir(parents=True, exist_ok=True)
    for feature_name, panel, predictions in zip(
        descriptions.keys(), all_panels, all_predictions
    ):
        model_dir = output_dir / feature_name
        model_dir.mkdir(parents=True, exist_ok=True)
        panel.to_csv(model_dir / "feature_target_panel.csv", index=False)
        predictions.to_csv(model_dir / "oos_predictions.csv", index=False)
        metrics.loc[metrics.model.eq(feature_name)].to_csv(model_dir / "oos_metrics.csv", index=False)
        annual.loc[annual.model.eq(feature_name)].to_csv(model_dir / "annual_oos_metrics.csv", index=False)
        paired.loc[paired.model.eq(feature_name)].to_csv(model_dir / "paired_baseline_tests.csv", index=False)
    metrics.to_csv(output_dir / "oos_metrics_all.csv", index=False)
    annual.to_csv(output_dir / "annual_oos_metrics_all.csv", index=False)
    paired.to_csv(output_dir / "paired_baseline_tests_all.csv", index=False)
    combined.to_csv(output_dir / "oos_predictions_all.csv", index=False)
    write_report(
        report_path, combined, metrics, annual, paired, descriptions, bootstrap_repetitions
    )
    run_metadata = {
        "status": "COMPLETED",
        "instrument_id": INSTRUMENT_ID,
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "feature_modules": list(descriptions),
        "horizons": list(HORIZONS),
        "primary_horizon": PRIMARY_HORIZON,
        "min_train_rows": min_train_rows,
        "bootstrap_repetitions": bootstrap_repetitions,
        "inference_status": "PREREGISTERED" if bootstrap_repetitions == BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
        "bootstrap_block": BOOTSTRAP_BLOCK,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "decision_dates": int(len(decision_dates)),
        "usable_instrument_observations": int(len(series.dates)),
        "oos_prediction_rows": int(len(combined)),
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "note": "User-local execution required; commit does not imply runtime verification.",
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(run_metadata, indent=2, sort_keys=True), encoding="utf-8"
    )
    return run_metadata
