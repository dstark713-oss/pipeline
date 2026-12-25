# Independent Fundamental Valuation Framework

**Owner-approved: 2026-12-23.** This framework adds a transparent fundamental-valuation layer to Portfolio Agent analysis. It does not change the Research Agent, Quant Tools, selector definitions, portfolio mandate, risk budget, compilation authority or execution boundary.

## 1. Purpose and decision boundary

The valuation layer estimates a defensible range of fundamental value from explicit operating and financial assumptions. It is intended to replace unexamined reliance on sell-side target prices and vague claims that a company is "cheap".

A valuation result is evidence for Portfolio PM, not a BUY/ADD instruction. Portfolio PM remains solely responsible for whole-portfolio decisions. A low market multiple or a DCF discount to market price is not sufficient by itself to initiate or increase a position.

For a proposed new position or material ADD, an applicable independent valuation is a required part of the evidence package. If a method is not suitable or source data are insufficient, record the reason and the exact missing inputs; do not manufacture a valuation or silently waive the gap. Existing positions also require valuation in their initiate-from-cash and retention/REDUCE counterfactuals when a suitable method applies.

## 2. Method selection by business model

Choose the method based on the economics of the issuer, not convenience.

- **Industrial, energy, materials and other non-financial operating companies:** FCFF DCF as the primary intrinsic method when cash flows can be modelled. Use normalized mid-cycle assumptions for cyclical businesses.
- **Stable, cash-generative businesses:** FCFF DCF or FCFE where equity cash flows and financing policy can be modelled consistently. Do not mix FCFF with cost of equity or FCFE with WACC.
- **Banks and other financial institutions:** Excess Return / Residual Income and DDM are preferred. A conventional industrial FCFF-to-EV model is generally inappropriate because debt and interest are operating inputs to a bank's business model, not merely financing.
- **Shipping and other highly cyclical transport businesses:** scenario-based, normalized mid-cycle FCFF with explicit freight-rate, utilization, fleet, contract mix, operating-cost, capex and debt assumptions. Avoid capitalizing a peak freight year indefinitely.
- **Conglomerates or materially distinct business segments:** SOTP where segment economics and liabilities can be separated credibly.
- **Unstable or negative current FCF:** use a staged scenario model only when a plausible path to normalized cash generation can be evidenced. Otherwise mark intrinsic valuation as not currently estimable.

Use more than one method when it provides a genuine cross-check, not to select whichever output supports a preferred action.

## 3. Core DCF mechanics

For an operating company, forecast unlevered free cash flow:

`FCFF = EBIT × (1 − T) + D&A − CapEx − ΔNWC`

Then:

`EV = Σ[FCFF_t / (1 + WACC)^t] + TV_n / (1 + WACC)^n`

`Equity Value = EV − Net Debt − other senior claims + non-operating assets`

`Value per Share = Equity Value / diluted shares outstanding`

Use consistent currency, nominal/real basis, tax assumptions and discount rate. Document treatment of leases, minority interests, pensions, restricted cash, investments, preferred claims and dilution where material. Do not subtract or add an item twice.

For a stable-growth terminal value, make the cash-flow and growth assumptions internally consistent and require terminal growth to remain below the discount rate. Show the terminal value's share of total EV; an output dominated by terminal value must be labelled highly assumption-sensitive.

For banks, residual income can be framed as:

`Residual Income_t = Net Income_t − Cost of Equity × Opening Book Equity_t`

`Equity Value = Current Book Equity + PV(future residual income)`

DDM discounts distributable dividends, not accounting earnings mechanically. Payout must respect capital adequacy, regulatory constraints, growth needs and management policy. Forecast dividends are not declared dividends.

## 4. Forecast construction and source hierarchy

Build the base model from traceable company and market data:

1. Audited annual and interim IFRS/consolidated reports where available; explain when only RAS or another basis is available.
2. Company operating disclosures: production, realized prices/netbacks, volumes, utilization, freight/TCE, fleet mix, unit economics, margins, capex and working capital.
3. Debt, cash, interest expense, tax, share count, corporate actions and segment disclosures.
4. Observable macro and market inputs relevant to the issuer: FX, rates, commodity prices, export discounts, freight rates, taxes and sanctions/logistics constraints.
5. Company guidance may be used as a disclosed management assumption, not treated as independently verified fact.

