from __future__ import annotations

import numpy as np
import pandas as pd

from .config import TARGET_IDS
from .features import STREAM_COLUMNS

HORIZONS = (5, 20)


def build_labels(components: pd.DataFrame, horizons: tuple[int, ...] = HORIZONS) -> pd.DataFrame:
    """Build forward sign labels from the next H eligible common intervals.

    The first future interval is the first row with interval_end_date >= the
    origin decision_date, matching the approved date-based C9 panel contract.
    H counts eligible common intervals, not calendar days. Zero sums are
    retained with an explicit status and no binary label.
    """
    required = {
        "target_id", "decision_date", "interval_start_date", "interval_end_date",
        "status", *STREAM_COLUMNS.values(),
    }
    missing = sorted(required - set(components.columns))
    if missing:
        raise ValueError(f"Missing component columns: {missing}")
    if not horizons or any(int(h) <= 0 for h in horizons):
        raise ValueError("Horizons must be positive integers.")
    output: list[dict] = []
    for target in TARGET_IDS:
        frame = components.loc[components["target_id"].eq(target)].copy()
        frame["_end"] = pd.to_datetime(frame["interval_end_date"])
        frame["_start"] = pd.to_datetime(frame["interval_start_date"])
        frame["_decision"] = pd.to_datetime(frame["decision_date"])
        frame = frame.sort_values(["_end", "_start", "_decision"]).reset_index(drop=True)
        for stream, column in STREAM_COLUMNS.items():
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            finite_component = np.isfinite(frame[column].to_numpy(dtype=np.float64))
            valid = frame.loc[
                frame["status"].eq("OK") & finite_component
            ].copy().reset_index(drop=True)
            ends = valid["_end"].to_numpy(dtype="datetime64[ns]")
            returns = valid[column].to_numpy(dtype=np.float64)
            for i, origin in valid.iterrows():
                decision = origin["_decision"]
                if origin["_end"] >= decision:
                    raise ValueError(
                        f"Origin interval is not completed before decision: {target}/{stream}/{origin['decision_date']}"
                    )
                first = int(np.searchsorted(ends, np.datetime64(decision), side="left"))
                for horizon in horizons:
                    future = returns[first:first + int(horizon)]
                    future_rows = valid.iloc[first:first + int(horizon)]
                    if len(future) < int(horizon):
                        status = "INSUFFICIENT_FUTURE_SUPPORT"
                        total = float("nan")
                        label = np.nan
                        start_date = end_date = None
                    else:
                        total = float(np.sum(future))
                        start_date = str(future_rows.iloc[0]["interval_start_date"])
                        end_date = str(future_rows.iloc[-1]["interval_end_date"])
                        if total > 0:
                            label, status = 1, "OK"
                        elif total < 0:
                            label, status = 0, "OK"
                        else:
                            label, status = np.nan, "ZERO_FORWARD_SUM"
                    output.append({
                        "target_id": target, "stream": stream,
                        "decision_date": origin["decision_date"],
                        "origin_interval_end_date": origin["interval_end_date"],
                        "horizon": int(horizon),
                        "label": label,
                        "future_return_sum": total,
                        "future_start_date": start_date,
                        "future_end_date": end_date,
                        "future_intervals": int(len(future)),
                        "label_status": status,
                    })
    result = pd.DataFrame(output)
    if result.empty:
        raise ValueError("Label construction produced no origin rows.")
    return result.sort_values(
        ["target_id", "stream", "decision_date", "horizon"]
    ).reset_index(drop=True)
