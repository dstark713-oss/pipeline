# Reusable Research Knowledge — Russian Equities Track

**Last consolidated:** 2026-12-06

This file contains reusable conclusions from the separate Russian-equity stock-selection research track. These findings are not results of the current Global Macro program. The detailed chronology and numbers are in [docs/research/RESEARCH_JOURNAL.md](../../docs/research/RESEARCH_JOURNAL.md), with canonical reports linked there.

## Market/data properties

- The MOEX PIT TOP50 universe is highly concentrated by turnover: in EDA2, average daily VALUE share was about 70% for TOP5 and 84% for TOP10. Results from this panel are not automatically representative of the whole Russian equity market.
- Absolute returns and squared returns show much stronger persistence than signed returns. Volatility clustering and time-varying cross-sectional dispersion are visible; this does not itself imply a tradable direction signal.
- The PIT universe is dynamic. Membership spells and rank mobility change substantially over time. Historical membership must be reconstructed point-in-time.
- Current adjusted prices are corporate-action adjusted but are not a complete dividend-reinvested total-return series.

## Research conclusions

- **RS 240/60:** retain as frozen benchmark. Historical TOP10 advantage over matched random is positive and statistically supported in the tested PIT TOP50 sample, but parameters were previously inspected and the result is not net of costs or independent confirmation.
- **DM-001 relative-return persistence:** several window/horizon combinations showed positive in-sample cross-sectional association. The 240-session formation family was strongest and most temporally consistent. Do not equate this with a deployable alpha strategy.
- **DM-002 activity surprise:** not supported. Full-sample Rank ICs were small and not significant; recent-period means were negative.
- **RC-001 volatility ranking:** strong cross-sectional ranking regularity for future relative volatility. The tested cash-filter portfolio variants reduced risk largely by reducing exposure; they did not establish superior capital efficiency.
- **RV60 sizing:** closed as an economically unconvincing sizing rule. Volatility fell sharply, but CAGR/Sharpe did not improve reliably versus controls.
- **Level 1 Target B + Ridge H20:** supported selector candidate versus frozen RS 240/60 after dependence-aware inference and 18-test Holm correction. This is a relative ranking result, not an absolute-return forecast.
- **Level 2 Breadth × Dispersion:** no evidence of different future mean returns across the four regimes after Holm correction.
- **Panel-direction ML:** closed. None of 36 predeclared candidates beat the fold-specific prevalence baseline under the frozen inference gate.
- **Trend × Volatility Gate:** closed. Positive point estimate was statistically imprecise and unstable across chronological periods.
- **Ridge H20 portfolio test:** historical OOS portfolio path outperformed matched RS TOP10 on CAGR, Sharpe and drawdown at modeled costs, but retained a roughly 32% max drawdown and substantial tail losses. Important implementation and data limitations remain.

## Interpretation rules

1. A significant rank selector is not a forecast of absolute return.
2. A positive conditional mean or rank IC is not a causal mechanism.
3. A model beating a weak baseline does not establish useful skill; use the strongest predeclared comparator.
4. A risk reduction caused by cash is not automatically improved capital efficiency.
5. OOS labels, model predictions and execution prices must respect information timing independently.
6. Portfolio results depend on holding, rebalancing, execution, costs, cash yield, corporate actions and terminal-price assumptions.
7. Statistical and portfolio evidence can support a candidate for further study, but not automatic live deployment.
