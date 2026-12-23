from __future__ import annotations

import os
import sqlite3
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from .config import FACTOR_IDS, TARGET_IDS

ROLLING_WINDOW = 252
STREAMS = {"FACTOR": "factor_component", "RESIDUAL": "residual_component"}


def _acf(x: np.ndarray, lag: int) -> float:
    if len(x) <= lag:
        return float("nan")
    a, b = x[:-lag], x[lag:]
    if np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def _stats(values: np.ndarray) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if not len(x):
        raise ValueError("Cannot calculate diagnostics on an empty series.")
    m = float(x.mean())
    centered = x - m
    v = float(np.mean(centered ** 2))
    s = float(np.sqrt(v))
    q = np.quantile(x, [0.01, 0.05, 0.5, 0.95, 0.99])
    return {
        "n": int(len(x)), "mean": m, "std": s,
        "min": float(x.min()), "max": float(x.max()),
        "skew": float(np.mean(centered ** 3) / s ** 3) if s else float("nan"),
        "excess_kurtosis": float(np.mean(centered ** 4) / v ** 2 - 3) if v else float("nan"),
        "q01": float(q[0]), "q05": float(q[1]), "median": float(q[2]),
        "q95": float(q[3]), "q99": float(q[4]), "max_abs": float(np.max(np.abs(x))),
        "acf_1": _acf(x, 1), "acf_5": _acf(x, 5), "acf_20": _acf(x, 20),
        "abs_acf_1": _acf(np.abs(x), 1), "abs_acf_5": _acf(np.abs(x), 5),
        "sq_acf_1": _acf(x ** 2, 1), "sq_acf_5": _acf(x ** 2, 5),
    }