Sell-side forecasts and target prices are **not base-case model inputs**. They may be shown separately as an external cross-check after the independent model is built. Record source, publication date, reporting period, currency and accounting basis for material inputs. Do not combine RAS, IFRS, adjusted and statutory metrics without an explicit bridge.

Historical results are evidence for model structure and normalization, not an instruction to extrapolate the latest growth or margin indefinitely. Separate reported facts, management guidance, external market assumptions and PM assumptions.

## 5. Scenarios and sensitivity

Where uncertainty is material, construct at least Bear, Base and Bull operating scenarios. Each scenario must have a coherent narrative-to-number bridge: volumes, realized prices/netbacks or rates, margins, taxes, capex, working capital, financing and terminal assumptions.

Do not assign scenario probabilities merely to create a weighted-average target. If defensible probabilities are unavailable, show the scenario valuation range without a probability-weighted point estimate.

Show sensitivity to the assumptions that actually drive value. Typical variables include WACC/cost of equity, terminal growth, normalized margins, commodity netbacks, freight/TCE, utilization, capex, FX, credit costs, payout and regulatory capital. Use a sensitivity table or clearly stated ranges. Do not hide a fragile valuation behind a single precise number.

## 6. Reverse valuation and market-implied expectations

Where useful, run a reverse DCF or equivalent reverse valuation: solve for the growth, margin, netback, freight rate, payout or return on equity required to justify the current market price.

Use it to ask whether the market price already embeds an implausibly pessimistic or optimistic operating path. Reverse valuation is a diagnostic, not proof that the market is wrong.

Comparable multiples (EV/EBITDA, P/E, P/B, dividend yield and sector-specific measures) are cross-checks. Explain peer selection, accounting differences, cycle position and capital structure. A low multiple is not a standalone valuation conclusion.

## 7. Required output for each issuer

Record, at minimum:

- valuation date, share price date/time, currency and source cut-off;
- chosen method and why it fits the business model;
- accounting basis and material data limitations;
- key reported historical inputs and forecast drivers;
- Bear / Base / Bull value per share or an explicit reason scenarios cannot be estimated;
- sensitivity to principal assumptions and terminal-value share where relevant;
- current market price versus valuation range, with implied upside/downside;
- reverse-valuation result where useful;
- multiple-based cross-check and its limitations;
- key thesis dependencies, invalidation conditions and risks not captured by the model.

Report a range, not false precision. If the range is too wide to distinguish plausible actions, say so. Any margin-of-safety threshold is a PM policy choice and must be stated explicitly; do not invent a universal threshold or imply that a DCF discount automatically clears the portfolio's risk and return requirements.

## 8. Model discipline and failure conditions

- Never tune WACC, terminal growth, scenario assumptions or normalization merely to reach a desired target price.
- Never extrapolate peak cyclical earnings or margins as a permanent state without evidence.
- Never treat accounting profit, EBITDA, dividend yield or ROE as interchangeable with distributable cash flow.
- Never treat management guidance, sell-side estimates or forecast dividends as realized facts.
- Never use an unsupported terminal value to conceal weak explicit-period cash generation.
- Never call the model objective or certain. Its advantage is transparency, traceability and sensitivity, not elimination of judgement.
- If source data are missing, contradictory or not comparable, mark the result **INSUFFICIENT DATA / NOT ESTIMABLE** and specify what is missing.
- Preserve the original input data and assumptions so later reviews can distinguish forecast error from model-design error.

## 9. Calculation tooling

Simple DCF/DDM/Excess Return arithmetic and sensitivity calculations may be performed directly in the PM analysis when the model is small and the calculations can be shown and checked transparently. Python or scripts are not a prerequisite and should not be introduced merely for arithmetic.

Use a reproducible spreadsheet/script only when scale, repeated updates, scenario grids, auditability or error risk justify it. Tooling must reproduce the documented formulas and inputs; it must not become an opaque source of assumptions. Any script or workbook is a calculation aid, not a change to Research Agent or Quant Tool code.

