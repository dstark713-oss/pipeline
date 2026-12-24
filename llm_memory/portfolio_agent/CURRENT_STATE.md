# Portfolio Agent — current compiled state
**As of:** 2026-12-24 close / decision date 2026-12-24  
**Method:** SCIENCE-v1.0, frozen. Valuation date 2026-12-24.  
**Decision:** **HOLD. No allocation change.** SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; other spot/SBLB 0%, derivatives 0%.

## 1. Live mandate and reward
- Annualized Sharpe (daily returns, r=0, sample standard deviation, √252): target >1.
- Ordinary portfolio MDD <25%; MCFTR left-tail episode MDD <35%.
- Absolute annualized CAGR ≥30%. Risk limits take precedence.
- MCFTR is the primary market reference. SBMM/SBMX are descriptive only, not Reward hurdles.
- Daily supplied portfolio returns are the primary performance input. Compound returns; do not sum daily percentages. Do not demand NAV routinely.
- Tail trigger: MCFTR one-session loss ≥10% or drawdown ≥15% from prior high-water mark.

## 2. Recovered daily performance history
Exact owner-reported returns recovered from this file's earlier PM cycles. One trading session, 18.12, is missing; do not interpolate.

| Date | Portfolio | SBMM | SBMX |
|---|---:|---:|---:|
| 14.12 | +0.03% | +0.04% | +0.81% |
| 15.12 | 0.00% | +0.03% | −0.07% |
| 16.12 | +0.13% | +0.03% | +0.49% |
| 17.12 | −0.04% | +0.03% | −1.28% |
| 18.12 | **MISSING** | **MISSING** | **MISSING** |
| 21.12 | −0.05% | +0.04% | −1.86% |
| 22.12 | +0.14% | +0.03% | +1.74% |
| 23.12 | +0.12% | +0.04% | +1.19% |
| 24.12 | 0.00% | +0.03% | −0.16% |

For the **eight reported observations only**: compounded portfolio return +0.3303%; SBMM +0.2703%; SBMX +0.8109%. Portfolio relative to SBMM +0.0600 pp and to SBMX −0.4806 pp. These are incomplete-window figures because 18.12 is absent.

Descriptive metrics on the eight known observations:
- Sharpe ≈ **8.42** (sample daily standard deviation, r=0, √252).
- Observed-only peak-to-trough drawdown ≈ **−0.09%**. This is not a certified MDD because the missing 18.12 return can alter the path.
- Mechanical annualization of the eight-observation compound return ≈ **10.94%**. Not a reliable CAGR estimate; the missing session also prevents an exact full-window CAGR.
- None of these short-window figures establishes target compliance or degradation. Do not report the old four-session Sharpe 9.04 / CAGR 14.13 as the full available history.

## 3. Current quantitative state
24.12 snapshot: RS 240/60 and Ridge Target B/H20 HEALTHY; PIT TOP50 50 valid series, 49 complete candidates; Ridge `ridge-b-h20-544fe5ddeaf5`, 151,052 training rows, last matured label 23.12. Historical OOS monitor HEALTHY, 2,434 paired dates, latest bar 11.11.2026 (43 days stale). Ridge absolute lift negative over 63/126 observations, positive over 252; Ridge-minus-RS relative lift positive across windows. This is not fresh absolute-return validation.

RS TOP10: CNRU, SIBN, LKOH, TATN, FLOT, HYDR, POSI, DOMRF, HEAD, SBER.  
Ridge TOP10: TATN, LKOH, SBER, ROSN, SIBN, NVTK, OZON, GAZP, CNRU, DOMRF.  
Union: 14. YDEX is an incumbent outside both selectors. Ranks are relative selectors, not return forecasts, probabilities, weights or standalone BUY instructions.

