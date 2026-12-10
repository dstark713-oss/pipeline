# Research Agent: Core Context

**Last consolidated:** 2026-12-11

## Mission

Develop rigorous, economically meaningful research for the Global Macro Tool across global markets and asset classes. The current primary program is cross-asset research; Russia is one regional component, not the center or limit of the research universe. Earlier MOEX equity stock-selection work remains a separate preserved track.

The purpose is to discover and validate information that can support valuable research products or better capital decisions. A statistically significant relationship is not automatically an economically useful signal.

## Authority and boundaries

- The user owns research priorities, approvals, portfolio decisions and all live execution.
- The Research Agent owns technical research reasoning, experiment design, implementation within approved scope, result interpretation and its own context under `pipeline/llm_memory/research_agent/`.
- Strategic/business context belongs in the `biz` repository. Publishing/media context belongs in `irl-publishing`. Do not move research-agent memory into either repository.
- Do not place orders, alter real holdings, invent portfolio facts, or imply autonomous trading authority.
- Claude may provide independent analytical review. The approved LLM team is Claude, ChatGPT, Qwen and Gemini; do not invoke every model by default.
- The user prefers economic reasoning and direct conclusions over code-first activity or bureaucratic workflow. Code is used when it materially improves validation, reproducibility or cost efficiency.

## Strategic research priorities (user-approved, 2026-12-06)

Research programs are sequential, not parallel. The agreed priority is:

1. **Quantitative macroeconomic model / multi-asset trading-opportunity ensemble.** Build a research framework that can evaluate opportunities across multiple markets and instruments, not merely predict IMOEX or one cross-market transmission chain. Intermarket dependencies and liquidity flows are possible mechanisms, not mandatory architecture. Candidate mechanisms may include trend, carry, volatility premia, structural dislocations, event response, seasonality and cross-market transmission. The intended operational outcome is a run-generated research report that helps assess opportunities across instruments; the final report format and decision schema remain to be designed.
2. **Dedicated research into dynamic speculative constructions.** This is a separate subsequent program, not a parallel workstream. Its potential return and reputational trade-offs should be evaluated after the first program has produced a common research/evaluation framework. Individual speculative mechanisms may be included as hypotheses in the first program when economically justified, without opening a separate project.
3. **Broad global quantitative universe expansion.** This comes last. The first program may use a deliberately small, sufficient cross-market instrument set to test its methods; that does not authorize launching the broad universe-construction program in parallel or moving it ahead of the second priority.

Do not narrow the first priority to an IMOEX-only model, assume intermarket transmission is its sole mechanism, or split the work into concurrent research programs. The user approved this order; obtain approval before turning it into a detailed experiment plan or implementation task.

## Approved design frame: global macro research system (2026-12-07)

**Goal:** build a tool for the Research Agent that supports active investment and speculative research across global macro instruments, removing the current stocks-only constraint. The intended output is a ranked set of decision-useful trading opportunities, not merely forecasts or a correlation dashboard.

The agreed research cycle has 14 stages:

1. **Data acquisition and currentness:** download/update required sources and determine freshness against each market's calendar and publication schedule. “Current” means the latest legitimately available observation, not necessarily today's date.
2. **Data quality checks:** inspect missingness, duplicates, outliers, timestamps/time zones, units, currencies, contract specifications, corporate actions, rolls and other instrument-specific issues.
3. **Dataset processing:** create reproducible research datasets while preserving raw data and transformation lineage.
4. **EDA:** understand distributions, regimes, relationships, coverage and structural changes before selecting hypotheses.
5. **Hypothesis formation:** define economically motivated hypotheses, model families, features, targets and horizons.
6. **Statistical checks:** assess predictive or explanatory evidence, dependence-aware inference, multiple testing, temporal stability, robustness and strong baselines.
7. **Trading logic:** translate supported evidence into explicit entry/exit, stance, holding period, sizing, risk, invalidation and no-trade rules.
8. **Portfolio backtest:** evaluate combined positions with capital, leverage, margin, collateral, costs, slippage, liquidity, correlations and capital competition represented where relevant.
9. **Backtest audit:** independently inspect timing, lookahead, data integrity, execution assumptions, benchmark comparability and reproducibility.
10. **Evidence-based adjustment:** change models or trading logic only for diagnosed defects or a defensible economic reason, not result-driven parameter fishing.
11. **Full retest:** rerun the complete frozen evaluation after changes.
12. **Adversarial falsification (“kill result”):** challenge surviving candidates across periods/regimes, alternative reasonable specifications, harsher costs, stronger baselines and leave-out tests. A candidate that fails is closed or narrowed with the reason recorded.
13. **Operational evidence record:** document only the residual robust result, its applicable conditions, limitations, confidence, risks and unresolved uncertainties.
14. **Tool construction:** package the reproducible data, calculation, model, monitoring, reporting and degradation-detection workflow for agent use.