def analyze_components(components: pd.DataFrame) -> dict[str, pd.DataFrame]:
    required = {
        "target_id", "interval_end_date", "target_return", "factor_component",
        "residual_component", "condition_number", "status",
        *[f"beta_{f}" for f in FACTOR_IDS],
    }
    missing = sorted(required - set(components.columns))
    if missing:
        raise ValueError(f"Missing component columns: {missing}")
    valid = components.loc[components["status"].eq("OK")].copy()
    if valid.empty:
        raise ValueError("No successfully decomposed component rows.")
    valid["year"] = pd.to_datetime(valid["interval_end_date"]).dt.year

    streams, annual, rolling, relations, betas, beta_annual = [], [], [], [], [], []
    for target in TARGET_IDS:
        frame = valid.loc[valid["target_id"].eq(target)].sort_values("interval_end_date").reset_index(drop=True)
        if frame.empty:
            raise ValueError(f"No successful component rows for {target}.")
        for stream, col in STREAMS.items():
            streams.append({"target_id": target, "stream": stream, **_stats(frame[col].to_numpy())})
            for year, group in frame.groupby("year", sort=True):
                annual.append({"target_id": target, "stream": stream, "year": int(year), **_stats(group[col].to_numpy())})
            vals = frame[col].to_numpy(dtype=float)
            if len(vals) >= ROLLING_WINDOW:
                roll_mean = pd.Series(vals).rolling(ROLLING_WINDOW).mean()
                roll_std = pd.Series(vals).rolling(ROLLING_WINDOW).std(ddof=1)
                for i in range(ROLLING_WINDOW - 1, len(frame)):
                    rolling.append({
                        "target_id": target, "stream": stream,
                        "interval_end_date": frame.iloc[i]["interval_end_date"],
                        "mean_252": float(roll_mean.iloc[i]),
                        "std_252": float(roll_std.iloc[i]),
                    })

        f = frame["factor_component"].to_numpy(dtype=float)
        r = frame["residual_component"].to_numpy(dtype=float)
        y = frame["target_return"].to_numpy(dtype=float)
        vy, vf, vr = float(np.var(y, ddof=1)), float(np.var(f, ddof=1)), float(np.var(r, ddof=1))
        cov = float(np.cov(f, r, ddof=1)[0, 1])
        relations.append({
            "target_id": target, "n": len(frame),
            "factor_residual_correlation": float(np.corrcoef(f, r)[0, 1]),
            "factor_residual_covariance": cov, "target_variance": vy,
            "factor_variance": vf, "residual_variance": vr,
            "factor_variance_share": vf / vy if vy else float("nan"),
            "residual_variance_share": vr / vy if vy else float("nan"),
            "twice_covariance_share": 2 * cov / vy if vy else float("nan"),
            "variance_identity_error": vy - vf - vr - 2 * cov,
            "condition_median": float(frame["condition_number"].median()),
            "condition_p95": float(frame["condition_number"].quantile(.95)),
            "condition_max": float(frame["condition_number"].max()),
        })
        for factor in FACTOR_IDS:
            beta_col = f"beta_{factor}"
            betas.append({
                "target_id": target, "coefficient": beta_col,
                **_stats(frame[beta_col].to_numpy()),
            })
            for year, group in frame.groupby("year", sort=True):
                beta_annual.append({
                    "target_id": target, "coefficient": beta_col,
                    "year": int(year), **_stats(group[beta_col].to_numpy()),
                })
        if len(frame) >= ROLLING_WINDOW:
            for i in range(ROLLING_WINDOW - 1, len(frame)):
                w = frame.iloc[i - ROLLING_WINDOW + 1:i + 1]
                wy = w["target_return"]
                wv = float(wy.var(ddof=1))
                wf = float(w["factor_component"].var(ddof=1))
                wr = float(w["residual_component"].var(ddof=1))
                wc = float(w["factor_component"].cov(w["residual_component"]))
                rolling.append({
                    "target_id": target, "stream": "JOINT",
                    "interval_end_date": w.iloc[-1]["interval_end_date"],
                    "mean_252": float(wy.mean()), "std_252": float(np.sqrt(wv)),
                    "factor_variance_share": wf / wv if wv else float("nan"),
                    "residual_variance_share": wr / wv if wv else float("nan"),
                    "twice_covariance_share": 2 * wc / wv if wv else float("nan"),
                    "factor_residual_correlation": float(w["factor_component"].corr(w["residual_component"])),
                })
    rolling_frame = pd.DataFrame(rolling)
    rolling_summary_rows = []
    if not rolling_frame.empty:
        for (target, stream), group in rolling_frame.groupby(["target_id", "stream"], dropna=False):
            row = {"target_id": target, "stream": stream, "n_windows": int(len(group))}
            for column in ("mean_252", "std_252", "factor_variance_share",
                           "residual_variance_share", "twice_covariance_share",
                           "factor_residual_correlation"):
                if column in group and group[column].notna().any():
                    values = group[column].dropna()
                    row[f"{column}_median"] = float(values.median())
                    row[f"{column}_q05"] = float(values.quantile(.05))
                    row[f"{column}_q95"] = float(values.quantile(.95))
            rolling_summary_rows.append(row)
    return {
        "stream_summary": pd.DataFrame(streams),
        "annual_stability": pd.DataFrame(annual),
        "rolling_stability": rolling_frame,
        "rolling_summary": pd.DataFrame(rolling_summary_rows),
        "component_relationships": pd.DataFrame(relations),
        "coefficient_stability": pd.DataFrame(betas),
        "coefficient_annual_stability": pd.DataFrame(beta_annual),
    }