## 4. Market and issuer context
Russia: negative regime; short 1–4 weeks moderately negative; long 3–6 months moderately negative toward neutral conditional on disinflation/easing. CBR key rate 14%; November CPI 7.29% y/y; Urals Baltic discount $35.95/bbl for week to 18.12; Russian oil export earnings −22% m/m in November. Brent alone is not Russian producer netback. Global regime neutral; holiday liquidity thin, US 10Y around 5%, energy-route and trade risks persist.
IMOEX 24.12 −0.50%. Latest located MCFTR observation 23.12 +1.49%; 24.12 close and a complete high-water-mark series were not available, so tail classification remains provisional.

## 5. Fundamental valuation and nonlinear compilation
**Price cut-off:** 24.12.2026; prices/capitalizations from the 24.12 MOEX quote snapshot. Figures below are screening inputs, not executable prices. Scenario values are PM assumptions, not consensus forecasts; no scenario probabilities are assigned.

### Primary scenario models
| Issuer | Method / scenario assumptions | Bear / Base / Bull, ₽ per share | 24.12 price | Read-through |
|---|---|---:|---:|---|
| SBER | Excess Return: BVPS 417 (equity 9.0tn / 21.587bn shares); sustainable ROE 16/20/23%, cost of equity 22/19/17%, g 3/4/5% | 285 / 445 / 625 | 275 | DDM cross-check: 196 / 311 / 389 using annualized 9M EPS, 40/50/50% payout and same cost/growth cases. 9M IFRS profit 1.530tn, ROE 24%, H20.0 13.7%. Low P/B ≈0.66 and annualized P/E ≈2.95, but capital, credit-cost and payout constraints remain. |
| TATN | 5-year FCFE DCF; normalized annual FCFE 140/210/280bn, Ke 22/20/18%, g 2/3/4%, net cash 125bn, 2.251bn shares | 367 / 604 / 944 | 556 | H1 IFRS: OCF 207.9bn, capex 62.5bn, FCF 145.4bn, EBITDA 259.2bn. Terminal value is 41/47/53% of modeled operating value. Price near base; no clear margin of safety. |
| FLOT | DDM; normalized annual adjusted profit 20/32/41bn, 50% payout, Ke 24/20/18%, g 1/3/4%, 2.375bn shares | 18 / 40 / 62 | 70 | 9M adjusted profit 30.8bn; annualized run-rate 41.1bn is not normalized mid-cycle. Net debt rose 80% to $648m; freight and sanctions/route normalization dominate. Current price exceeds bull DDM case. No initiation. |
| YDEX | Staged earnings cross-check only: normalized profit 130/160/190bn × P/E 6/7.5/9; ~402m implied shares | 1,942 / 2,988 / 4,258 | 3,187 | 9M adjusted profit 128.1bn, EBITDA 250bn, capex 115bn; 2026 guidance withdrawn after data-centre attacks. Price near/slightly above base. Full segment FCFF/SOTP not completed; client-funds and infrastructure-capex reconciliation required. |