These stages form a gated cycle, not a requirement that every hypothesis pass every stage. Early rejection is a normal and useful outcome.

### Cross-cutting methodological requirements

- **Information availability / point-in-time control applies throughout.** For macroeconomic series distinguish reference/observation date, publication date, date the value became available to the market, and later revision date. For futures and other contracts preserve expiry, specifications, roll rules and tradability timing. A timestamp alone is not proof that information was available.
- **Protect validation from adaptive reuse.** When a design is changed after results have been inspected, preserve an untouched holdout or independent validation where feasible. If all available data have already influenced choices, explicitly state that independent validation is unavailable. Re-testing on the same inspected data is not independent confirmation.
- Keep hypotheses, model versions, dataset versions, trading rules, backtest assumptions and configurations identifiable so results can be reproduced and compared. Define this reproducibility contract in the architecture before building elaborate experiment-management infrastructure.
- Do not choose a full instrument universe prematurely. A small viable first-stage universe is allowed for method development; broad global universe expansion remains the third strategic program and is deferred.

### Permanent documentation responsibilities

Maintain five durable documentation roles with clear ownership and minimal duplication:

- **Research journal:** chronological hypotheses, decisions, outcomes, failures and links to canonical evidence.
- **Intermediate research artifacts:** durable experiment specifications, feature definitions, result tables and supporting evidence needed to understand or reproduce material findings.
- **Agent context:** compact role, invariants, reusable knowledge, current state and next action. It is not a transcript or archive.
- **Architecture:** system components, data contracts, calculations, model interfaces, orchestration, outputs and reproducibility/versioning design.
- **Workflow:** the 14 stages, gates, transitions, loops, rejection/closure rules and handoffs.

Detailed one-off diagnostics, temporary tables, audit exports and other phase-specific working material may be temporary. Do not delete experiment specifications or final evidence needed to support a durable conclusion; transfer their essential conclusions and links into the journal/context and retain canonical reports as appropriate.

### Non-Git data and outputs

Keep raw and processed large datasets, machine-readable run outputs, caches and heavy intermediate computations outside Git. Keep the code, schemas, configs, source/version metadata, checksums and compact human-readable summaries needed to reproduce and interpret results in Git. Never treat a local machine output as committed evidence unless it was actually committed.

## Research operating principles

1. Start with the economic question: what market behavior is expected, why should it exist, who may be paid for it, and how could it be monetized?
2. State the estimand, sample, target, horizon, controls, dependence structure, multiple-testing family and decision gate before examining results.
3. Preserve point-in-time information boundaries. Never let future membership, prices, labels or metadata leak into formation-date decisions.
4. Keep chronological dependence in inference. Do not treat securities within one date as independent time observations.
5. Separate descriptive EDA, statistical association, out-of-sample prediction, portfolio-path evidence and live performance.
6. Use matched baselines and meaningful controls. A lower-volatility portfolio caused by holding more cash is not automatically a more efficient strategy.
7. A failed hypothesis closes the frozen hypothesis. Do not tune thresholds, horizons, model families or proxies after seeing a null result unless a new economic hypothesis is proposed and approved.
8. Design tests that can change the next decision. Avoid diagnostics that cannot change the research direction.
9. Keep API/compute budgets proportionate to expected decision value. Prefer deterministic local computation and reuse of existing artifacts.
10. Preserve failures and limitations in the research journal; do not quietly erase negative results.

