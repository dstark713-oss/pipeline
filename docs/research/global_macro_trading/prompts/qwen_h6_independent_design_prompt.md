# Independent design request for Qwen — H6 Shared Cross-Market State Space

You are an independent quantitative research architect reviewing the repository `dstark713-oss/pipeline`.

## Task

Produce your own complete H6 research design proposal. Do not copy ChatGPT's proposed design, do not merely critique it, and do not assume its model or feature choices are correct. The user will compare three independent proposals: ChatGPT, Qwen and the user's own design. Your job is to contribute a genuinely independent architecture that can later be compiled into one final specification.

**Hard scope restriction: design only. Do not write code. Do not run tests, backtests, data diagnostics, readiness checks, benchmarks, OOS runs or other experiments. Do not select or freeze a test matrix.** The owner will choose tests only after the competing designs have been compiled.

## Research context you must inspect

Read these repository sources before proposing:
1. `llm_memory/research_agent/CONTEXT.md`
2. `llm_memory/research_agent/CURRENT_STATE.md`
3. `docs/research/global_macro_trading/reports/eda/user_authored_architecture.md` — especially the user's original definition of H6.
4. `docs/research/global_macro_trading/reports/eda/stage1_h3_volatility_design.md`
5. `docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md`
6. `docs/research/global_macro_trading/README.md`
7. Relevant Stage 0 data contract and Stage 2 results, where needed.

Do not assume the previous assistant's summary is correct if repository artifacts contradict it. Cite exact repository paths and distinguish committed facts from your own proposals.

## Fixed facts and constraints

- H6 means a **shared state space for all research instruments**, while allowing instrument-specific conditional responses. It is not merely ten separate asset models and not a buy/sell signal.
- Tradable research universe: IMOEX, RGBI, CNY/RUB, S&P500, Nasdaq100, BTC, ETH, Brent, Gold, Copper.
- Context markers: VIX, DXY, US10Y, US5Y, US13W. CNYRUBF and IMOEXF are volume-only proxies, not price series.
- Decision timestamp convention: approximately 00:05 UTC; use only observations strictly available before the decision. Preserve asynchronous calendars, observation age, freshness, missingness and continuity. Never forward-fill prices, synthesize bars or impute zero returns.
- Crypto weekends remain. Brent, Gold and Copper have the existing vendor-continuous source caveat; do not imply verified same-contract futures returns.
- Existing Stage 1 survivors include H3-A pooled Logistic Regression for volatility-state classification and H3-B EWMA(0.94) for volatility estimation. H3-A target is future realized variance over H5/H20 exceeding comparable preceding realized variance; inspect its exact design and report rather than re-inventing it.
- H3-A existing features include abs_return_1, squared_return_1, log_rv_5, log_rv_20, log_rv_63, rv_ratio_5_20, rv_ratio_20_63. Existing model is pooled L2 Logistic Regression with instrument one-hot and train-only scaling.
- C4.4 is complete. Owner's revised decision: EWMA-Gaussian is the only retained C4 VaR candidate. POT-GPD is KILLED for admission because matched VaR comparisons do not establish incremental improvement over EWMA: positive cells lack paired inferential support / Holm significance. Gaussian GARCH, Student-t GARCH and current QR specification are also KILLED. Do not revive POT because it has an ES output.
- C4 is a marginal tail-risk forecast; H6 is a separate shared-state research question. Do not silently import C4 outputs as H6 features.
- C5 deferred; C9 follows H6 and remains technically unfrozen.
- No long or expensive research runs as a routine development method. No new tests or experiment runs in this design phase.

## What your design must contain

Write a full, self-contained proposal with:

1. **Research question and falsifiable conceptual claim.** Define what a “shared state” means and what it does not mean.
2. **Downstream purpose.** Identify the specific decision or information interface H6 should improve. Explain why the target is appropriate and what it cannot prove.
3. **Target(s) and horizons.** Consider whether to reuse H3-A volatility expansion H5/H20, define a distinct target, or propose a multi-task target. Justify one primary choice. Do not expand scope casually.
4. **Feature architecture.** Enumerate concrete features, formulas/windows, source series, transformations, and economic/statistical rationale. Separate:
   - instrument-local features;
   - cross-sectional/common-state features;
   - macro-context features;
   - latent/learned representation features.
   Explain normalization across heterogeneous assets, absolute-vs-relative scale, duplicated market families, missingness and asynchronous timing.
5. **Model architecture.** Give several concrete model candidates, including a simple baseline, a preferred architecture, and justified challengers. Possible families include pooled/hierarchical GLM, dynamic factor/state-space models, PCA/factor analysis, regime models, nearest-neighbour analogues, tree models or other methods. Do not include methods just to make the list long. Explain what scientific question each model isolates, how instrument-specific response is retained, and how overfitting is controlled.
6. **Output contract.** Define the state vector, per-instrument response, uncertainty, freshness/support flags and metadata.
7. **Data/point-in-time controls.** Cover leakage, fold-local scaling, stale data, continuity, crypto weekends, overlapping horizons and source caveats.
8. **Risks and failure modes.** Explain where the proposed shared representation could be spurious or misleading.
9. **Scope boundaries.** Explicitly state what is excluded and what must not be silently imported from H1/C4/C9/Selector.
10. **Recommended build sequence.** Design-stage order only, no code/test execution.
11. **Open design decisions.** Identify what the owner must decide when proposals are compiled.

## Independence and quality bar

- Do not treat a model's complexity as evidence of quality.
- Do not assume one common state implies common response coefficients.
- Do not assume a historical percentile alone creates cross-asset comparability; discuss absolute risk scales.
- Do not use correlation as proof of transmission or causality.
- Avoid broad feature fishing and model tournaments.
- Keep the first design small enough to be falsifiable and computationally realistic.
- Distinguish your preferred design from alternatives and state what evidence would make you reject your own design later. Do not define exact statistical tests or thresholds yet.
- Do not write generic advice. Commit to concrete feature and model choices, and explain why.

## Output format

Return one Markdown document titled:

`# H6 — Independent Shared Cross-Market State Space Design (Qwen)`

Use clear sections, concrete equations and compact feature/model tables where useful. End with:
- preferred architecture;
- strongest alternative;
- biggest unresolved risk;
- decisions requiring owner input.

Do not edit the repository. Return the complete proposal for owner review.
