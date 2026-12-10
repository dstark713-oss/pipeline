# Risk sizing from Russian market drawdowns — 2026-12-10

## Scope and correction

This is a scenario sizing exercise, not a forecast of crash probability. The sample of crisis episodes is not IID annual Bernoulli data; episodes overlap in time, definitions differ, and the sample is selected after observing crises. “5 episodes / 21 years = 24% annual probability of a 50% crash” is not statistically valid.

For a consistent ruble-market benchmark, use IMOEX price drawdowns:
- 2008: peak-to-trough about -73.9% (Investmint series; alternate published calculations around -68.2% depending peak/window).
- 2014: not a -50% ruble-index crash; full-year MICEX/IMOEX return roughly -7.1%, annual peak-to-trough about -17.9%. RTS dollar index lost roughly 45–49%, largely reflecting ruble depreciation.
- 2020: COVID drawdown about -34.4% on IMOEX.
- 2022: about -55.3% from Oct 2021 peak to Oct 2022 trough.
- 2026: drawdown from the year's peak to trough reported around -32.2%; March–August fall of 22.16% was a prolonged decline, not a 50% crash.

Thus among the user's named episodes, only 2008 and 2022 meet a roughly 50%+ drawdown criterion on the ruble IMOEX price index. The list “2008, 2014, 2020, 2022, 2026 = five 50% crashes” is incorrect.

The 2022 foreign-securities freeze was an infrastructure/custody-access event affecting foreign securities and cash flows held through blocked foreign depositories/NSD chains. It was not a 4.77% probability of the Russian equity portfolio becoming worthless. Do not mix market drawdown with custody/inaccessibility risk. For a Russia-only mandate, foreign custody freeze is not a direct scenario for Russian domestic shares, though sanctions, exchange/depository disruption and trading suspension remain separate tail risks.

## Maximum equity share under simple stress

Assume:
- equity sleeve falls by X%;
- defensive sleeve (SBMM/cash) is unchanged;
- no leverage, futures, margin calls, bond drawdown, correlation shift, taxes or execution gap;
- portfolio drawdown constraint D.

Then maximum equity share E = D / X.

| Equity stress | Max equity for 15% DD | Max equity for 25% DD | Max equity for 30% DD |
|---|---:|---:|---:|
| -50% | 30.0% | 50.0% | 60.0% |
| -55.3% (2022 IMOEX) | 27.1% | 45.2% | 54.2% |
| -73.9% (2008 severe historical) | 20.3% | 33.8% | 40.6% |
| -100% (equity sleeve total impairment) | 15.0% | 25.0% | 30.0% |

These are arithmetic scenario ceilings, not optimal allocations and not guarantees. For the most conservative historical-index stress (-73.9%), a portfolio equity beta budget of about 20%, 34%, or 41% corresponds to 15%, 25%, or 30% portfolio drawdown respectively, under the stated assumptions. If the requirement is resilient to single-name zeroing, use the -100% row for single-name concentration sizing.

## Current construction and action sizing (NAV basis)

Current approved/previous target reference: SBER 7.5%, TATN 5%, YDEX 2.5%, SBLB 5%, SBMM 80%. User now accepts reduction of SBLB; propose target 2.5% pending confirmation of actual broker holdings. Investment equities total 15% before new speculative positions. SIBN speculative long is to be closed (user accepted), so its target notional becomes 0%.

For speculative long futures accepted for ROSN and POSI:
- ROSN LONG: initial notional 1.0% NAV; maximum 1.5% NAV absent fresh evidence.
- POSI LONG: initial notional 0.75% NAV; maximum 1.0% NAV.
- These are gross underlying notional, not margin cash. Contract count must be rounded down using current contract multiplier, quote, NAV, broker GO and liquidity. No quote/NAV/GO means no contract count.
- Aggregate speculative long futures notional cap initially 1.75% NAV, max 2.5% NAV. It overlays, and must be included in total equity exposure/stress rather than treated as free risk.

TATN: hold current 5% target, no add; no reduction solely because the crude scenario math says so. It is already a 5% single-name oil/refining exposure and adding ROSN creates common sector/operational risk. Reconsider reduction if refinery disruption/limits persist, normalized FCF/dividend assumptions deteriorate, or oil/ruble combination weakens the thesis. SBER remains 7.5% target; YDEX 2.5% target/add accepted but no further increase without price/valuation review.

Under the 2008-style -73.9% market stress, spot equities 15% plus futures overlay 1.75% notional implies a rough first-order portfolio shock near 12.4% if both behave like the index and SBMM/SBLB are flat. This is not a proper beta/covariance stress and excludes futures convexity/margin/contract mechanics. At maximum 2.5% futures overlay, rough shock is 12.9%. SBLB is not guaranteed flat and may fall or rise depending rates/liquidity; model its stress separately.

