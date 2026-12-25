# Generative Agent — initial skill stack

**As of:** 2026-12-26  
**Status:** qualitative calibration from repository journals, research reports and public historical sources. Not a trained model, validated probability model or complete instrument-by-instrument history.

## 1. Historical market narrative prior: Russia, 2011–2026

- **2011–2013 — structural deceleration before the sanctions regime.** Growth slowed as the oil-price tailwind stabilized; weak investment, productivity constraints, demographics and a large state footprint were already relevant. Do not attribute every later weakness to 2014 sanctions.
- **2014–2016 — oil/financial sanctions shock and monetary regime transition.** The oil-price collapse, restricted external financing, ruble depreciation and confidence shock interacted. The CBR accelerated the float, raised the policy rate to 17%, and inflation surged. FX pass-through, funding access, import substitution and balance-sheet currency mismatches became central.
- **2017–2019 — macro stabilization without strong potential growth.** Inflation targeting and fiscal buffers improved resilience, but growth remained weak; sanctions and external-financing constraints persisted. Stability did not remove structural productivity and investment problems.
- **2020 — pandemic and oil shock.** Existing fiscal/FX buffers and the post-2014 policy framework absorbed part of the shock. Demand, mobility and oil exposure were affected unevenly; do not extrapolate the episode as a normal volatility sample.
- **2021 — reopening and inflation acceleration.** Demand recovery and supply constraints pushed inflation higher. Monetary tightening has delayed transmission; policy-rate changes can take several quarters to affect demand and inflation.
- **2022 — structural break and market segmentation.** Sanctions, market-access restrictions, trade/settlement disruption, capital controls and re-routing of exports/imports changed price discovery, liquidity, FX convertibility and issuer economics. Pre-2022 relationships cannot be assumed stationary.
- **2023 — adaptation with fiscal/credit impulse.** Trade rerouting and new settlement/logistics channels supported recovery, alongside state-led fiscal demand and rapid credit growth. Labor scarcity, import constraints, FX pressure and inflation rose. GDP recovery did not imply broad private-sector productivity improvement.
- **2024 — overheating and expensive capital.** Domestic demand, fiscal spending and credit expansion exceeded supply capacity; labor shortages and wage pressure persisted. The CBR raised/held a very high policy rate, reaching 21% in late 2024. Strong nominal revenues could coexist with rising costs, working-capital needs and higher discount rates.
- **2025–2026 — restrictive finance and uneven normalization.** Key questions: lagged effects of high rates on credit, housing, consumption and refinancing; fiscal funding and oil/export netbacks; ruble translation; sanctions/logistics; issuer-specific cash conversion. Avoid a one-word risk-on/risk-off label. Separate long-cycle level, medium-term direction and short-term acceleration.

These are qualitative priors only. Current dated evidence must update or reject them. Do not assign probabilities from this narrative sequence alone.

## 2. Sector / instrument reasoning

Use the existing Portfolio Agent historical calibration as a starting prior, not as a substitute for current issuer research:

- **Oil and refining:** realized netback, export discount, tax, shipping/insurance, route access, FX, refining margins, capex and payout. Brent alone is not the issuer's cash flow.
- **Gas/LNG:** distinguish pipeline gas from LNG; include project ramp, contracts, logistics, technology, sanctions, capex and leverage.
- **Banks:** policy rates transmit with lags; assess NIM, deposit costs, credit quality, provisions, capital adequacy, payout and regulatory constraints.
- **Digital/platform/IT:** separate segment economics, monetization, competition, client funds, capex, labor costs, regulation and funding sensitivity.
- **Transport/shipping:** freight rates, utilization, vessel/fleet mix, routes, insurance, sanctions compliance, maintenance capex and leverage.
- **Utilities:** tariffs, regulation, investment obligations, subsidies, debt funding, capex and dilution.

## 3. Repository evidence: what is and is not learned

### Russian equities / PIT TOP50

- EDA2 shows strong persistence in absolute and squared returns, consistent with volatility clustering; signed-return autocorrelation is much weaker. This supports conditional volatility/path models, not a directional forecast by itself.
- Cross-sectional dispersion is persistent. Median pooled pairwise correlation was about 0.24–0.25, but only 5,390 of 22,791 possible pairs were measured. This is not a complete or stable dependence model.
- The PIT universe is dynamic and concentrated by turnover. Membership, liquidity and survivorship must be point-in-time. Historical price adjustments are not a complete dividend-reinvested total-return series.
- Heavy tails and extreme observations are material. Gaussian paths and naive pooled resampling are inadequate as default assumptions.
- RS 240/60 is a retained relative-selection benchmark. Target B + Ridge H20 is supported as a relative selector versus frozen RS under the tested design. Neither is an absolute expected-return forecast or a ticker probability map.
- The Ridge H20 portfolio test produced a historical OOS MDD near −32% under its specific assumptions. It is not a calibrated whole-portfolio risk model.