### Quant-universe and incumbent valuation screen
| Ticker | 24.12 price | Observable valuation evidence | Status / missing primary work |
|---|---:|---|---|
| LKOH | 5,246 | EV/EBITDA ≈2.54x using latest located 12M-to-Jun EBITDA 1.286tn and net cash 379bn | Cross-check only; update 9M cash flows, normalize export/netback and capex, then FCFF. |
| ROSN | 312.3 | EV/EBITDA ≈2.60x using 9M EBITDA 2.264tn annualized and net debt inferred from 1.5x leverage; 9M FCF 733bn | Cross-check only; FCF/working-capital sustainability and debt bridge needed. |
| NVTK | 904.3 | EV/EBITDA ≈3.18x using H1 normalized EBITDA annualized; net cash 43.5bn; H1 OCF less capex ≈80.5bn | Cross-check only; 9M report, LNG project capex, sanctions and normalized FCFF needed. Gas/LNG is not interchangeable with oil exposure. |
| SIBN | 485.9 | EV/EBITDA ≈2.14x; 9M EBITDA 1.266tn, net debt 1.283tn; 9M OCF less capex ≈63bn | Cross-check only; weak 9M FCF conversion, export netback, capex and sanctions require normalized FCFF. |
| GAZP | 91.6 | EV/EBITDA ≈2.36x from net debt 6.455tn / leverage 1.76x; 9M FCF 936bn | Cross-check only; high debt, capex cycle and durability of FCF must be modeled. |
| OZON | 3,341 | 9M revenue 1.056tn, adjusted EBITDA 199.7bn, net profit 18.3bn; market cap 730.7bn | NOT ESTIMABLE: SOTP required. Do not treat reported net cash as surplus without separating FinTech customer funds, deposits, lending capital and segment liabilities. |
| POSI | 1,251 | EV/LTM EBITDA ≈6.0x using LTM EBITDA 16.9bn and net debt/EBITDA 0.76x; scenario multiple check 736 / 1,088 / 1,497 | Multiple cross-check only. 9M IFRS revenue 16.1bn, EBITDA 2.7bn, loss 0.7bn; heavy seasonality/R&D and cash conversion prevent a reliable staged DCF yet. |
| CNRU | 854 | EV/annualized 9M adjusted EBITDA ≈11.1x; scenario multiple check 565 / 759 / 979 | Multiple cross-check only. Need capex, working-capital and normalized housing-advertising cycle cash flows for staged DCF. |
| HEAD | 2,384 | P/E ≈6.1x on annualized 9M adjusted profit; earnings-multiple check 1,775 / 2,705 / 3,804 | Not a primary DCF. Revenue flat; 9M IFRS profit 11bn, adjusted profit 14bn, adjusted EBITDA 15.8bn. Need cash conversion, labor-cycle and payout bridge. |
| DOMRF | 2,145 | P/E ≈3.38x on annualized 9M net profit 86.3bn | NOT ESTIMABLE by Excess Return: bank equity/book value, capital path and payout/capital constraints not reconciled. Developer/mortgage exposure is material. |
| HYDR | 0.4944 | EV/annualized 9M EBITDA ≈3.81x; net debt 833.6bn; 9M OCF 158bn, investing outflow 173bn | NOT ESTIMABLE: regulated tariff, subsidy, capex funding and debt trajectory need an explicit utility model. |
| TATN | 556 | See primary FCFE DCF above | HOLD incumbent 2.5%; no ADD without stronger margin of safety and marginal portfolio-risk evidence. |
| SBER | 275 | See Excess Return/DDM above | HOLD incumbent 3.5%; strongest incumbent valuation evidence, but no ADD until capital/credit-cycle sensitivity is reconciled. |
| YDEX | 3,187 | See staged earnings cross-check above | HOLD incumbent 2%; selector exit blocks ADD, not automatic SELL. Retention/REDUCE counterfactual still requires segment valuation, transition costs and tax. |

Multiples are diagnostics, not substitutes for intrinsic valuation. In particular, annualizing 9M cash flows is a screen, not a normalized forecast. No valuation result is a BUY/ADD instruction.

## 6. Compilation and decision
- **HOLD unchanged:** SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%.
- SBER: strongest dual Quant support among incumbents and most defensible valuation case; current price is below base Excess Return and near DDM downside/base boundary. Capital and credit risks prevent an automatic increase.
- TATN: price near base FCFE value; oil netback/sanctions risk and factor overlap prevent ADD.
- YDEX: price near base earnings cross-check; withdrawn guidance and data-centre risk prevent ADD. No forced reduction without retention counterfactual.
- FLOT: strongest fresh RS-only operating story, but current price above the DDM bull case under the stated payout/cost assumptions; no initiation.
- LKOH/SIBN/ROSN/GAZP/NVTK: low headline multiples are not sufficient. Netback, sanctions, capex, debt and normalized FCF differ materially; no initiation until issuer DCFs are complete.
- POSI/CNRU/HEAD: scenario ranges straddle or sit below current prices; incomplete primary cash-flow models and selector/portfolio-fit constraints block initiation.
- DOMRF/HYDR/OZON: primary valuation not estimable from reconciled inputs; no initiation.
- No candidate has the complete Quant + operating + independent valuation + risk/portfolio-fit package required for a new position.