## Decision tree

- If the binding portfolio drawdown limit is 15%: use ~20% as a severe historical index-equivalent equity exposure ceiling; current 15% spot equity plus modest overlay is near but below it. Do not increase total equity beta materially without reducing another exposure.
- If limit is 25%: severe historical ceiling ~34%; current holdings leave room, but only after correlation and single-name stress.
- If limit is 30%: severe historical ceiling ~41%; do not treat this as an allocation target. It is a hard scenario ceiling.
- If single-name total impairment is part of the tolerated stress: aggregate equities must be <=15/25/30% respectively for portfolio drawdown caps 15/25/30%, before considering SBLB and futures.
- If stress test includes correlated equity crash + SBLB drawdown + futures variation margin + illiquidity: reduce the above ceilings; exact reduction requires historical daily portfolio returns, bond ETF series, futures contract exposures and NAV.

## Sources

- Investmint, drawdowns and recovery (IMOEX, MCFTR, 2008/2020/2022; data through Aug 2026): https://investmint.ru/research/prosadki-i-vosстановление/
- RBC, IMOEX March–August 2026 drawdown: https://amp.rbc.ru/rbcnews/quote/31/08/2026/6a95594b9a79471a851d02f4
- Bank of Russia annual report 2014, MICEX vs RTS (ruble index -7.1%, RTS -45.2%): https://cbr.ru/content/document/file/48505/bsr_e_2014.pdf
- 2014 historical index drawdown comparison: https://elib.pnzgu.ru/files/eb/doc/x5YxSwNy16gP.pdf
- Bank of Russia, foreign-securities access restrictions: https://cbr.ru/press/event/?id=14137
- NSD explanation of Euroclear/Clearstream blocking: https://www.nsd.ru/en/faq/


## Probability-weighted model requested by user (revision)

User explicitly requests that the 2022 access/infrastructure event be treated as a **100% impairment of the equity sleeve** in risk calculations, not merely a freeze. This is a conservative imposed scenario assumption, not a claim that Russian domestic shares actually became worthless.

For a deliberately simple empirical prior over the selected 21-year window:
- Probability of one of the five selected Russian stress episodes in a year: p = 5/21 = 23.81%.
- Conditional scenario severities for equity sleeve: 2008 73.9%; 2014 approx. 17.9% (IMOEX peak-to-trough; not RTS USD); 2020 34.4%; 2022 user-imposed 100% equity-sleeve impairment; 2026 approx. 32.2%.
- Conditional average severity = (73.9 + 17.9 + 34.4 + 100 + 32.2)/5 = 51.68%.
- Probability-weighted annual stress loss per 100% equity exposure = (5/21) × 51.68% = 12.30% of that exposure, or 12.30% NAV for a 100%-equity portfolio under this crude model.

For equity exposure E as a fraction of NAV, the model's annual expected stress-loss proxy is:
EL_proxy = E × 12.30%.

At current approximate equity-like exposure 15% spot equities + 1.75% gross futures overlay = 16.75% (assuming futures beta≈1 and excluding SBLB), proxy = 2.06% NAV/year. Spot-only 15% gives 1.85% NAV/year. These are probability-weighted scenario-loss proxies, not forecasts and not expected total return.

If the user's 15/25/30% limits are reinterpreted as **annual expected stress-loss budgets**, maximum equity exposure solves E <= D/12.30%, giving:
- 15% budget: 100% (mathematical cap after clipping at 100%; raw result 122.0%).
- 25% budget: 100% (raw 203.3%).
- 30% budget: 100% (raw 243.9%).

This result is not useful for a maximum-drawdown constraint: the annual expected-loss proxy is too low to constrain exposure. It illustrates why expected loss cannot be substituted for maximum drawdown.

If 15/25/30% remain **conditional portfolio drawdown limits**, the 2022 user-imposed 100%-equity-sleeve impairment scenario directly yields maximum equity-sleeve weights of 15%, 25%, and 30%, respectively, regardless of its assigned frequency. Probability is then used to report likelihood/expected loss, not to relax the conditional loss limit.

Important: the 5/21 prior is an event frequency from a hand-selected episode list, not a calibrated annual crash probability. Episode clustering, definitions, non-stationarity and selection bias mean it should be used as a transparent subjective/empirical prior only. It is not appropriate to claim a precise 23.81% future annual probability.

If “zeroing” means the entire portfolio including SBMM, not just equity holdings, then equity share cannot hedge that scenario: it is a separate whole-account operational tail risk and requires explicit recovery/liquidity planning rather than equity allocation math.
