# Independent audit adjustments — Claude review

Date: 2026-12-02. The audit was treated as a set of hypotheses and consistency checks, not as authoritative fact. Underlying source facts were not independently reverified in this pass.

## Implemented

- **Valuation hurdle:** added explicit limitation that policy rate is only an opportunity-cost reference, not a direct equity cost of capital. No arbitrary risk premium was fabricated; quantified MOS conclusions are deferred until risk-adjusted required-return estimates can be supported. A cross-security hurdle-rate framework is now a required next step.
- **Ratings calibration:** T, YDEX and LKOH downgraded from Buy to Hold/conditional candidate or Hold/Watch, respectively, pending missing bridges/reconstruction. SBER retained as a conditional Buy candidate, not an asserted quantified bargain. TATN, OZPH and BAZA remain Hold/Watch.
- **Ranking/confidence:** replaced attractiveness ranking with research priority and explicitly incorporated unresolved diligence/confidence. No ranking is represented as risk-adjusted portfolio attractiveness.
- **T earnings:** flagged reconciliation between the 9M operating-profit measure excluding investment effects and IFRS attributable profit. The audit's figures are accepted as a reconciliation issue, not independently verified here.
- **YDEX:** rejected EBITDA-minus-CAPEX as FCF. FCF yield remains unproven pending taxes, leases, working capital and SBC treatment.
- **LKOH:** normalized FCF, sustaining CAPEX, export netback and overseas assets/access are not rebuilt; prior valuation range is provisional and not demonstrably conservative. Buy removed pending work.
- **TATN:** valuation inputs require reconciliation of price, shares, capitalization, IFRS earnings, net cash and provider ratios; comparison against LKOH remains low confidence.
- **Pharma sector:** sector-level priority is qualified as conditional on company economics, unit volumes, procurement concentration, working capital and cash flow; defensive demand is not generalized as private demand.
- **Invalidation criteria:** staged re-underwriting conditions remain; a future revision will aim to quantify thresholds where data support them. The Claude example of a particular CoR threshold/two-quarter duration was not adopted as an arbitrary universal rule without a data/credit-cycle basis.
- **Scope:** explicitly label selected seven as a shortlist of long candidates rather than a market-wide screen. Absence of Avoid/Sell does not imply the broader market is investable.
- **Portfolio construction:** SBER, T and YDEX factor overlap and T's Yandex investment exposure noted for portfolio-level analysis, including possible look-through/overlap.
- **Sources:** primary-source recalculation is a priority before portfolio architecture; provider multiples remain provisional.
- **Project hygiene:** README status and links corrected to reflect completed Stages 8–10 and audit addendum.

## Not implemented yet / rationale

- **Brent-to-realized-price/netback bridge:** important and accepted as a follow-up research task, but cannot be asserted without contemporaneous realized Urals, FX, tax, volume and discount data; not fabricated in the valuation revision.
- **LKOH overseas assets split:** accepted as a material unresolved valuation issue; separate asset valuation is deferred until reliable information and transaction/ownership access are verified.
- **TATN arithmetic assertion:** Claude's alleged inconsistency was not adopted as fact without independently reconciling shares, capitalization and source periods; it is recorded as a verification task.
- **OZPH FCF adjustment (~RUB 0.4bn):** not accepted as a factual normalized FCF estimate. Working-capital dynamics and maintenance vs growth CAPEX require a model; simple arithmetic alone is insufficient to establish a sustainable figure.
- **Bank rate transmission:** recognized as important to portfolio/sector work. A generic policy-rate cut does not map mechanically into NIM, funding cost or CoR, so no unsupported direction or magnitude was added.
- **Precise numeric invalidation thresholds:** not copied from the audit as examples without calibration. Observable criteria remain but their thresholds/timing are a follow-up.
- **IT candidate omissions (Astra, POSI, Diasoft, etc.):** audit notes selection bias; no revaluation or rating of omitted names performed in this revision. Shortlist criteria and wider comparison remain future work.
- **Bonds/ETFs:** Stage 3 already includes them in the universe, but the seven-company analysis did not compare them. This is acknowledged as an incomplete research coverage gap, not silently closed.

## Next research tasks

1. Define and estimate a consistent required-return/hurdle framework (equity risk, country risk, company risk and alternatives) without treating policy rate as CoE.
2. Rebuild bank valuation through sustainable ROE, CoE and growth; model rate transmission into NIM, funding and credit cost.
3. Reconcile T's earnings basis; calculate YDEX normalized FCF and yield; rebuild LKOH netback/CAPEX and asset treatment; reconcile TATN; define OZPH FCF and CAPEX classification.
4. Compare equity candidates with Russian bonds, ETFs and currency-linked instruments; widen the screened universe and record selection criteria.
5. At portfolio architecture, examine factor overlap across SBER/T/YDEX, including Yandex exposure inside T where material.