## 10. Governance relationship

The valuation layer sits after fundamental/company analysis and before nonlinear Compilation. Quant ranks remain relative selectors, not intrinsic valuations or absolute-return forecasts. Valuation informs compilation alongside operating evidence, market regime, risk, portfolio fit and counterfactuals. It does not override the mandate or risk framework.

The approval of this framework changes the Portfolio Agent's valuation methodology only. It does **not** approve any security, alter current weights, create an allocation target or authorize execution.


## 11. Mandatory execution standard — added 2026-12-24

The framework is not satisfied by naming a valuation method, listing missing work, or repeating that valuation is required. **Portfolio PM owns the research and calculation.** In every full PM cycle the PM must:

1. **Narrative coverage and valuation coverage are distinct.** Every name selected by any active Quant selector must receive a current narrative/fundamental scan and explicit PM disposition. This does not automatically require a new intrinsic valuation. Value every incumbent when no usable current valuation exists; value Quant-selected candidates that PM identifies as genuinely interesting rotation/initiation candidates; and refresh any existing valuation when a material trigger fires. An incumbent outside the current selector universe still receives a retention/REDUCE counterfactual.
2. Retrieve the latest available issuer disclosures, price, market capitalization, diluted share count, cash/debt and operating drivers. If the latest period is only H1, use H1 and label it; do not silently imply 9M data exist.
3. Build the appropriate primary model where inputs permit. A multiple screen is not a completed DCF, DDM, Excess Return or SOTP.
4. Calculate Bear / Base / Bull values from explicit assumptions. Show the formula, units, share count, net-debt/cash bridge and the market-price comparison. Independently recalculate key arithmetic before publishing.
5. Where a primary model cannot be completed, provide the strongest valid cross-check and classify the primary valuation as **NOT ESTIMABLE** with the exact missing inputs and why they matter. This is a bounded result, not a reason to omit the issuer or stop the Compilation.
6. Compile the valuation with Quant evidence, operating quality, regime, factor exposure, liquidity, portfolio fit, incumbent counterfactual and the dynamic MDD budget. No single valuation discount creates a BUY/ADD instruction.

### 11.1 Valuation scope and status labels

Every issuer in the valuation matrix must have exactly one primary status:

- **MODELLED:** primary intrinsic model completed with traceable inputs and Bear/Base/Bull outputs.
- **CROSS-CHECK ONLY:** primary model incomplete, but a valid market-multiple, yield or earnings diagnostic is calculated and clearly labelled as non-intrinsic.
- **NOT ESTIMABLE:** even a defensible primary range cannot be calculated from available reconciled data. State the exact missing inputs; include any safe observable diagnostics.

The valuation matrix must include valuation date, price/date/source, accounting period/basis, share count, market capitalization, net debt/cash treatment, primary method, scenario outputs, sensitivities, cross-checks, and status. Do not mix stale and current prices without marking the different cut-offs. The PM's Quant coverage log is separate and must show every selected ticker, narrative findings, disposition, valuation status (existing/current, refresh triggered, candidate assessment required, or not selected for valuation with reason).

### 11.2 Model-specific minimums

- **Banks:** reconcile common equity/book value, tangible equity where relevant, diluted shares, sustainable ROE, capital adequacy, cost of equity, payout and retained growth. Excess Return and DDM are separate checks; show both when inputs permit. Do not value bank debt as ordinary industrial net debt.
- **Cyclical energy:** normalize realized netback, production, tax, export discount, logistics, capex and working capital across a cycle. Distinguish FCFF from FCFE: FCFF is discounted at WACC and bridged through net debt; FCFE is discounted at cost of equity. Do not add cash twice.
- **Shipping:** normalize TCE/freight rates, utilization, fleet mix, operating costs, maintenance/dry-dock capex, debt and payout. A single high-rate reporting period is not a perpetual run-rate.
- **Technology/platforms:** use staged segment cash flows or SOTP where segment economics materially differ. Reconcile customer funds, restricted cash, fintech deposits, lending assets/liabilities, leases, infrastructure capex and dilution before treating reported net cash as surplus.
- **Housing/credit-linked platforms:** model transaction volumes, take rates, mortgage/developer credit cycle, NPLs, funding costs, working capital and regulatory constraints.
- **Regulated utilities:** model tariff path, allowed returns, subsidy/compensation, capex, debt funding, refinancing and dilution.

