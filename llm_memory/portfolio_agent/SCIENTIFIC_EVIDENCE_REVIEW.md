# Scientific Evidence Review — Portfolio Agent

**Version:** 1.0  
**Review date:** 2026-12-24  
**Status:** Initial calibration pass completed; adopted as a standing evidence layer.  
**Scope:** General portfolio-management mechanisms relevant to the current PM mandate. This is not a security-specific investment recommendation, historical strategy backtest, return simulation, or quantitative validation of the live portfolio.

## 1. Executive synthesis

The literature supports adding a scientific evidence layer to PM, but it does **not** support turning papers into automatic allocation rules. The strongest practical conclusions are:

1. **Risk management is conditional, not universal.** Volatility-managed portfolios can improve historical risk-adjusted results in some settings, but broad real-time tests find that the advantage is not systematic and can disappear out of sample when the underlying relationship is unstable.
2. **Momentum is a documented phenomenon with a nontrivial crash profile.** Time-series momentum has been documented across liquid futures markets, but momentum can suffer sharp losses during rapid bear-market rebounds. A momentum signal is therefore evidence about persistence, not a guarantee of safe continuation.
3. **Diversification must be tested in downside states.** Full-sample correlations can understate common downside exposure. Stress betas, conditional dependence, concentration and scenario analysis matter more than counting tickers or sectors.
4. **Liquidity is part of risk and valuation.** Liquidity shocks can interact with prices, trading costs, forced selling and funding conditions. A security's quoted price is not the same thing as executable value in a stressed market.
5. **Performance statistics are estimates.** Sharpe ratios are sensitive to sample length and serial dependence. The current owner-approved simplified Sharpe convention remains unchanged, but should be understood as a practical descriptive estimate, not a precise measure of skill.
6. **Published effects require a high evidence bar.** Multiple testing, data mining, structural breaks and weak real-time implementation can make attractive findings fail in practice.

### What is adopted

- Require a targeted scientific-literature check during every **full PM cycle**, after current market/narrative assessment and before final synthesis.
- Prefer peer-reviewed journal articles, systematic reviews and meta-analyses. Use working papers only with explicit status labels.
- Evaluate the paper's sample, market, period, design, implementation assumptions, costs, out-of-sample evidence and limitations.
- Seek competing explanations and contradictory findings, not only confirming papers.
- Record whether a mechanism is **adopted**, **limited**, **rejected**, or **monitoring only**.
- A paper can change what PM checks, how it interprets evidence, or which hypothesis it formulates. A paper alone cannot issue BUY/ADD/REDUCE/SELL or alter allocation.

### What is not adopted

- No automatic volatility targeting, risk parity, momentum overlay, correlation threshold or stop-loss rule derived from this review.
- No new numeric score, confidence scale, scalar Reward coefficient or additional Quant gate.
- No automatic translation of US/international academic findings to Russian equities, MOEX market structure, current sanctions or local derivatives.
- No historical quote replay, strategy backtest, simulated PnL or claim that the current PM would have achieved a paper's reported results.
- No changes to Quant Tools, Research Agent, trading authority, owner-approved Reward targets or current allocation.

## 2. Evidence cards

### 2.1 Andrew W. Lo (2002)
**“The Statistics of Sharpe Ratios.”** *Financial Analysts Journal*, 58(4). DOI: [10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453). [CFA Institute article](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios)

- **Question:** How accurately can Sharpe ratios be estimated and annualized under different return-generating assumptions?
- **Data/method:** Statistical derivation under IID, stationary and time-aggregated return processes, with illustrative mutual-fund and hedge-fund data.
- **Finding:** Serial correlation can materially inflate conventionally annualized Sharpe ratios and change manager rankings. The common square-root-of-time scaling is not generally valid without assumptions about dependence.
- **Limitations:** The paper is primarily a statistical treatment; it does not prescribe one universal estimator for every portfolio or frequency. The illustrative magnitude is not a correction factor to apply mechanically to this portfolio.
- **PM relevance:** A reported Sharpe is an estimate with assumptions, not a fact about skill. Return autocorrelation, smoothing, stale marks and the observation window can matter.
- **Disposition:** **Adopted as a measurement caveat.** The owner's current simplified convention remains mean daily return / daily standard deviation × sqrt(252), risk-free rate zero. This review does not change it. If return dependence becomes material and can be assessed from the supplied series, disclose the limitation rather than silently changing the official series.

