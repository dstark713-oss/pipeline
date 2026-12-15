"""
AUTHOR TOY — NON-RESEARCH.
This experiment is intentionally outside Global Macro Research / Stage 2.
It is an exploratory demonstration, not a validated signal or trading strategy.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "author_toys/price_interaction_boosting/output"
DEFAULT_REPORT = ROOT / "author_toys/price_interaction_boosting/RESULTS.md"

# Fixed toy universe. These are the four and only four price series in this toy.
INSTRUMENTS = {
    "IMOEX": "IMOEX",
    "BRENT_FUT_YAHOO": "BRENT",
    "CNYRUB_TOM": "CNYRUB",
    "RGBI": "RGBI",
}
LAGS = (1, 2, 3, 5, 10, 20)
HORIZONS = (1, 5, 20)
MAX_FEATURE_AGE_DAYS = 3
TRAIN_FRACTION = 0.70
MIN_TRAIN_ROWS = 300
RANDOM_STATE = 29

# Small fixed models. max_depth=1 is additive across features; depth=2 can
# create a two-split conditional rule and therefore represent pairwise interactions.
MODEL_PARAMS = {
    "n_estimators": 80,
    "learning_rate": 0.03,
    "min_samples_leaf": 30,
    "subsample": 0.8,
    "loss": "huber",
    "random_state": RANDOM_STATE,
}


def readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def load_series(conn: sqlite3.Connection, instrument_id: str) -> dict[str, Any]:
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment
           FROM observations
           WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""",
        (instrument_id,),
    ).fetchall()
    by_day = {str(r["observation_date"])[:10]: dict(r) for r in rows}
    usable = [
        by_day[d] for d in sorted(by_day)
        if by_day[d]["status"] == "USABLE"
        and by_day[d]["close"] is not None
        and float(by_day[d]["close"]) > 0
    ]
    dates = pd.to_datetime([r["observation_date"] for r in usable])
    return {
        "dates": dates,
        "close": np.asarray([float(r["close"]) for r in usable], dtype=float),
        "segments": np.asarray([int(r["continuity_segment"]) for r in usable], dtype=int),
        "n": len(usable),
    }


def prior_index(series: dict[str, Any], decision: pd.Timestamp) -> int:
    return int(series["dates"].searchsorted(decision, side="left") - 1)


def lagged_one_step_return(series: dict[str, Any], decision: pd.Timestamp, lag: int) -> float:
    """One-observation log return at lag k, using only closes before decision."""
    prior = prior_index(series, decision)
    end = prior - lag + 1
    start = end - 1
    if start < 0:
        return np.nan
    if series["segments"][start] != series["segments"][end]:
        return np.nan
    return float(np.log(series["close"][end] / series["close"][start]))


def forward_log_return(series: dict[str, Any], decision: pd.Timestamp,
                       horizon: int) -> tuple[float, pd.Timestamp | pd.NaT]:
    """From last close strictly before D to the H-th usable close on/after D."""
    dates = series["dates"]
    start = int(dates.searchsorted(decision, side="right"))
    prior, end = start - 1, start + horizon - 1
    if prior < 0 or end >= len(dates):
        return np.nan, pd.NaT
    if not np.all(series["segments"][prior:end + 1] == series["segments"][prior]):
        return np.nan, pd.NaT
    return float(np.log(series["close"][end] / series["close"][prior])), dates[end]


def build_feature_panel(series: dict[str, dict[str, Any]],
                        decision_dates: list[str]) -> tuple[pd.DataFrame, dict]:
    rows = []
    rejected = {
        "stale_or_missing_instrument": 0,
        "insufficient_lag_history_or_continuity": 0,
    }
    feature_names = [
        f"{alias.lower()}_ret_lag{lag}"
        for alias in INSTRUMENTS.values() for lag in LAGS
    ]
    for raw_date in decision_dates:
        decision = pd.Timestamp(raw_date)
        row: dict[str, Any] = {"decision_date": decision}
        valid = True
        for instrument_id, alias in INSTRUMENTS.items():
            item = series[instrument_id]
            idx = prior_index(item, decision)
            if idx < 0 or (decision - item["dates"][idx]).days > MAX_FEATURE_AGE_DAYS:
                rejected["stale_or_missing_instrument"] += 1
                valid = False
                break
            for lag in LAGS:
                value = lagged_one_step_return(item, decision, lag)
                if not np.isfinite(value):
                    rejected["insufficient_lag_history_or_continuity"] += 1
                    valid = False
                    break
                row[f"{alias.lower()}_ret_lag{lag}"] = value
            if not valid:
                break
        if valid:
            rows.append(row)
    panel = pd.DataFrame(rows)
    if panel.empty:
        raise RuntimeError("No complete feature rows; inspect instrument coverage and continuity.")
    panel = panel.sort_values("decision_date").reset_index(drop=True)
    return panel, {
        "feature_rows_n": len(panel),
        "feature_names": feature_names,
        "lags": list(LAGS),
        "instruments": list(INSTRUMENTS),
        "rejected_decisions": rejected,
        "feature_rule": "One-observation log returns at lags 1,2,3,5,10,20 for all four instruments; only usable closes strictly before decision; max feature age 3 calendar days.",
    }