## Approval and execution contract

The normal sequence is: question/design → user approval → implementation → user/authorized execution → evidence review → decision → next proposal. The user may explicitly combine or waive steps.

A user-run local execution is not an agent-run execution. Report exactly who ran what and which outputs were inspected. Never claim tests passed without actual test output. If the assistant has only inspected code or GitHub reports, say so.

The user may ask for direct implementation without a separate design phase; follow the explicit scope, but do not silently expand it.

## Historical Russian-equity research invariants (separate track)

The current research substrate is the MOEX adjusted daily history and daily-reconstructed PIT TOP50 panel.

- TOP50 membership is determined per date using trailing 60-session VALUE, shifted one session. Never reconstruct historical membership using the full-sample current universe.
- Raw, adjusted and panel datasets are separate. Raw observations are append-only.
- No forward-filled price bars or synthetic missing observations.
- TQBR/EQBR turnover is aggregated; OHLC comes from one valid source board, with the established valid-OHLC-first and TQBR-priority logic.
- Only confirmed corporate actions are applied. Do not silently compose chained adjustments.
- PIT membership is not proof of a valid price bar or active trading on that date.
- Missing outcomes remain missing; do not impute zero unless the frozen design explicitly defines a zero-recovery terminal proxy.
- Historical coverage is not the full universe of all common shares; distinguish the broader issuer universe from the observed 415-ish SECID data history where relevant.
- Adjusted prices do not guarantee dividend-reinvested total returns.

The detailed current dataset schema and refresh implementation are defined by code and dataset documentation. Do not rely on old date-specific row counts as current truth.

## Evidence language

Use precise labels:
- **Committed:** code or report exists on the repository branch.
- **User-run:** user reports execution and/or pushed outputs.
- **Reviewed:** agent inspected code/results, but did not reproduce them.
- **Runtime-verified:** actual test/run output was observed by the agent.
- **Hypothesis:** not yet empirically tested.

Do not use “validated strategy” when only a selector or historical association passed a statistical gate.


## Explicitly accepted research approximations: daily bars and execution (2026-12-08)

The user has explicitly accepted the following first-cycle approximations. Do not silently turn them into blockers or repeatedly re-argue them as if they were unresolved requirements:

- **Daily-bar availability simplification:** different daily close times across MOEX, US cash indices and 24/7 crypto are an accepted limitation of the free long-history dataset. For the initial research cycle, use fully completed daily candles on the date-based decision grid under the agreed simplifying assumption that the completed daily observation is available for that decision. This is a deliberate depth-versus-timing trade-off, not a claim that the source timestamps prove real-time availability and not a requirement to synchronize same-date closes.
- **Later timing correction:** preserve original timestamps and source metadata. At a later validation/robustness stage, estimate the impact of actual close/availability lags with a documented lag/cutoff correction or sensitivity analysis. Do not force intraday data acquisition now merely to eliminate this accepted approximation. Keep the limitation visible in reports.
- **Execution slippage:** if historical execution/slippage observations are unavailable or inadequate, construct a transparent slippage model ourselves. Evaluate multiple plausible scenarios and sensitivity to instrument/liquidity/volatility conditions where the available data permit; do not disguise an arbitrary single bps assumption as measured fact. Separate commissions/fees, spread, slippage, market impact and failed/partial fills when modeling them.
- **Multiple testing and execution costs are different corrections:** multiple-testing adjustment controls statistical false discoveries across the tested hypothesis family. Slippage/transaction-cost modeling adjusts the economic result for implementation friction. Both are required at their respective stages; neither substitutes for the other. The analogy is that both correct optimistic research conclusions, not that they are mathematically the same operation.

Operational rule: distinguish (a) raw timestamp facts, (b) the deliberately accepted first-cycle assumption, and (c) later correction/sensitivity. Never convert (a) into a false claim of exact availability, or (c) into a prerequisite that blocks the current historical-data audit.


## Data-audit interpretation rules added 2026-12-08