## 7. Risk and derivatives
Working allocation: 8% equities / 92% SBMM reserve; reported leverage 0%; derivatives 0%. A 50% loss on the equity sleeve is ≈−4% NAV; total wipeout ≈−8% NAV before reserve/operational risks. This is arithmetic, not empirical MDD or certification. No measured covariance/stress matrix is available.
Futures Agent interface is an operating boundary, not a validated live FORTS signal. No supported executable 1–5 day hypothesis or contract-level risk package; keep derivatives at 0%.

## 8. Open work and self-audit
1. Recover 18.12 owner return; do not interpolate.
2. Build matched 20/60/252 return comparisons when the observations exist; current 8-point sample is not enough.
3. Complete primary DCF/FCFF for LKOH, ROSN, SIBN, GAZP and NVTK; complete bank Excess Return for DOMRF; regulated utility model for HYDR; SOTP/segment cash-flow for YDEX and OZON; cash-flow bridge for POSI, CNRU and HEAD.
4. Reconcile factor/covariance and left-tail stress; sector labels are not measured correlation.
5. Obtain 24.12 MCFTR close and continuous high-water-mark series for tail classification.

**Self-audit: PARTIAL.** Eight exact daily return observations recovered and measured descriptively; 18.12 missing. Four issuer-level scenario models/cross-checks produced and all 14 Quant names plus YDEX reviewed. Several candidates remain at multiple-screen or NOT ESTIMABLE status; do not call the valuation matrix fully complete. No Research Agent, Quant Tool or SCIENCE-v1.0 change. No trade authorized.

## Source register
- Prices/capitalizations 24.12: [MOEX quote snapshot](https://finranking.ru/investicii/akcii).
- SBER 9M IFRS: [issuer release](https://www.sberbank.com/investor-relations/groupresults/msfo/msfo_2026_results_of_work_q3).
- TATN H1 financials: [H1 2026 analysis and reported data](https://frontier.eninvs.com/region/ru/article/tatn-q22026?lang=en); [H1 FCF report](https://www.finmarket.ru/database/news/6714465?fid=7319&fs=W).
- FLOT 9M IFRS: [issuer release](https://www.sovcomflot.ru/media/press_releases/item135499.html).
- YDEX 9M: [issuer release](https://ir.yandex.ru/financial-releases?report=q3&year=2026).
- ROSN 9M: [issuer release](https://rosneft.com/press/releases/item/225094/).
- SIBN 9M: [financial results](https://www.finam.ru/publications/item/chistaya-pribyl-gazprom-nefti-po-msfo-za-9-mesyatsev-vyrosla-v-21-raza-20261127-1741/).
- NVTK H1: [issuer release](https://www.novatek.ru/en/investors/events/index.php?id_4=7822).
- GAZP 9M debt/FCF: [Interfax debt](https://m.interfax.ru/1131918); [company statement](https://t.me/s/Gazprom?before=2635).
- LKOH 6M: [IFRS analysis](https://ovanex.org/ir_research_public.php?slug=6042c2b601205165f5ac67b2934334bb).
- POSI 9M: [Kommersant results](https://www.kommersant.ru/doc/9093640).
- CNRU 9M: [issuer release](https://ir.ciangroup.ru/ru/press-center/press-releases/tsian-prodolzhaet-obespechivat-rost-vyruchka-tsiana-vyrosla-na-16-a-rent/).
- HEAD 9M: [AK&M results](https://www.akm.ru/news/pribyl_khedkhantera_po_msfo_za_9_mesyatsev_snizilas_na_2_7/).
- HYDR 9M: [CBonds summary](https://cbonds.ru/news/4194609/).
- DOMRF 9M: [issuer disclosure](https://disclosure.1prime.ru/catalog/-12/%7B9D0AC39D-53FF-4090-91A6-255727E61BF0%7D.uif?print=18.12.2026-09%3A24%3A02).
- OZON 9M: [issuer release](https://ir.ozon.com/ru/sth/ozon-obyavlyaet-finansovye-rezultaty-za-tretiy-kvartal-2026-goda-918a6d93).
