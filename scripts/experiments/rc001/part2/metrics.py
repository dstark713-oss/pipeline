"""Portfolio path diagnostics. Metrics use only valid daily observations."""

import numpy as np
import pandas as pd

from .config import TRADING_DAYS_PER_YEAR


def calculate_metrics(daily, turnover):
    if daily.empty:
        return {}

    valid = daily.loc[daily["valid"]].copy()
    returns = valid["portfolio_return"].astype(float)
    if returns.empty:
        return {
            "valid_days": 0,
            "calendar_days": len(daily),
            "valid_day_coverage": 0.0,
        }

    # Do not bridge missing dates: report coverage and compute path metrics
    # only if the simulated daily series is complete.
    coverage = len(valid) / len(daily)
    if coverage < 1.0:
        return {
            "valid_days": len(valid),
            "calendar_days": len(daily),
            "valid_day_coverage": coverage,
            "path_metrics_status": "incomplete_returns",
            **turnover,
        }

    wealth = (1.0 + returns).cumprod()
    total_days = len(returns)
    years = total_days / TRADING_DAYS_PER_YEAR
    ending_wealth = float(wealth.iloc[-1])
    cagr = ending_wealth ** (1.0 / years) - 1.0 if years > 0 else np.nan
    annual_vol = float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
    sharpe = (
        float(returns.mean() / returns.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR))
        if returns.std(ddof=1) > 0 else np.nan
    )
    drawdown = wealth / wealth.cummax() - 1.0
    max_drawdown = float(drawdown.min())
    calmar = cagr / abs(max_drawdown) if max_drawdown < 0 else np.nan

    return {
        "valid_days": total_days,
        "calendar_days": len(daily),
        "valid_day_coverage": coverage,
        "path_metrics_status": "complete",
        "ending_wealth": ending_wealth,
        "cagr": cagr,
        "annualized_volatility": annual_vol,
        "sharpe_zero_rf": sharpe,
        "max_drawdown": max_drawdown,
        "calmar": calmar,
        "mean_cash_weight": float(daily["cash_weight"].mean()),
        "mean_invested_weight": float(daily["invested_weight"].mean()),
        **turnover,
    }
