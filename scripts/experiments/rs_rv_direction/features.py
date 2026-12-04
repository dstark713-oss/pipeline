from __future__ import annotations

import numpy as np
import pandas as pd


def _rolling_mad(s: pd.Series, window: int) -> pd.Series:
    return s.rolling(window, min_periods=window).apply(
        lambda x: float(np.median(np.abs(x - np.median(x)))), raw=True
    )


def build_features(returns: pd.DataFrame, membership: pd.DataFrame, value_panel: pd.DataFrame | None = None) -> pd.DataFrame:
    """Create strictly trailing instrument features and PIT cross-sectional context."""
    absret = returns.abs()
    sq = returns.pow(2)
    feature_frames = []
    for ticker in returns.columns:
        r = returns[ticker]
        a = absret[ticker]
        f = pd.DataFrame(index=returns.index)
        for w in (20, 60, 120, 240):
            f[f"rv{w}"] = np.sqrt(sq[ticker].rolling(w, min_periods=w).sum() * 252)
            f[f"mad{w}"] = _rolling_mad(r, w)
        f["log_rv20_60"] = np.log(f.rv20 / f.rv60)
        f["log_rv60_120"] = np.log(f.rv60 / f.rv120)
        f["rv60_change_nonoverlap"] = np.log(f.rv60 / f.rv60.shift(60))
        f["rv20_change_nonoverlap"] = np.log(f.rv20 / f.rv20.shift(20))
        for lag in (1, 5):
            f[f"abs_acf{lag}"] = a.rolling(60, min_periods=60).corr(a.shift(lag))
            f[f"squared_acf{lag}"] = sq[ticker].rolling(60, min_periods=60).corr(sq[ticker].shift(lag))
        for w in (60, 120):
            f[f"tail2_{w}"] = (r.abs() > .02).rolling(w, min_periods=w).mean()
            f[f"tail5_{w}"] = (r.abs() > .05).rolling(w, min_periods=w).mean()
            f[f"downside_semivol_{w}"] = np.sqrt(r.clip(upper=0).pow(2).rolling(w, min_periods=w).mean() * 252)
        f["skew120"] = r.rolling(120, min_periods=120).skew()
        f["kurt120"] = r.rolling(120, min_periods=120).kurt()
        f["secid"] = ticker
        feature_frames.append(f)
    own = pd.concat(feature_frames).rename_axis("date").reset_index()

    # Cross-sectional features are calculated from returns available at that close.
    cross = pd.DataFrame(index=returns.index)
    cross["xs_std"] = returns.std(axis=1)
    cross["xs_mad"] = returns.apply(lambda x: np.nanmedian(np.abs(x - np.nanmedian(x))), axis=1)
    cross["xs_iqr"] = returns.quantile(.75, axis=1) - returns.quantile(.25, axis=1)
    cross["xs_qspread"] = returns.quantile(.95, axis=1) - returns.quantile(.05, axis=1)
    cross["breadth_positive"] = (returns > 0).mean(axis=1)
    cross["median_rv60"] = np.sqrt(returns.pow(2).rolling(60, min_periods=60).sum().median(axis=1) * 252)
    for col in ("xs_std", "xs_mad", "xs_iqr", "xs_qspread", "breadth_positive", "median_rv60"):
        cross[f"{col}_mean20"] = cross[col].rolling(20, min_periods=20).mean()
        cross[f"{col}_mean60"] = cross[col].rolling(60, min_periods=60).mean()
    cross = cross.reset_index().rename(columns={"index":"date"})
    own = own.merge(cross, on="date", how="left", validate="many_to_one")

    m = membership.copy()
    m["tradedate"] = pd.to_datetime(m["tradedate"])
    m["secid"] = m["secid"].astype(str).str.upper()
    m = m.rename(columns={"tradedate":"date"})
    m = m.sort_values(["secid","date"])
    m["membership_age"] = m.groupby("secid").cumcount()
    if "value_60d" in m:
        m["value_rank"] = m.groupby("date")["value_60d"].rank(method="first", ascending=False)
        m["value_log"] = np.log(m["value_60d"].where(m["value_60d"] > 0))
        m["value_log_median60"] = m.groupby("secid")["value_log"].transform(lambda s:s.rolling(60,min_periods=20).median())
        m["value_surprise"] = m["value_log"] - m["value_log_median60"]
        top5 = m.groupby("date")["value_60d"].transform(lambda s: s.nlargest(min(5,len(s))).sum())
        total = m.groupby("date")["value_60d"].transform("sum")
        m["top5_value_share"] = top5 / total.where(total > 0)
        weights = m["value_60d"] / total.where(total > 0)
        m["value_hhi"] = weights.groupby(m["date"]).transform(lambda s:(s*s).sum())
    else:
        for col in ("value_rank","value_surprise","top5_value_share","value_hhi"):
            m[col] = np.nan
    cols = ["date","secid","membership_age","value_rank","value_surprise","top5_value_share","value_hhi"]
    return own.merge(m[cols], on=["date","secid"], how="inner", validate="one_to_one")
