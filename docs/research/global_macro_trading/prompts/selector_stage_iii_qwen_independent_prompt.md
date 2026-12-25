# Prompt — independent Qwen proposal for Selector Stage III

**Purpose:** obtain one independently authored deterministic Selector architecture for the Global Macro Trading research project. This prompt is designed to be sent to Qwen before it sees any of the other Stage III proposals.

---

You are acting as an independent quantitative-research architect. Produce a rigorous, falsifiable **deterministic Selector proposal** for the project described below.

## Independence requirement

This is a blind first submission. Do not ask for, infer, imitate, summarize, or optimize toward proposals authored by other systems or the project owner. Do not attempt to reach consensus. Do not assume that any existing architecture is preferred. Develop your own candidate from the shared facts and constraints below.

Do not use hidden model preferences, claims about your own internal reasoning, or unsupported assertions. If you use external literature, cite exact papers/books, authors, year, and DOI or stable URL, and distinguish established findings from your own design hypotheses.

## Project objective

Design a deterministic cross-asset Selector that ranks eligible instruments by their prospective relative performance. This is a research component, not a portfolio optimizer, execution engine, or live trading authorization.

The target decision has already been made:
- Primary target: T2, three cross-sectional future-return terciles.
- Primary horizon: H20 usable observations.
- Secondary horizon: H5 usable observations.
- The hindsight Oracle that compared target representations is diagnostic only. Its realized future outcomes must never enter a decision-time Selector.

The fixed ten-instrument research universe is:
- IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper.
CNYRUBF and IMOEXF are volume-only proxies, not price-selection candidates.

## Mandatory benchmark

Every proposed deterministic Selector must be compared with this simple Dual Momentum baseline:
- H5: RS20 + MOM20.
- H20: RS60 + MOM60.

The exact arithmetic contract for RS/MOM source definitions, scales, aggregation, ties and missingness is not yet frozen. Do not silently invent it or add raw values with incompatible scales. If your proposal needs a specific baseline implementation, state the minimum definitions that must be frozen and explain why.

Every candidate must demonstrate incremental value over the same baseline on identical decision dates, eligible instruments, horizons, PIT information and evaluation code. If no candidate clears a predeclared statistical, practical and stability gate, the baseline remains.

## Data and point-in-time contract

- Decision timestamp: 00:05 UTC on date D.
- Features may use only observations strictly before D and module outputs available by the decision timestamp.
- H means usable observations, not equal calendar days or certified exchange sessions.
- No synthetic bars, forward-filling missing prices, or replacing missing values with zero.
- Preserve continuity breaks, source freshness and missingness.
- BTC/ETH weekends remain in the canonical timeline.
- Brent, Gold and Copper carry a vendor-continuous-series assumption. Do not claim verified same-contract futures returns or executable futures P&L.
- All inputs must have source/version, as-of and available-at timestamps, horizon, validity and provenance.

## Shared evidence inventory

The project uses typed evidence. These categories must not be collapsed into one numeric score without a defensible common estimand.

**Alpha / relative ordering**
1. H1 pooled inter-class RS20, evaluated on H20.
2. H1 intra-class rates/FX RS20, restricted to the RGBI vs CNY/RUB pair.

**State**
3. H3-A volatility-state classification.
4. Four EDA-States local survivors:
   - NASDAQ100 H20 K2
   - NASDAQ100 H5 K3
   - GOLD H20 K2
   - S&P500 H20 K2

**Risk**
5. H3-B EWMA(0.94) volatility estimate.
6. C4 EWMA-Gaussian marginal VaR, derived from H3-B and therefore not automatically an independent source.

**Dependence**
7. P5 NASDAQ100 / S&P500 correlation persistence.

**Separate research pool**
8. EDA-derived features excluding direct duplicates of the listed source groups.

The inventory is not a declaration that every item is admitted for decision use. Respect the canonical Stage I source-admission register and its admitted / conditional / quarantine / rejected statuses. Inclusion in your proposal does not promote a source. The EDA-States items remain research candidates unless the register says otherwise. Do not treat H3-B and derived C4 as independent confirmations.