def build_target_panel(features: pd.DataFrame, series: dict[str, dict[str, Any]],
                       target_id: str, horizon: int) -> pd.DataFrame:
    rows = []
    target = series[target_id]
    for decision in features["decision_date"]:
        value, end = forward_log_return(target, pd.Timestamp(decision), horizon)
        rows.append({"decision_date": decision, "target": value, "target_end": end})
    out = features.merge(pd.DataFrame(rows), on="decision_date", how="inner")
    out = out.loc[np.isfinite(out["target"]) & out["target_end"].notna()].copy()
    return out.sort_values("decision_date").reset_index(drop=True)


def make_model(depth: int) -> GradientBoostingRegressor:
    return GradientBoostingRegressor(max_depth=depth, **MODEL_PARAMS)


def regression_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mse = float(np.mean((actual - predicted) ** 2))
    mae = float(np.mean(np.abs(actual - predicted)))
    variance = float(np.sum((actual - actual.mean()) ** 2))
    r2 = 1.0 - float(np.sum((actual - predicted) ** 2)) / variance if variance > 0 else np.nan
    direction = float(np.mean(np.sign(actual) == np.sign(predicted)))
    return {"mse": mse, "mae": mae, "r2": r2, "directional_accuracy": direction}


def split_train_test(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.Timestamp]:
    if len(frame) < MIN_TRAIN_ROWS + 50:
        raise RuntimeError(f"Insufficient sample: {len(frame)} complete rows.")
    split_idx = int(np.floor(len(frame) * TRAIN_FRACTION))
    cutoff = pd.Timestamp(frame.iloc[split_idx]["decision_date"])
    test = frame.loc[frame["decision_date"] >= cutoff].copy()
    train = frame.loc[
        (frame["decision_date"] < cutoff) & (frame["target_end"] < cutoff)
    ].copy()
    if len(train) < MIN_TRAIN_ROWS or test.empty:
        raise RuntimeError(
            f"Insufficient purged split: train={len(train)}, test={len(test)}, cutoff={cutoff.date()}."
        )
    return train, test, cutoff


def feature_instrument(feature_name: str) -> str:
    return feature_name.split("_ret_lag", 1)[0]


def interaction_split_diagnostics(model: GradientBoostingRegressor,
                                  feature_names: list[str]) -> dict:
    counts: dict[str, int] = {}
    total_paths = 0
    cross_asset_paths = 0
    for estimator in model.estimators_.ravel():
        tree = estimator.tree_
        for parent in range(tree.node_count):
            left, right = tree.children_left[parent], tree.children_right[parent]
            if left < 0:
                continue
            root_feature = feature_names[tree.feature[parent]]
            for child in (left, right):
                if tree.children_left[child] < 0:
                    continue
                child_feature = feature_names[tree.feature[child]]
                total_paths += 1
                a, b = feature_instrument(root_feature), feature_instrument(child_feature)
                if a != b:
                    cross_asset_paths += 1
                    pair = "|".join(sorted((a, b)))
                    counts[pair] = counts.get(pair, 0) + 1
    return {
        "two_split_paths_n": total_paths,
        "cross_instrument_two_split_paths_n": cross_asset_paths,
        "cross_instrument_path_share": cross_asset_paths / total_paths if total_paths else 0.0,
        "cross_instrument_pair_counts": dict(sorted(counts.items(), key=lambda x: (-x[1], x[0]))),
        "interpretation": "Tree-path counts show that a later split conditions on an earlier split from another instrument. This is a structural diagnostic, not proof of a stable economic interaction or causality.",
    }