def load_component_database(path: Path) -> tuple[dict, pd.DataFrame]:
    if not path.exists():
        raise FileNotFoundError(f"C9.1 component database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        metadata = dict(conn.execute("SELECT key, value FROM metadata").fetchall())
        data = pd.read_sql_query("SELECT * FROM components", conn)
    finally:
        conn.close()
    return metadata, data


def _table(frame: pd.DataFrame, columns: list[str]) -> str:
    data = frame.loc[:, columns]
    head = "| " + " | ".join(columns) + " |"
    sep = "| " + " | ".join("---" for _ in columns) + " |"
    rows = ["| " + " | ".join(("NA" if pd.isna(v) else (f"{float(v):.5g}" if isinstance(v, (float, np.floating)) else str(v))) for v in row) + " |" for row in data.itertuples(index=False, name=None)]
    return "\n".join([head, sep, *rows])


def render_report(metadata: dict, d: dict[str, pd.DataFrame]) -> str:
    s, rel, annual, beta = d["stream_summary"], d["component_relationships"], d["annual_stability"], d["coefficient_stability"]
    lines = [
        "# C9.2 — Component EDA Report", "",
        f"- Source input fingerprint: {metadata.get('input_fingerprint', 'UNKNOWN')}",
        f"- Processing version: {metadata.get('processing_version', 'UNKNOWN')}",
        f"- Successful decomposition rows: {int(rel['n'].sum())}",
        f"- Rolling window: {ROLLING_WINDOW} common intervals", "",
        "## Distribution, tails and dependence", "",
        _table(s, ["target_id", "stream", "n", "mean", "std", "skew", "excess_kurtosis", "q01", "q05", "median", "q95", "q99", "max_abs", "acf_1", "acf_5", "acf_20", "abs_acf_1", "sq_acf_1"]), "",
        "ACF values are descriptive for signed, absolute and squared components; no significance tests are implied.", "",
        "## Factor/residual relationship and variance accounting", "",
        _table(rel, list(rel.columns)), "",
        "Var(target) = Var(FACTOR) + Var(RESIDUAL) + 2 Cov(FACTOR, RESIDUAL). Component variance shares need not sum to one without the covariance term.", "",
        "## Annual stability", "",
        _table(annual, ["target_id", "stream", "year", "n", "mean", "std", "skew", "excess_kurtosis", "acf_1", "abs_acf_1", "sq_acf_1"]), "",
        "## Rolling 252-interval stability summary", "",
        _table(d["rolling_summary"], list(d["rolling_summary"].columns)) if not d["rolling_summary"].empty else "No complete 252-interval windows.", "",
        "The full dated rolling series is retained in the diagnostic SQLite database.", "",
        "## Coefficient-path stability", "",
        _table(beta, ["target_id", "coefficient", "n", "mean", "std", "median", "q05", "q95", "min", "max", "max_abs"]), "",
        "### Annual coefficient stability", "",
        _table(d["coefficient_annual_stability"], ["target_id", "coefficient", "year", "n", "mean", "std", "median", "q05", "q95", "min", "max"]), "",
        "## Interpretation boundary", "",
        "- Diagnostics are descriptive; they do not establish stationarity or causal effects.",
        "- Extreme observations are retained. No winsorization, clipping, smoothing or deletion is applied.",
        "- The factor basis and estimator remain fixed as approved in C9.0.",
        "- Feature candidates are not selected from OOS results. Final component feature vectors and matched-baseline procedure remain subject to owner review and freeze.",
        "- No labels, classifier, walk-forward evaluation, trading rule or allocation is constructed in C9.2.", "",
    ]
    return "\n".join(lines)


def write_diagnostics(path: Path, source_metadata: dict, diagnostics: dict[str, pd.DataFrame]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=path.stem + "_", suffix=".tmp", dir=path.parent)
    os.close(fd)
    tmp = Path(name)
    try:
        conn = sqlite3.connect(tmp)
        try:
            conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            meta = {
                "source_input_fingerprint": str(source_metadata.get("input_fingerprint", "")),
                "source_processing_version": str(source_metadata.get("processing_version", "")),
                "rolling_window": str(ROLLING_WINDOW),
                "scope": "C9.2 descriptive component EDA; no feature freeze or OOS",
            }
            conn.executemany("INSERT INTO metadata VALUES (?, ?)", meta.items())
            for table, frame in diagnostics.items():
                frame.to_sql(table, conn, if_exists="replace", index=False)
            conn.commit()
        finally:
            conn.close()
        os.replace(tmp, path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