Semantic constraints:
- Relative strength is relative ordering, not an absolute-return forecast.
- H3-A is a state descriptor, not automatically directional Alpha.
- H3-B/C4 are risk estimates, not directional Alpha.
- P5 is a pair-specific dependence statistic, not a general cross-asset ranking signal.
- A source may nominate, constrain, inform, or have no decision authority. Define permissions explicitly.

## Required deliverable

Return a standalone proposal with these sections:

1. **Executive thesis:** one clear architecture and why it is appropriate for the current evidence.
2. **Source permission matrix:** each source's type, nominate/constrain/inform/quarantine/exclude status, scope and rationale. Preserve Stage I admission status.
3. **Exact deterministic decision sequence:** ordered gates and rules from PIT validation through final ranking/abstention.
4. **Ranking mechanism:** exact score/rank logic, normalization, aggregation, tie behavior and any restricted sub-universes. Do not hide unresolved arithmetic behind words such as “combine intelligently”.
5. **State/Risk/Dependence handling:** what each can and cannot change; specify any hard veto only if the threshold is justified and frozen.
6. **Missing, stale, invalid, contradictory and dependent-source behavior:** explicit reason codes and fallback/abstention logic.
7. **Output contract:** fields emitted per decision date × instrument × horizon, including rank, evidence lineage, source permissions, status and reason codes.
8. **Falsifiable expectations:** at least four statements that could be disproved by evaluation.
9. **Failure modes and limitations:** including low coverage, correlated evidence, regime instability, false precision and the risk of overcomplication.
10. **Comparison protocol:** how to compare with the mandatory Dual Momentum baseline on matched dates/instruments using T2, H20 primary and H5 secondary. Include ranking metrics, top-k regret, coverage/abstention, stability, concentration, uncertainty and multiplicity.
11. **Implementation prerequisites:** list anything that must be frozen before coding. Do not write code.
12. **References:** if used, provide verifiable citations and explain exactly which design choice each reference supports.

## Scientific and procedural restrictions

- Do not use hindsight Oracle labels/outcomes as input features.
- Do not change the target, horizons, universe or baseline to make your proposal look better.
- Do not perform feature search, tune thresholds on the full historical sample, or invent an unregistered regime split.
- Do not promote quarantined EDA candidates.
- Do not use portfolio PnL, Sharpe, CAGR, MDD or execution claims as proof of Selector ranking quality.
- Do not conflate Selector ranking with portfolio sizing.
- Do not supply a Markowitz or other sizing formula; sizing is a separate research layer.
- Do not implement or claim tests/results.
- Do not propose majority voting or averaging of proposals. Your submission is one independent candidate, not a consensus.

## Output discipline

Be concrete and critical. Distinguish:
- facts established by the shared project context;
- assumptions you introduce;
- hypotheses that require testing;
- unresolved prerequisites.

If the evidence does not justify a complex selector, say so and propose the simplest defensible architecture. A proposal that largely reduces to the baseline is acceptable if that is what the evidence supports.

Return the full proposal in Markdown. Do not mention this prompt or speculate about the other proposals.


## Common baseline addendum (binding)

The exact benchmark arithmetic has now been frozen in the shared [Stage III Baseline Contract](../reports/selector/selector_stage_iii_baseline_contract.md). Treat that document as a binding addendum to this prompt:
- H5: L=20; H20: L=60 usable observations.
- RS is the cross-sectional percentile rank of trailing cumulative log return across the fixed ten-instrument universe.
- MOM is a strict positive absolute-momentum gate on that same cumulative log return; it is not added numerically to RS.
- The complete PIT, freshness, continuity, tie, missingness, abstention and evaluation contracts are in the linked document.
- The separate Markowitz sizing formula is documented there for the shared project benchmark only. Do not design or include a sizing method in your Selector proposal; sizing remains out of scope for this Qwen deliverable.

This addendum contains no proposal authored by ChatGPT or the project owner. Preserve the independence requirement and do not infer a preferred Selector architecture from the baseline specification.