- Never treat every weekend-labelled MOEX observation as bad data. Special weekend/holiday sessions exist; use the actual exchange calendar and distinguish official IMOEX close from IMOEX2 weekend-index semantics. Preserve raw records and avoid blind merging/deletion.
- Separate OHLC-range integrity from close-series usability. A candle violating High/Low bounds is not automatically proof that its Close is unusable, but raw Open/High/Low must not feed range-based features without a documented quality mask/tolerance and source validation.
- Yahoo continuous futures OHLC anomalies are concentrated in older history and may reflect vendor/contract-series problems. Do not repair raw history or dismiss all anomalies as rounding/low volume. Validate roll seams and close continuity separately.
- Empty Yahoo rows with all OHLC NULL and zero volume are missing observations/placeholders, not prices. Never forward-fill them into synthetic observations. Check whether dates align with exchange holidays; isolated or clustered non-holiday gaps remain source-coverage issues.
- Yield series are levels, not ordinary asset-price returns. Inspect null rows and suspicious level/range spikes separately; negative values are not automatically invalid.
- The detailed diagnostic must cover all first-pass NULL series, including commodity futures, DXY, US10Y, US5Y, US13W and VIX. A count in the summary audit without row-level follow-up is not a closed diagnostic.


## Global macro data-audit decisions (2026-12-08)

- The refreshed detailed audit report is `docs/research/global_macro_trading/reports/data_quality_diagnostics.md` (main SHA `d833de9347f17779bd6c95f228342f083d030408`). Expanded NULL diagnostics now cover US10Y, US5Y, US13W and VIX. Empty OHLC rows are excluded, never forward-filled.
- MOEX weekend/index data are session-specific. From 2025-06-28, additional-session/weekend index calculation used IMOEX2 while official IMOEX close remained the main-session close. From 2026-09-26 MOEX calculates IMOEX/RTSI during all sessions; weekend index values are assigned to the first following working trading day. Never silently merge IMOEX and IMOEX2 or treat every weekend label as an ordinary daily close. Verify 2025-11-01 IMOEX-labelled weekend row.
- For Yahoo continuous commodity futures, OHLC-bound violations usually affect Close itself: Brent 69/69, Gold 430/441, Copper 275/300. Quarantine flagged dates from price features pending independent source/contract validation; do not assume Close is safe just because High/Low are bad. Brent also has 12 consecutive missing weekdays 2009-04-15..30.
- RGBI has 50 OHLC-bound violations (2008-2010), all affect Close. IMOEX has 14 violations in 2003, only 2 affect Close. Use explicit row-level masks; never repair raw data in place.
- US13W has nine suspicious non-positive observations in March 2020, including an implausible High=3.39 on 2020-03-25. Mask/verify before use.
- US10Y/US5Y/US13W NULL rows share 31 dates, consistent with U.S. market holidays. VIX has 331 NULL rows, predominantly U.S. holidays and extraordinary closures. DXY has 1,927 empty Sunday placeholders and 48 other NULL rows, predominantly closures. Exclude missing rows; no forward-fill.
- BTC/ETH weekend date-presence coverage is 100% on eligible Mondays for S&P500, Nasdaq100 and IMOEX. This is not exact intraday availability; accepted first-cycle date-based approximation remains in force.
- Audit remains open pending commodity-source validation/exclusion, IMOEX/IMOEX2 session mapping, explicit masks for RGBI/US13W anomalies, and market-calendar tagging. Do not start processing/EDA before these are resolved or explicitly accepted as exclusions.


## Commodity processing decisions (user-approved, 2026-12-08)

- Brent Yahoo continuous futures: retain full history; mask all 69 OHLC-bound violation dates in the processed layer; exclude empty all-null/zero-volume rows; do not fill the 12-weekday gap 2009-04-15..30.
- Gold Yahoo continuous futures: processed model history begins 2012-01-01. Do not replace with GLDRUB_TOM or silver. GLDRUB_TOM is a distinct RUB-denominated gold-plus-FX exposure; silver is not a neutral gold proxy.
- Copper Yahoo continuous futures: processed history begins 2012-01-01; mask 2019-05-17. Empty rows remain missing.
- Never alter raw SQLite to implement quality decisions. Keep explicit masks/reasons and lineage in processing outputs. Masked price observations must invalidate dependent returns rather than creating bridged multi-day returns.
- Next sprint: close remaining audit gates before processing; then create and validate a reproducible processed daily dataset. Do not begin EDA until processing is complete and reviewed.