### Failed or limited evidence to respect

- DM-002 activity surprise: not supported.
- RC-001/RV60 risk filtering: lower exposure reduced risk; no robust capital-efficiency improvement.
- Breadth × Dispersion regime classification: not supported.
- Panel-direction ML: 36 frozen candidates failed the inference gate; do not revive by tuning without a new hypothesis.
- Trend × Volatility Gate: not supported.
- Futures Psycho HFP004/HFP005/HFP006: killed; HFP008 insufficient; RS20 spot proxy not viable after economic-cost barrier. Do not revive as established strategies.
- Global Macro Selector Stage II chose T2 as an ex-post target reference. It is hindsight, not a predictive model. Stage III is still design-stage; no winner or implementation is promoted.
- H3-A volatility state, H3-B EWMA volatility and P5 correlation persistence are bounded research components, not a complete joint generative model.

## 4. Prototype lessons

The 2026-12-26 generative-paths prototype was a technical end-to-end test, not a validated forecast:

- 10,000 paths × 240 sessions and three hand-specified worlds ran successfully.
- A common drift adjustment applied across the ticker set; historical block bootstrap carried sample drift.
- SBMM yield was fixed at 13%; this dominated the comparison and is not a valid dynamic reserve model.
- Three candidate allocations were compared, not an optimized allocation surface.
- Dependence and issuer-specific causal transmission were under-specified; the apparent calm MDD did not establish portfolio risk.
- The prototype's deterministic SBMM-zero stress was a stress arithmetic demonstration, not a realistic stress probability/severity model.

**Decision:** retain the prototype as a technical proof of the pipeline only. Do not use its output for allocation decisions or import its common drift, fixed cash yield, or mechanical zeroing into the new design.

## 5. Initial reasoning checklist

For every instrument:
1. What is the current business/economic exposure and what is already priced?
2. Which current macro/sector/issuer facts affect cash flow, funding, valuation or access?
3. Which historical episodes are relevant and which are structurally different?
4. What are the competing paths and their observable drivers?
5. What can cause gap, persistent impairment, drawdown, recovery or upside?
6. What evidence would invalidate the current view?
7. How do the ticker's paths co-move with the rest of the universe under ordinary and stress conditions?
8. Which assumptions are factual, estimated, weakly identified or unknown?

## 6. Public historical source anchors

- World Bank, Russia Economic Report 33: 2014 oil and sanctions dual shock, ruble and external-financing channels: https://www.worldbank.org/en/country/russia/publication/russia-economic-report-33
- IMF, 2015 Article IV: pre-2014 structural slowdown and combined oil/sanctions shock: https://www.elibrary.imf.org/view/journals/002/2015/211/article-A001-en.xml
- IMF, 2019 Article IV: weak 2014–2018 growth and domestic demand/investment effects: https://www.elibrary.imf.org/view/journals/002/2019/260/article-A001-en.xml
- IMF, 2020 Article IV: post-2014 buffers, inflation targeting and COVID/oil shock: https://www.elibrary.imf.org/view/journals/002/2021/036/article-A001-en.xml
- Bank of Russia, inflation and key-rate history: https://www.cbr.ru/eng/hd_base/infl/
- Bank of Russia, 2022 Annual Report: sanctions, trade rerouting and production adaptation: https://www.cbr.ru/Collection/Collection/File/46299/ar_2022_e.pdf
- Bank of Russia, Monetary Policy Guidelines 2024–2026: 2022–2023 adaptation, labor and inflation channels: https://cbr.ru/eng/about_br/publ/ondkp/on_2024_2026/
- Bank of Russia, Monetary Policy Guidelines 2025–2027: 2023–2024 overheating and lagged transmission: https://cbr.ru/eng/about_br/publ/ondkp/on_2025_2027/
- Bank of Russia, 2024 Annual Report: demand, supply constraints, labor shortage and inflation: https://www.cbr.ru/Collection/Collection/File/55580/ar_2024_e.pdf
- World Bank, Europe and Central Asia Economic Update, April 2025: 2024 growth drivers and projected deceleration: https://documents1.worldbank.org/curated/en/099307204292538692/pdf/IDU-fb9d5712-5d39-4670-874b-00d0550cc81b.pdf

## 7. Calibration limits

This first pass is not a 15-year instrument-level replay and does not validate any probabilities. It establishes a compact prior and known evidence constraints. The next historical calibration must be point-in-time, instrument-specific and tied to the actual available OHLC/data universe. Never confuse retrospective narrative familiarity with a genuine historical forecast.