def run(processed_db: Path = DEFAULT_PROCESSED, panel_db: Path = DEFAULT_PANEL,
        output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT) -> dict:
    with closing(readonly(processed_db)) as conn:
        series = {iid: load_series(conn, iid) for iid in INSTRUMENTS}
        metadata = {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM metadata")}
    with closing(readonly(panel_db)) as conn:
        panel_meta = {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM metadata")}
        decisions = [r["decision_date"] for r in conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        )]
    if metadata.get("processing_version") != panel_meta.get("source_processing_version"):
        raise RuntimeError("Processed database and decision panel lineage do not match.")
    if metadata.get("source_inventory_fingerprint") != panel_meta.get("source_inventory_fingerprint"):
        raise RuntimeError("Processed database and decision panel fingerprints do not match.")
    if any(series[iid]["n"] == 0 for iid in INSTRUMENTS):
        raise RuntimeError("One or more fixed toy instruments has no usable observations.")

    features, feature_meta = build_feature_panel(series, decisions)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_metrics, all_importance, all_interactions, all_predictions = [], [], [], []
    for target_id, alias in INSTRUMENTS.items():
        own_features = [f"{alias.lower()}_ret_lag{lag}" for lag in LAGS]
        for horizon in HORIZONS:
            frame = build_target_panel(features, series, target_id, horizon)
            train, test, cutoff = split_train_test(frame)
            y_train = train["target"].to_numpy(float)
            y_test = test["target"].to_numpy(float)
            variants = {
                "OWN_ONLY_DEPTH2": (own_features, 2),
                "ALL_ASSETS_ADDITIVE_DEPTH1": (feature_meta["feature_names"], 1),
                "ALL_ASSETS_INTERACTION_DEPTH2": (feature_meta["feature_names"], 2),
            }
            predictions = {}
            fitted_models = {}
            for name, (cols, depth) in variants.items():
                model = make_model(depth)
                model.fit(train[cols].to_numpy(float), y_train)
                pred = model.predict(test[cols].to_numpy(float))
                predictions[name] = pred
                fitted_models[name] = model
                metric = regression_metrics(y_test, pred)
                all_metrics.append({
                    "target": alias, "horizon": horizon, "model": name,
                    "train_n": len(train), "test_n": len(test),
                    "test_start": cutoff.strftime("%Y-%m-%d"),
                    **metric,
                })
                if name != "OWN_ONLY_DEPTH2":
                    for feature, importance in zip(cols, model.feature_importances_):
                        all_importance.append({
                            "target": alias, "horizon": horizon, "model": name,
                            "feature": feature, "instrument": feature_instrument(feature),
                            "importance": float(importance),
                        })
                if name == "ALL_ASSETS_INTERACTION_DEPTH2":
                    diag = interaction_split_diagnostics(model, cols)
                    all_interactions.append({
                        "target": alias, "horizon": horizon, "model": name, **diag,
                    })
            for i, (_, row) in enumerate(test.iterrows()):
                all_predictions.append({
                    "target": alias, "horizon": horizon,
                    "decision_date": row["decision_date"],
                    "target_end": row["target_end"],
                    "actual": float(y_test[i]),
                    **{k.lower(): float(v[i]) for k, v in predictions.items()},
                })

    metrics = pd.DataFrame(all_metrics)
    importance = pd.DataFrame(all_importance)
    interactions = pd.DataFrame(all_interactions)
    predictions = pd.DataFrame(all_predictions)
    metrics.to_csv(output_dir / "oos_metrics.csv", index=False)
    importance.to_csv(output_dir / "feature_importance.csv", index=False)
    interactions.to_json(output_dir / "interaction_diagnostics.json", orient="records", indent=2)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    metadata_out = {
        "classification": "AUTHOR TOY — NON-RESEARCH",
        "research_integration": False,
        "instruments": INSTRUMENTS,
        "feature_metadata": feature_meta,
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "decision_panel_fingerprint": panel_meta.get("source_inventory_fingerprint"),
        "split": "Chronological 70/30 by valid decision rows; training labels purged when target_end >= test_start.",
        "model_parameters": MODEL_PARAMS,
        "model_variants": {
            "OWN_ONLY_DEPTH2": "Target instrument lags only; depth 2.",
            "ALL_ASSETS_ADDITIVE_DEPTH1": "All four instruments' lags; depth 1 stumps, no feature-feature split paths.",
            "ALL_ASSETS_INTERACTION_DEPTH2": "All four instruments' lags; depth 2, permits pairwise conditional splits.",
        },
        "horizons": HORIZONS,
        "no_hyperparameter_search": True,
        "no_portfolio_or_execution_metrics": True,
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata_out, indent=2, default=str), encoding="utf-8"
    )
    report = render_report(metrics, importance, interactions, feature_meta, metadata_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(f"AUTHOR TOY complete: {len(metrics)} model evaluations; report={report_path}")
    return {
        "metrics": metrics, "importance": importance,
        "interactions": interactions, "predictions": predictions,
        "metadata": metadata_out, "report": report,
    }


def render_report(metrics: pd.DataFrame, importance: pd.DataFrame,
                  interactions: pd.DataFrame, feature_meta: dict,
                  metadata_out: dict) -> str:
    lines = [
        "# AUTHOR TOY — Price interaction boosting", "",
        "> NON-RESEARCH / NON-PRODUCTION. This is an author's exploratory toy. It is not part of Global Macro Research, Stage 2, the hypothesis pool, or any trading/portfolio system.", "",
        "## Question", "",
        "Can a small gradient-boosting model extract useful out-of-sample information from lagged returns of the target instrument and the other three markets, and does allowing depth-2 conditional splits help over an additive depth-1 model?", "",
        "## Fixed setup", "",
        "- Instruments: IMOEX, Brent, CNY/RUB, RGBI. Each instrument is a separate target run.",
        "- Features: one-observation log-return lags 1, 2, 3, 5, 10, 20 for all four instruments; no pre-imposed correlations or hand-built cross terms.",
        "- Targets: forward cumulative log return H1, H5, H20 for each target.",
        "- Models: own-only depth-2; all-assets depth-1 additive stumps; all-assets depth-2 interaction-capable trees.",
        "- Chronological 70/30 split; training labels purged if target end is on/after test start.",
        "- Fixed small GradientBoostingRegressor: 80 estimators, learning rate 0.03, min leaf 30, subsample 0.8, Huber loss, seed 29.",
        "- No hyperparameter search, no significance claims, no portfolio/transaction-cost metrics.", "",
        "## Feature coverage", "",
        f"- Complete feature rows: {feature_meta['feature_rows_n']}",
        f"- Rejections: {json.dumps(feature_meta['rejected_decisions'], ensure_ascii=False)}", "",
        "## OOS metrics", "",
        "| Target | Horizon | Model | Train N | Test N | MSE | MAE | R² | Direction accuracy |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in metrics.itertuples():
        lines.append(
            f"| {row.target} | H{row.horizon} | {row.model} | {row.train_n} | {row.test_n} | "
            f"{row.mse:.8g} | {row.mae:.8g} | {row.r2:.4f} | {row.directional_accuracy:.3f} |"
        )
    lines += ["", "## Top features by impurity importance", "",
              "Importance is a model-internal ranking, not a causal or inferential measure.", ""]
    for (target, horizon, model), group in importance.groupby(["target", "horizon", "model"]):
        lines.append(f"### {target} H{horizon} / {model}")
        for row in group.nlargest(8, "importance").itertuples():
            lines.append(f"- {row.feature}: {row.importance:.4f}")
        lines.append("")
    lines += ["## Cross-instrument conditional split diagnostics", "",
              "A path is counted when a depth-2 tree first splits on one instrument and a child split uses another instrument. This says the fitted trees used conditional partitions; it does not prove a robust economic interaction.", ""]
    for row in interactions.itertuples():
        lines.append(
            f"- {row.target} H{row.horizon}: cross-instrument two-split paths "
            f"{row.cross_instrument_two_split_paths_n}/{row.two_split_paths_n} "
            f"({row.cross_instrument_path_share:.1%}); pairs={json.dumps(row.cross_instrument_pair_counts, ensure_ascii=False)}"
        )
    lines += ["", "## Interpretation limits", "",
              "- Better test MSE for depth-2 than depth-1 is exploratory evidence that conditional nonlinear splits may help in this one chronological holdout.",
              "- It is not proof of causality, stable alpha, a market regime, or tradable profitability.",
              "- A single holdout and fixed model are deliberately used to keep this a toy, not a research program.",
              "- Do not move results into Global Macro Research or the hypothesis pool without a separately approved research design.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="AUTHOR TOY — NON-RESEARCH price interaction boosting")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    run(args.processed_db, args.decision_panel_db, args.output_dir, args.report)


if __name__ == "__main__":
    main()