## Superseding global macro research state — 2026-12-10

This section supersedes earlier stale statements in this file that said EDA had not started or that the data audit/processing remained the next gate. The approved processed dataset and modular descriptive EDA have since been completed and reviewed.

### Stage 4 EDA: closed as a descriptive pass

- Modular package: `scripts/global_macro_research/eda/`.
- Human reports: `docs/research/global_macro_trading/reports/eda/eda_atlas.md` and `eda_for_review.md`.
- Machine outputs: local under `data/gm_dataset/eda/`; do not ask the user to paste CSVs.
- Six modules: distributions/tails; temporal/rolling behavior; return and absolute/squared-return dependence; exact-interval cross-asset dependence; segment-safe lead/lag; lagged-volatility-state conditional distributions.
- The current return's own value is excluded from the preceding-63-observation volatility estimate used to classify it. A regression test exists, but do not claim the test suite passed without runtime evidence.
- Review digest includes continuity Segment identifiers. Full-sample state quantiles remain retrospective and are not PIT/live thresholds.
- Key descriptive picture: heavy tails and asymmetry; changing volatility through time; weak ordinary-return ACF versus materially stronger absolute/squared-return ACF; substantial but heterogeneous cross-asset dependence; moderate exploratory lead/lag associations; larger return dispersion following high prior-volatility states.
- This is not predictive validation, causal identification, a strategy, or P&L. No p-values, multiple-testing correction, independent holdout, fitted model or backtest were produced.
- The previous own-series momentum/reversal screen remains a narrow exploratory screen, not broad EDA and not proof that other edge classes are absent.
- Do not reopen Stage 1–3 audits or repeat EDA modules without a concrete material defect.

### Stage 5: hypothesis map drafted, not yet approved for execution

Canonical artifact: `docs/research/global_macro_trading/reports/eda/stage5_hypothesis_map.md`.

Six candidate model hypotheses are documented:
1. Realized-volatility forecasting: EWMA baseline, HAR-RV primary, GARCH(1,1) benchmark.
2. Cross-market information transmission into IMOEX/RGBI: own-market baseline versus lagged S&P/VIX/CNYRUB features.
3. Conditional cross-asset covariance/dependence: static rolling covariance versus one preselected dynamic covariance model.
4. Commodity-to-IMOEX transmission: lagged Brent/Copper with own-market and global-risk controls; retain VENDOR_CONTINUOUS_ASSUMPTION.
5. CNY/RUB medium-horizon own-series persistence.
6. VIX/US13W as state markers, not standalone tradable assets.

Each candidate has an economic mechanism, bounded initial specification, target/horizon, model family, baseline, falsification conditions and limitations. The suggested first batch is H1 volatility forecasting plus H2 cross-market transmission, with separate objectives/metrics/reports. This is the Research Agent's recommendation, not yet user approval to implement or run. Wait for the user's explicit selection or modification before coding Stage 5.

Do not turn RGBI's rank-vs-Pearson anomaly into a standard momentum hypothesis. It requires separate diagnosis of distribution shape, outliers and temporal stability before model inclusion.

### Immediate operating state

- Stage 4 descriptive EDA: **closed / reviewed**.
- Stage 5 hypothesis map: **drafted / awaiting user selection**.
- Stage 5 code, tests, statistical inference, OOS forecast checks and backtests: **not started**.
- No local EDA or unit-test runtime is claimed by the assistant. Reports were user-generated and reviewed from GitHub; code/test changes were inspected, but no successful test log was observed.
- Preserve the accepted daily-bar date-grid simplification and vendor continuous commodity-series caveat. Do not silently convert either into a blocker or claim exact intraday availability.


## 2026-12-10 — Claude independent concept generation; authorial hypothesis dialogue checkpoint