### 2.2 Alan Moreira and Tyler Muir (2017)
**“Volatility-Managed Portfolios.”** *The Journal of Finance*, 72(4), 1611–1644. DOI: [10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513). [Publisher page](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12513)

- **Question:** Can reducing factor exposure when volatility is high improve portfolio performance?
- **Data/method:** Empirical analysis of market, value, momentum, profitability, investment, betting-against-beta and currency carry portfolios; volatility-managed exposures are compared with unmanaged factors.
- **Finding:** The authors report higher alphas, Sharpe ratios and utility for volatility-managed versions, arguing that expected returns do not rise proportionally with volatility.
- **Limitations:** The result is tied to the studied factors, sample and implementation assumptions. It is not a universal proof that every volatility-reduction rule improves investor outcomes.
- **PM relevance:** Risk can vary through time; static exposure may be suboptimal when risk conditions change.
- **Disposition:** **Limited.** Retain time-varying risk as a hypothesis worth checking, not an adopted allocation formula.

### 2.3 Scott Cederburg, Michael S. O'Doherty, Feifei Wang and Xuemin (Sterling) Yan (2020)
**“On the Performance of Volatility-Managed Portfolios.”** *Journal of Financial Economics*, 138(1), 95–117. DOI: [10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015). [Publisher page](https://www.sciencedirect.com/science/article/pii/S0304405X2030132X)

- **Question:** Do volatility-managed strategies systematically improve outcomes for real-time investors?
- **Data/method:** Broad comparison across 103 equity strategies, with emphasis on implementable real-time and out-of-sample versions.
- **Finding:** The authors find no systematic direct outperformance of volatility-managed portfolios. Positive spanning-regression alphas do not translate reliably into implementable out-of-sample gains; structural instability is a major explanation.
- **Limitations:** The sample and strategy set are broad but still do not cover every market, instrument or risk-control design.
- **PM relevance:** This is a material counterweight to Moreira–Muir. A theoretically attractive risk overlay can fail once estimated and implemented in real time.
- **Disposition:** **Adopted as a governing caution.** No dynamic exposure rule is accepted without implementability, stability and prospective evidence.

### 2.4 Tobias J. Moskowitz, Yao Hua Ooi and Lasse Heje Pedersen (2012)
**“Time Series Momentum.”** *Journal of Financial Economics*, 104(2), 228–250. DOI: [10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003). [Open publisher article](https://www.sciencedirect.com/science/article/pii/S0304405X11002613)

- **Question:** Do an instrument's own past returns predict its future returns across asset classes?
- **Data/method:** 58 liquid equity-index, currency, commodity and bond futures/forward contracts over more than 25 years.
- **Finding:** Time-series momentum persists over roughly 1–12 months and partially reverses at longer horizons. The authors report diversified trend portfolios performing well in extreme markets.
- **Limitations:** Historical global futures results are not direct evidence for a Russian single-stock cross-sectional ranker. Contract construction, trading costs, roll, liquidity and regime composition matter.
- **PM relevance:** Trend/persistence is a plausible mechanism, but it must be distinguished from cross-sectional relative strength and tested at the exact horizon and universe used by a Quant tool.
- **Disposition:** **Limited.** Use as background mechanism only; do not infer that RS/Ridge is a validated time-series trend strategy.

### 2.5 Maik Dierkes and Jan Krupski (2022)
**“Isolating Momentum Crashes.”** *Journal of Empirical Finance*, 66, 1–22. DOI: [10.1016/j.jempfin.2021.12.001](https://doi.org/10.1016/j.jempfin.2021.12.001). [RePEc record](https://ideas.repec.org/a/eee/empfin/v66y2022icp1-22.html)

- **Question:** Can momentum crashes be distinguished from ordinary momentum regimes using ex-ante risk characteristics?
- **Data/method:** Momentum portfolios across markets, including historical data from 1928–2020; the paper studies crash conditions and a risk indicator.
- **Finding:** Momentum crashes cluster in sharp rebounds after bear markets, when momentum's beta can turn negative and its volatility is high.
- **Limitations:** The proposed indicator and reported performance are sample- and specification-dependent. It is not a ready-made signal for the user's equity universe.
- **PM relevance:** A strong relative-momentum portfolio can be vulnerable precisely when the market rebounds sharply from a drawdown. Rank strength and downside resilience are separate questions.
- **Disposition:** **Adopted as a qualitative risk mechanism; limited as an implementable rule.** During sharp rebound regimes, explicitly challenge momentum-led candidates and look for crowded/short-reversal exposure. No automatic sell rule.

### 2.6 Gilles Boevi Koumou (2020)
**“Diversification and Portfolio Theory: A Review.”** *Financial Markets and Portfolio Management*, 34(3), 267–312. DOI: [10.1007/s11408-020-00352-6](https://doi.org/10.1007/s11408-020-00352-6). [RePEc record](https://ideas.repec.org/a/kap/fmktpm/v34y2020i3d10.1007_s11408-020-00352-6.html)

- **Question:** What are the foundations, optimality conditions and measurement issues behind diversification principles?
- **Data/method:** Literature review covering the law of large numbers, correlation, CAPM and risk-contribution/risk-parity approaches.
- **Finding:** Diversification is not equivalent to holding many names; it depends on dependence structure, risk contributions and the assumptions behind the portfolio rule.
- **Limitations:** A broad theoretical review, not a direct empirical estimate of current MOEX portfolio dependence or tail losses.
- **PM relevance:** Sector counts and ticker counts are weak proxies for diversification. Factor exposures and marginal contributions are more relevant.
- **Disposition:** **Adopted as a conceptual framework.** Continue to analyze common economic drivers and risk contribution rather than relying on nominal sector diversification.

### 2.7 Sébastien Page and Robert A. Panariello (2018)
**“When Diversification Fails.”** *Financial Analysts Journal*, 74(3), 19–32. DOI: [10.2469/faj.v74.n3.3](https://doi.org/10.2469/faj.v74.n3.3). [Publisher page](https://www.tandfonline.com/doi/full/10.2469/faj.v74.n3.3)

- **Question:** Why can diversification provide less protection during tail events than full-sample correlations suggest?
- **Data/method:** Practitioner research perspective synthesizing empirical work on conditional correlations across equities, credit, hedge funds, private assets and bonds.
- **Finding:** Downside correlations can rise; full-sample correlations can understate tail co-movement. The authors recommend downside measures and scenario analysis alongside correlations.
- **Limitations:** This is a practitioner perspective, not a universal law that every pair of assets becomes perfectly correlated in every crisis. Conditional betas and relative volatility also matter.
- **PM relevance:** A portfolio's ordinary correlation matrix cannot certify left-tail protection.
- **Disposition:** **Adopted as a risk-review principle.** Stress dependence and common-factor exposure; do not treat average correlation as a tail hedge certificate.

### 2.8 Karen Benson, Robert Faff and Tom Smith (2015)
**“Injecting Liquidity into Liquidity Research.”** *Pacific-Basin Finance Journal*, 35(B), 533–540. DOI: [10.1016/j.pacfin.2015.10.001](https://doi.org/10.1016/j.pacfin.2015.10.001). [Publisher page](https://www.sciencedirect.com/science/article/pii/S0927538X15300111)

- **Question:** How does liquidity research connect macro liquidity, market microstructure, asset pricing, corporate finance and portfolio management?
- **Data/method:** Review article synthesizing international research across macro- and micro-liquidity.
- **Finding:** Liquidity is multi-dimensional: transaction cost, depth, breadth, resilience and funding conditions can affect both asset prices and the ability to trade.
- **Limitations:** A broad review, not a calibrated liquidity model for a particular Russian instrument or trading venue.
- **PM relevance:** A quoted price and a realizable exit price can diverge under stress; market liquidity and funding liquidity can reinforce each other.
- **Disposition:** **Adopted as a checklist mechanism.** For material positions and derivatives, consider spread, depth, turnover, market impact, settlement and stressed exit feasibility.

### 2.9 Campbell R. Harvey, Yan Liu and Heqing Zhu (2016)
**“... and the Cross-Section of Expected Returns.”** *The Review of Financial Studies*, 29(1), 5–68. DOI: [10.1093/rfs/hhv059](https://doi.org/10.1093/rfs/hhv059). [Publisher page](https://academic.oup.com/rfs/article/29/1/5/1843824)

- **Question:** How should empirical asset-pricing claims account for the large number of factors and hypotheses tested?
- **Data/method:** Statistical framework for multiple testing across the empirical factor literature.
- **Finding:** Conventional significance thresholds are too permissive after extensive data mining; the authors argue for materially higher hurdles and estimate that many published findings are likely false positives.
- **Limitations:** The paper addresses factor discovery and statistical significance; it does not imply that every published result is false or that one t-statistic threshold resolves all replication problems.
- **PM relevance:** A large literature and a plausible story do not establish a robust, investable premium. Repeated variants, selective reporting and model search inflate apparent evidence.
- **Disposition:** **Adopted as an evidence-governance rule.** Demand independent replication, explicit search history where known, out-of-sample evidence and implementation realism before promoting a paper's result into a PM rule.

## 3. Synthesis: what the literature changes in PM reasoning

### A. Separate signal validity from portfolio safety
A selector can identify relative strength without proving absolute expected return, low drawdown or diversification. Momentum literature supports persistence as a candidate mechanism; crash literature shows that the same family of strategies can have concentrated reversal risk. PM must therefore assess signal horizon, market regime, common factor exposure and downside path separately.

### B. Treat risk management as a hypothesis that must survive real-time implementation
Volatility-managed portfolio findings are contested. Historical alpha or an elegant formula is insufficient. Any future risk overlay would need to show that its inputs were available at decision time, that the rule is implementable, that it survives structural changes and that it does not simply reduce exposure after volatility has already repriced.

### C. Measure diversification by economic exposure and tail behavior
The number of holdings and ordinary correlations are not enough. PM should identify common drivers (rates, oil/netbacks, currency, domestic demand, sanctions, liquidity, market structure), assess how they may co-move under stress and state when the evidence is only qualitative.

### D. Keep liquidity inside the causal chain
For any material position or derivative proposal, distinguish market price, executable price, settlement access and the ability to exit under stress. A position can be fundamentally sound but operationally untradeable at the price assumed in a thesis.

### E. Keep performance claims statistically humble
The active Sharpe convention is owner-defined and remains fixed. It is not silently replaced by Lo's estimator. However, the PM should avoid presenting a short-sample Sharpe as precise evidence of skill, and should flag serial dependence or insufficient history if those issues are visible in supplied returns.

### F. Evidence strength is not publication prestige
The PM should record the precise claim supported by a paper, the population and period studied, the counterevidence, and the distance from that setting to the current Russian market. “Published” does not mean “portable”.

## 4. Hypotheses added to the PM research queue

These are **research hypotheses**, not adopted trading rules:

1. **Momentum-reversal vulnerability:** relative-strength candidates may have elevated reversal risk during sharp market rebounds after a sustained drawdown.
2. **Common-factor concentration:** apparently diversified Russian equity holdings may share more downside exposure through rates, oil netbacks, currency, sanctions and liquidity than sector labels imply.
3. **Volatility-management instability:** a risk overlay estimated from recent volatility may not improve real-time outcomes if the volatility/return relationship shifts structurally.
4. **Liquidity-state dependence:** stress-period execution costs and exit capacity may dominate ordinary-period liquidity measures for concentrated or derivative positions.

No hypothesis receives a numeric score or changes allocation without a separately approved test and relevant quantitative evidence.

## 5. Standing scientific-layer procedure

For each **full PM cycle**:

1. Start from the live question generated by current market/narrative assessment, Quant changes, portfolio risk or a matured forecast error.
2. Search for directly relevant peer-reviewed studies, reviews and meta-analyses. Include a contradictory or limiting result where the literature is contested.
3. Prefer original research and systematic reviews; identify working papers/preprints as such.
4. For each material source, record authors, year, exact title, DOI/stable link, research question, data/market/period, main finding, limitations and PM relevance.
5. Classify the claim: established mechanism, contested empirical result, weak/early evidence, or not transferable.
6. State what is adopted, what is limited/rejected, and whether the search creates a new falsifiable hypothesis.
7. Integrate the result into compilation by explaining what it changes or why it does not change the decision.
8. Do not force a paper count. If no relevant new literature changes the evidence state, state that explicitly and keep the run concise.

A lightweight daily check does not require a literature review when no substantive full-cycle trigger exists. The initial calibration pass is not repeated mechanically every day.

## 6. Transferability and source hierarchy

- Peer-reviewed evidence is preferred, not automatically decisive.
- Systematic reviews/meta-analyses can summarize a field but may inherit heterogeneity and publication bias.
- Working papers/preprints are usable only with a visible status label.
- Practitioner articles can clarify implementation but must not be presented as peer-reviewed causal evidence.
- International/US samples are not presumed to transfer to MOEX, Russian issuer accounting, sanctions regimes, capital controls, exchange restrictions or local futures. Transfer must be justified by mechanism and market structure, not analogy alone.
- Separate a paper's finding from the PM's own inference and from a testable hypothesis.

## 7. Version history

- **v1.0 — 2026-12-24:** Initial scientific-literature calibration pass; standing evidence layer approved. No allocation, Reward target, Quant, Research Agent or trading-authority change.
