"""Portfolio path diagnostics based on the marked-to-market series."""

import numpy as np
import pandas as pd

from .config import TRADING_DAYS_PER_YEAR


def calculate_metrics(daily, turnover):
    if daily.empty:
        return {}

    valid = daily.loc[daily["valid"]].copy()
    returns = valid["portfolio_return"].astype(float)
    coverage = len(valid) / len(daily)
    base = {
        "valid_days": len(valid),
        "calendar_days": len(daily),
        "valid_day_coverage": coverage,
        **turnover,
    }
    if len(valid) != len(daily):
        return {**base, "path_metrics_status": "incomplete_returns"}

    wealth = (1.0 + returns).cumprod()
    years = len(returns) / TRADING_DAYS_PER_YEAR
    ending_wealth = float(wealth.iloc[-1])
    if years <= 0:
        cagr = np.nan
    elif ending_wealth <= 0:
        cagr = -1.0
    else:
        cagr = ending_wealth ** (1.0 / years) - 1.0

    daily_std = float(returns.std(ddof=1))
    annual_vol = daily_std * np.sqrt(TRADING_DAYS_PER_YEAR)
    sharpe = (
        float(returns.mean() / daily_std * np.sqrt(TRADING_DAYS_PER_YEAR))
        if daily_std > 0 else np.nan
    )
    drawdown = wealth / wealth.cummax() - 1.0
    max_drawdown = float(drawdown.min())
    calmar = cagr / abs(max_drawdown) if max_drawdown < 0 else np.nan

    return {
        **base,
        "path_metrics_status": "complete",
        "ending_wealth": ending_wealth,
        "cagr": cagr,
        "annualized_volatility": annual_vol,
        "sharpe_zero_rf": sharpe,
        "max_drawdown": max_drawdown,
        "calmar": calmar,
        "mean_cash_weight": float(daily["cash_weight"].mean()),
        "mean_invested_weight": float(daily["invested_weight"].mean()),
        "mean_stale_weight": float(daily["stale_weight"].mean()),
        "max_stale_weight": float(daily["stale_weight"].max()),
        "stale_exposure_days": int((daily["stale_weight"] > 0).sum()),
        "mean_delisted_weight": float(daily["delisted_weight"].mean()),
        "delisted_exposure_days": int((daily["delisted_weight"] > 0).sum()),
    }