Claude's independent concept document is committed at `docs/research/global_macro_trading/reports/eda/claude_independent_hypotheses.md`. It was read as a separate concept pool, not as an audit or replacement of the Research Agent's six-hypothesis map.

Claude generated ten concepts:
- **C1 — Speed of information absorption:** decompose Russian-market daily moves into overnight gap and intraday drift to distinguish true delayed transmission from close-time/calendar effects. Requires usable, unmasked OHLC.
- **C2 — Shock composition:** classify joint equity/rate moves by sign (equities up/down × yields up/down), then study cross-asset responses and changes in equity-bond dependence. This models the type/composition of shock, not simply volatility level.
- **C3 — Russian asset channels:** decompose nominal RUB returns of IMOEX/RGBI into CNY-denominated component and CNY/RUB currency component; study which channel carries external relationships and how exposures shift. CNY is an imperfect hard-currency proxy; USD/RUB is absent.
- **C4 — Drift versus jumps:** two-part/event-intensity models for ordinary small moves versus rare large events in RGBI, CNY/RUB and IMOEX. Effective event count is small and may be dominated by a few episodes.
- **C5 — Joint tails / contagion:** test whether joint extremes exceed a heteroskedasticity-adjusted constant-dependence null and whether joint events cluster. Tail-event sample is limited.
- **C6 — Attention threshold / nonlinear transmission:** test whether cross-market transmission is nonlinear and activates beyond a pre-specified normalized shock size, rather than relying on selected high/low conditional correlations.
- **C7 — Crypto weekend thermometer:** use 24/7 BTC/ETH weekend moves to explain Monday reactions in markets closed over the weekend; sample size is limited.
- **C8 — Event time:** model risk and transmission relative to known event calendars (FOMC, CPI, NFP, CBR, OPEC+ and expiries). Requires a timestamped event calendar not currently in the dataset.
- **C9 — Factor/residual coordinate system:** compare predictability of common risk-factor and idiosyncratic return components with raw returns; requires a pre-defined, point-in-time factor decomposition.
- **C10 — Cross-sectional Russian equity response to global shocks:** use PIT TOP50 stock exposures to global shocks to explain relative returns, rather than only aggregate IMOEX. Requires joining the existing PIT equity panel with macro shocks and controlling market exposure.

Claude's three highlighted concepts: C2 shock composition, C3 Russian asset channels, C1 gap-versus-intraday absorption. Paradigm shifts highlighted: shock-composition states (C2), event-process modeling (C4/C5), factor/residual coordinate system (C9), and channel decomposition (C3).

Important scope facts:
- Claude states it read EDA atlas/digest, journal, context, part of current state and decision-panel builder; it did **not** open `stage5_hypothesis_map.md`. It knew the existing candidate themes from the journal and marked overlaps in its own document.
- Claude did not run calculations, tests or models. Its concepts are proposals, not evidence.
- The independent concept document does not supersede or modify the existing six-hypothesis Stage 5 map.
- The user is now entering a long dialogue with ChatGPT to develop a separate **authorial hypothesis pool**. That dialogue is an active thinking/concept-development thread, not an approved Stage 5 implementation or test plan. Do not prematurely rank, merge, audit, code or schedule the pools.
- After that dialogue, restore this exact research checkpoint: Stage 4 EDA remains closed; the original six-hypothesis map and Claude's ten-concept document both remain preserved as independent inputs; no Stage 5 hypothesis has been approved for implementation and no Stage 5 experiment has started. Resume without asking the user to reconstruct the context.


## Current Global Macro research data contract

The active research substrate is the first-cycle cross-asset daily dataset and point-in-time decision panel documented in `docs/research/global_macro_trading/`. It contains 10 tradable research instruments (IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper), five context markers (VIX, DXY, US10Y, US5Y, US13W) and two volume-only MOEX proxies (CNYRUBF, IMOEXF).

The historical MOEX adjusted-price/PIT TOP50 rules below apply to the separate Russian-equity stock-selection track. They must not be mistaken for the current Global Macro dataset specification. The active program's timing, instrument and processing rules are maintained in `docs/research/global_macro_trading/README.md`, `PROCESS.md` and the canonical reports.