### 11.3 Arithmetic and reporting controls

For each scenario:
- FCFF DCF: forecast FCFF explicitly; calculate terminal value from the final explicit-year cash flow grown once by terminal growth; discount the terminal value back by the full forecast horizon; then bridge EV to equity exactly once.
- FCFE DCF: discount equity cash flows at cost of equity. Add only demonstrably excess non-operating cash not already embedded in FCFE.
- Excess Return: opening book equity plus discounted future residual income. Align ROE, cost of equity, growth and retention assumptions.
- DDM: discount distributable dividends, not net income; payout must be compatible with capital, reinvestment and regulation.
- Multiples: show numerator/denominator period alignment and all debt/cash adjustments. Do not compare EV/EBITDA using LTM EBITDA with a 9M enterprise-value numerator without labelling the annualization.
- Reverse valuation: solve for the operating assumptions implied by market price where useful. A reverse result is a diagnostic, not proof of mispricing.

Do not publish a point estimate with false precision. If Bear/Base/Bull assumptions are too wide to discriminate, say so and keep the valuation from authorizing a trade.

## 12. 2026-12-24 implementation record

A valuation pass for 24.12.2026 is recorded in `CURRENT_STATE.md`. Its historical scope is not a permanent rule to value every Quant-union ticker. Going forward, all Quant-selected tickers require narrative coverage; intrinsic valuation is scoped to incumbents, genuinely interesting candidates and trigger-driven refreshes. The PM must preserve this distinction in every report.


## 13. Focused independent-audit implementation record — 2026-12-25
This is a scoped review implementing the clarified coverage standard in section 11:
- Covered current incumbents SBER, TATN, YDEX and the Qwen-highlighted alternative LKOH.
- Explicitly excluded FLOT/Sovcomflot from PM investment-idea scope: it was a Quant RS-only name, not a PM-originated thesis.
- Reconciled SBER Excess Return and DDM assumptions; YDEX staged consolidated FCFE-like cash-conversion proxy remains CROSS-CHECK ONLY and primary SOTP NOT ESTIMABLE pending segment capex, working-capital and Financial Services capital separation; LKOH FCFF DCF uses H1 2026 reviewed statements, explicit NCI/lease/net-cash bridge and normalized scenarios.
- MCFTR 24.12 close and high-water-mark data verified from public sources; tail episode active.
- Owner approved the YDEX 2.0% reduction to 0% and transfer of the full 2.0% allocation to SBMM on 25.12. The accepted working allocation is SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%. This is not a claim that a broker order was placed.


## 9. Financial-institution growth and payout consistency — audit amendment 2026-12-26
For Excess Return / Residual Income and DDM models, explicitly reconcile:
- ROE, retention, payout policy and sustainable book-value growth (g approximately equals ROE times retention) in any steady-state assumption;
- declared/target payout policy versus actual capital constraints and management discretion;
- terminal growth versus a defensible long-run nominal economic growth anchor and the institution's ability to sustain ROE above cost of equity.

A one-stage model is not acceptable when its implied payout contradicts the stated dividend policy, or when the payout-consistent growth rate is not defensible as a perpetual rate. Do not “repair” this by selecting an arbitrary lower g. Use a multi-stage model with explicit near-term payout/ROE and a fade toward sustainable terminal ROE, payout and growth. Show sensitivities.

For example, if ROE is 20% and the target payout is 50%, the near-term sustainable book growth implied by retained earnings is approximately 10%, not 4%. That does not prove 10% is a valid perpetual terminal growth rate; it signals the need for a multi-stage model if long-run nominal growth is lower.

Capital adequacy ratios across institutions are not directly comparable merely by dividing each ratio by its regulatory minimum. Explain differences in numerator, denominator, regulatory regime, buffers and business model before using relative buffer as a ranking argument.
