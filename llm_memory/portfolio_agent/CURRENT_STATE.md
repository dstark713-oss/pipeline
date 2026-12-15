# Актуальное состояние портфельного мандата

Последняя компиляция: 2026-12-16. Количественный сигнал в этом снимке остаётся датирован 2026-12-15; governance update не является новым сигналом. Это рабочий снимок, не неизменяемая история. Перед каждым новым решением проверять свежесть данных.

## Режим и риск

Последняя согласованная оценка на 2026-12-11:
- Глобальный режим: -1.
- Российский локальный режим: -1.
- Макро: стагнация, риск рецессии, инфляционная инерция, жёсткие денежные условия, геополитические и инфраструктурные риски.
- Допустимая моделируемая MDD определяется динамически по инвестиционному режиму. Границы: −15% при абсолютном негативе и −30% при абсолютном позитиве. 15% не является фиксированным максимумом или постоянным target; PM обязан оценивать степень позитива/негатива режима и обосновывать выбранную точку внутри диапазона. Моделируемая MDD не гарантирует фактическую просадку.
- В негативном локальном режиме новые покупки требуют сильного подтверждения. Относительная сила не означает положительную абсолютную доходность.

Это последняя сохранённая оценка, а не текущая котировка. Обновлять только при появлении новой информации.

## Рабочая allocation — последнее owner-accepted состояние

SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%; прочие активы 0%. Это принятое рабочее состояние. Meta-audit и governance update не меняют allocation и не дают разрешения на новые сделки. При следующем содержательном триггере Portfolio Agent обязан провести полный анализ по актуальному quant union, но не считать сам факт аудита основанием для пересборки или изменения капитала.

Non-equity cash/reserve sleeve SBMM is portfolio liquidity/risk allocation, not ticker selection by RS/Ridge. No active SBLB position in accepted state.

## Последние количественные сигналы

RS/Ridge signal date **2026-12-15**, generated 18:29:06 UTC; data through 2026-12-15. Status HEALTHY: PIT TOP50 50/50 adjusted-close valid, 49 complete model candidates.

RS 240/60 TOP10: TATN #1 (1.000000), SIBN #2 (0.979167), FESH #3 (0.958333), CNRU #4 (0.937500), FLOT #5 (0.916667), DOMRF #6 (0.895833), LKOH #7 (0.875000), POSI #8 (0.854167), HEAD #9 (0.833333), SBER #10 (0.812500).

Ridge Target B/H20 TOP10: TATN #1 (0.570581), SIBN #2 (0.555921), ROSN #3 (0.551527), DOMRF #4 (0.546561), LKOH #5 (0.546154), POSI #6 (0.545862), MOEX #7 (0.545722), YDEX #8 (0.545656), SBER #9 (0.545208), NVTK #10 (0.541633).

Union = 14 unique names: TATN, SIBN, FESH, CNRU, FLOT, DOMRF, LKOH, POSI, HEAD, SBER, ROSN, MOEX, YDEX, NVTK. Ridge version ridge-b-h20-b47f36edc847; 150,611 training rows; period 2005-12-21 — 2026-11-22; last matured endpoint 2026-12-14; alpha 1000, 10 features.

Historical OOS monitor HEALTHY; research evidence status COMPLETE; 2,434 paired dates. Last OOS bar 2026-11-11. Ridge-minus-RS lift: 63d +1.4635 pp (Ridge -4.9478%, RS -6.4113%); 126d +0.3968 pp (Ridge -3.2284%, RS -3.6252%); 252d +2.8173 pp (Ridge +1.1377%, RS -1.6796%). This is relative selector evidence; it does not guarantee positive absolute returns, especially at short windows. Portfolio Agent uses the tool's reported status and does not impose a separate pristine-holdout requirement.

RS and Ridge scores remain distinct ranks, not calibrated return forecasts.

## Последний нарративный скоркард

Оценки только нарративные. Порядок: локальный режим 1/5/20 сессий; долгосрочный нарратив 20/60/120 сессий.

| Инструмент | Локальный | Долгосрочный |
|---|---|---|
| SBER | 0/0/0 | 0/0/0 |
| YDEX | +1/+1/+1 | +1/+1/0 |
| TATN | -1/-1/0 | 0/0/0 |
| T | 0/0/0 | 0/0/0 |
| LKOH | -1/-1/-1 | -1/-1/0 |
| OZPH | 0/0/0 | 0/0/0 |
| BAZA | 0/0/0 | 0/0/0 |
| Фонд ОФЗ | -1/-1/0 | 0/+1/+1 |

Не смешивать этот общий скоркард с индивидуальной гипотезой владельца.

## Фундаментальные опорные тезисы

Последние исследовательские выводы, не вечные факты. Перед новым решением обновлять цифры и оценку.

- SBER: сильная банковская франшиза; 9М26 прибыль 1.5299 трлн руб. (+17%), ROE 24%, кредитный портфель +8%, H20 капитал 13.7% после дивидендов. Риски: кредитный цикл, качество корпоративных кредитов и запас капитала.
- T: выручка +26%, операционная чистая прибыль +35%, IFRS прибыль +15%, ROE 29.1%, CoR около 5%, кредитный портфель +28%. Высокая чувствительность к кредитному циклу и качеству активов.
- YDEX: выручка 1.17 трлн руб. (+16%), скорр. EBITDA 250 млрд (+30%), скорр. прибыль 128 млрд (+46%), ROIC 32%. Риски: нормализованный FCF не установлен, CAPEX/инфраструктура, разводнение, качество прогноза и оборотный капитал.
- TATN: 1П26 выручка 881.6 млрд (+16%), EBITDA 263 млрд, чистая прибыль 165 млрд, FCF 145.5 млрд, CAPEX 62.5 млрд, чистая денежная позиция 133.4 млрд. Нормализовать цены, налоги и переработку; локальные топливные ограничения.
- LKOH: 1П26 EBITDA 815.3 млрд, прибыль 430.9 млрд, FCF 550.9 млрд, чистая денежная позиция. Риски санкций, зарубежных активов, логистики; нормализованный netback/FCF и оценка не завершены.
- OZPH: 9М26 выручка +6%, sell-out +13%, EBITDA +19%, прибыль +52%, FCF 3.635 млрд, net debt/EBITDA 0.53x (0.83x с факторингом). Упаковки -4%, 74% долга плавающие ставки, оборотный капитал и сезонность.
- BAZA: OIBDA-маржа около 55%, выручка +29%, прибыль +28%; 9М26 FCF -380 млн руб., слабая конверсия прибыли в деньги и дебиторская задолженность.
- SIBN: сильный quant-сигнал, но не основной долгосрочный актив. 9М26 выручка 3.078 трлн, скорр. EBITDA 1.266 трлн, чистая прибыль 495 млрд; чистый долг 1.889 трлн, leverage 1.4x. Налоговая база и инфраструктурные риски требуют осторожности.

## Риск-методология

- В стресс-сценарии владельца 2022 трактуется как полное обесценение доли акций. Это консервативное сценарное допущение, не утверждение о фактическом обнулении внутренних акций.
- Пять выбранных стресс-эпизодов за 21 год (~23.8%) — частота выбранного набора, не калиброванная вероятность будущего кризиса.
- Историческая просадка 42.74% — только грубый линейный прокси. Она не учитывает беты, ковариацию, гэпы, ликвидность, фьючерсный номинал и маржу.
- Для сертификации лимита нужна модель фактических NAV-весов, ковариаций, сценариев, фьючерсов и обеспечения. Без данных соответствие лимиту не подтверждать.
- Всегда разделять целевые веса, фактические NAV-веса, futures gross/net notional, маржу, свободное и зарезервированное обеспечение.

## Неизвестные данные

На последнем подтверждённом наборе отсутствуют актуальный брокерский снимок, NAV, точные исполнения/цены/комиссии, внешние денежные потоки, подтверждённый статус текущих фьючерсов и маржа, позиционная атрибуция PnL и непрерывная согласованная серия портфеля/SBMM/SBMX. Эти пробелы ограничивают фактическую атрибуцию и проверку исполнения, но не отменяют правило: принятая allocation считается рабочим исполненным состоянием без брокерской сверки. Не заполнять неизвестные факты предположениями.


## Operating governance (2026-12-12)

- Владелец делегировал PM самостоятельное прохождение цикла и принятие аналитических решений в рамках мандата; роль владельца — архитектор процесса и контролёр качества reasoning.
- Не подстраивать выводы под удовлетворённость пользователя. Praise/disapproval не являются reward labels и не свидетельствуют о качестве инвестиционного решения.
- Учитывать feedback только как проверяемые данные, корректное замечание о дефекте или явно утверждённое ограничение. Необходимо объяснять и исправлять подтверждённые ошибки, а не автоматически соглашаться.
- Метрики и оценка ex ante фиксируются до наблюдения результата. Процессный контроль отделён от результата рынка и от человеческого одобрения.


## Утверждённая архитектура автономного цикла (2026-12-13)

Рабочая схема: INPUT (daily portfolio PnL, SBMX, SBMM и фактические данные) → DAILY REFLECTION & LEARNING → CUMULATIVE REFLECTION & REASONING → REASONING CORRECTION → MARKET CONTEXT (long/short Grade [-1,+1] и Sure-score [0,1]) → INPUT QUANT → PER-TICKER GRADES (long/short Grade и Sure-score) → COMPILATION (Market Context + Per-Ticker Grades + Quant + fundamentals/valuation) → RISK BUDGET (per market и per ticker) → ALLOCATION → повтор цикла ежедневно.

Reward для сопоставимого интервала: PortfolioReturn - max(SBMXReturn, SBMMReturn). Дневной Reward является наблюдением, не самостоятельной командой на изменение стратегии. Он оценивается вместе с накопленной доходностью, MDD, калибровкой прогнозов, риском и качеством процесса.

Роли: PM самостоятельно проходит все этапы и принимает аналитические решения в рамках мандата и риск-ограничений. Владелец — архитектор и контролёр полноты/качества reasoning, утверждает изменения капитала и исполняет сделки. Будущего обязательного owner-vs-PM consensus нет. Сравнения owner/PM в CUMULATIVE_DECISION_LEARNING остаются историческими записями прежнего режима, а не шаблоном будущего цикла.


## Утверждённые рамки PM (2026-12-14)

- **Quant-only BUY/ADD gate:** новые покупки с нуля и докупки существующих позиций рассматриваются только при сигнале количественного слоя. Фундамент/нарратив/макро/valuation не дают самостоятельного разрешения на BUY/ADD. Для существующих позиций возможны HOLD или SELL/REDUCE без нового quant-сигнала; отсутствие сигнала не означает автоматическую продажу. Quant-сигнал необходим, но не достаточен: далее compilation, risk budget и allocation.
- **Динамический таргетинг MDD:** допустимая моделируемая MDD меняется в зависимости от степени позитива/негатива инвестиционного режима. Границы: −15% в абсолютно негативном режиме и −30% в абсолютно позитивном режиме. Это endpoints, а не фиксированный лимит 15%, не автоматическое переключение и не цель 30%. PM обязан определять степень режима по evidence, обосновывать выбранную точку внутри диапазона, учитывать uncertainty, калибровку, портфельную экспозицию и стресс-тесты. Запрещено хардкодить 15% как постоянный максимум, default target, fallback или безусловный gate. Не разгонять риск ради отыгрыша бенчмарка. Метод оценки режима и выбранный target версионировать по накопленному evidence.
- **Прозрачность:** PM обязан раскрывать в чате все этапы daily loop по порядку и reasoning каждого этапа; нельзя выдавать allocation как black box. GitHub служит накопительной документацией и должен быть обновлён/закоммичен после цикла, без создания отдельных daily-файлов.


## Daily benchmark observation — 2026-12-14

Owner-reported returns: portfolio +0.03%, SBMM +0.04%, SBMX +0.81%. Reward = portfolio − max(SBMM, SBMX) = −0.78 pp; relative to SBMM −0.01 pp, relative to SBMX −0.78 pp. Single-day observation only; no attribution without actual NAV weights, transactions and costs. Track whether quant-only BUY/ADD gate contributes to systematic participation lag across a meaningful sample; no policy change from this datapoint alone.


## Autonomous PM cycle — 2026-12-14 (latest)

### Portfolio source-of-truth qualification
Owner explicitly reported the following last weights and accepted the allocation for execution on 2026-12-14: SBER 7.5%, TATN 5.0%, YDEX 2.5%, SBLB 2.5%, SBMM 82.5%; other listed equities T, OZPH, LKOH, BAZA are 0%. Accepted working allocation: SBER 5.0%, TATN 5.0%, YDEX 2.5%, SBLB 0%, SBMM 87.5%, T/OZPH/LKOH/BAZA 0%, new futures risk 0%. We treat this as implemented working state; do not request broker confirmation unless owner reports a deviation. This totals 100%.

### Updated macro/market read (14 Dec)
- Russia: key rate latest confirmed 14.0%; monthly official series showed Oct inflation 6.87% y/y. December CBR analyst survey revised 2026 inflation forecast to 7.4%, 2027 to 5.2%; 2027 average key-rate expectation 13.5%, GDP forecast 1.1%. This is not a benign easing backdrop; sticky inflation and weak growth imply restrictive policy.
- Market price action: IMOEX fell 1.8% on 11 Dec to 2203.27; 14 Dec intraday it rebounded roughly 1.5% vs Friday, after late-Friday geopolitical optimism; analyst framed recovery as technical and conditional. Brent had fallen below $85 then bounced to ~$85.8. The intraday bounce is not enough to reclassify local regime.
- Local long-horizon Grade -0.60, Sure-score 0.76; short-horizon Grade +0.12, Sure-score 0.42 (weak countertrend rebound, not regime confirmation). Global long Grade -0.20, Sure-score 0.56; global short Grade -0.10, Sure-score 0.48. Scores are PM judgment, not calibrated probabilities.

### Quant refresh 2026-12-14
Current report HEALTHY, 50/50 adjusted-price PIT names valid, 49 complete model candidates. RS 240/60: TATN #1, SIBN #2, CNRU #3, FESH #4, FLOT #5, DOMRF #6, LKOH #7, POSI #8, HEAD #9, SBER #10. Ridge Target B/H20: TATN #1, SIBN #2, YDEX #3, ROSN #4, LKOH #5, MOEX #6, SBER #7, POSI #8, DOMRF #9, NVTK #10. Ridge version ridge-b-h20-8d01fda5c72a; 150,562 training rows; last matured label 2026-12-13. Historical OOS monitor remains STALE (last 2024-10-10, 795 calendar days old), so healthy current fit/data is not fresh proof of current predictive edge. Quant scores are ranks, not return forecasts.

### Compilation and decision
- BUY/ADD gate: TATN and SBER appear in both selector TOP10s; YDEX is Ridge #3 but absent RS. These pass the necessary quant gate, not the sufficient decision test. T and OZPH are absent from both current TOP10s and cannot be initiated/increased under the approved rule.
- TATN: strongest concordant signal, but already 5% in latest reported snapshot; HOLD 5%, no chase/add in negative local regime.
- YDEX: Ridge #3 provides gate; RS absence and stale OOS evidence lower confidence; HOLD 2.5%, no add.
- SBER: dual-selector signal, but RS #10 and Ridge #7 are only mid/low TOP10 placements; trim latest reported 7.5% toward 5% target, not add.
- T / OZPH: no quant gate, target weight 0% for now. Previous consensus weights 2.5% each are superseded by this quant-gated allocation; no new purchases.
- SBLB: long-duration OFZ fund, not cash substitute. With no durable local regime improvement, 2.5% reported position is REDUCE to 0%; do not treat one-day equity rebound as an OFZ trigger. Redirect to SBMM.
- No new futures. Existing POSI/ROSN/SIBN futures status remains unverified; reconcile broker ledger. If any remain open, do not add and close/reduce in line with previously approved exit instructions unless an explicitly re-underwritten risk decision says otherwise.

### Accepted allocation for execution — working implemented state (2026-12-14)
Last reported weights: SBER 7.5%; TATN 5.0%; YDEX 2.5%; T 0%; OZPH 0%; LKOH 0%; BAZA 0%; SBLB 2.5%; SBMM 82.5%. Accepted target: SBER 5.0%; TATN 5.0%; YDEX 2.5%; T 0%; OZPH 0%; LKOH 0%; BAZA 0%; SBLB 0%; SBMM 87.5%; new futures risk 0%. Sum 100%. Changes: SBER -2.5 pp, SBLB -2.5 pp, SBMM +5.0 pp; other listed weights unchanged. Treat accepted allocation as implemented working state, not a pending proposal; no broker confirmation request unless owner reports a deviation. Total equity allocation 12.5%, cash-management sleeve 87.5%. This allocation has a 12.5% equity sleeve, but exposure weight is not a substitute for the regime-dependent modeled-MDD target. The target must be set from the current investment-regime assessment within the approved −15% to −30% boundary; actual modeled MDD cannot be certified without NAV series, stress covariance, current holdings and execution data. Under a deliberately extreme 100%-loss-on-equities stress, the 12.5% equity sleeve alone contributes -12.5% NAV before cash/fees/other instruments; this is a bound scenario, not expected MDD.

### Invalidation / triggers
1. Local regime reclassify only after more than a single session: sustained index/price breadth recovery, oil stabilization, and improving rate/inflation evidence; not merely geopolitical headlines.
2. Add T/YDEX/OZPH or other names only after current quant output includes an eligible signal and full risk/valuation compilation passes.
3. Reconsider SBLB only with credible disinflation/CB easing trajectory and long-bond risk premium improvement; current survey revisions argue against rushing.
4. Quant OOS monitor becoming current is required to raise confidence in Ridge-derived exposure, not to retroactively invalidate today's signal.
5. Accepted allocation is treated as implemented; no broker evidence request. Revise only if owner reports deviation or failure.


## Ridge OOS monitoring correction — 2026-12-14

The historical monitor previously filtered Stage 4 daily metrics to wf1–wf4 and therefore omitted the existing final_lockbox period from historical coverage. The correction is now committed directly to main:

- include wf1–wf4 plus final_lockbox in the historical monitor;
- pair Ridge and frozen RS by fold and formation date;
- report paired date counts for each fold and explicit evidence completeness;
- classify missing fold coverage as INCOMPLETE rather than presenting a partial history as complete;
- keep current signal health separate from historical research-evidence completeness;
- require Portfolio PM to withhold full Ridge research-evidence credit unless evidence is COMPLETE and the OOS monitor is HEALTHY;
- label final_lockbox as previously inspected historical diagnostic evidence, not untouched independent confirmation.

Runtime verification remains pending: focused unit tests and a full-data run must be executed in the user's local data environment. Generated latest.md/latest.json must be inspected after that run; committed code alone is not evidence that the full dataset was successfully monitored.


## Daily observation — 2026-12-15

Owner-reported returns for the stated daily interval: portfolio 0.00%, SBMM +0.03%, SBMX −0.07%. Reward = portfolio − max(SBMM, SBMX) = **−0.03 pp**; relative to SBMM −0.03 pp; relative to SBMX +0.07 pp. Interpretation: portfolio preserved capital during a negative benchmark session, but lagged the cash benchmark by 3 bp. Single observation, not evidence for allocation change. Attribution remains approximate because exact NAV weights/flows and intraday execution are not supplied; public price changes are not a substitute for exact portfolio attribution.


## Автономный PM цикл — 2026-12-15 (fresh quant rerun)

- Quant data date 2026-12-15; report pushed at 18:29 UTC; current and historical monitor HEALTHY/COMPLETE (details above). This supersedes 11/14 Dec rank snapshot.
- Owner-reported same-date return observation retained: portfolio 0.00%, SBMM +0.03%, SBMX -0.07%; reward -0.03 pp. Market proxies from Finmarket for 15 Dec: SBER -0.35%, TATN -0.62%, YDEX -2.18%, SBMM +0.03%. Using adopted weights 5/5/2.5/87.5 yields estimated weighted price/NAV proxy ≈ -0.077%, not 0.00%. This ~7.7 bp discrepancy likely reflects different cutoff/return basis, prices or other attribution effects; do not overwrite owner-reported return or claim exact attribution. Needs a same-cutoff reconciliation only if it becomes recurring.
- Market grades (PM judgment, not calibrated): global long -0.25 / Sure 0.62; global short -0.45 / Sure 0.70. Russia long -0.65 / Sure 0.82; short -0.45 / Sure 0.70. Local regime remains negative; short-term pressure elevated.
- Allocation unchanged: SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%; all other named equities and SBLB 0%; new futures risk 0%.
- Dynamic modeled-MDD allowance selected at -17.5% within policy endpoints [-15%, -30%], because local risk regime is distinctly adverse but not an absolute global collapse. This is a risk-budget objective, not measured portfolio MDD; current 12.5% equity sleeve's total-equity-loss stress alone is -12.5% NAV before costs and residual risks. Full model certification remains unavailable without portfolio covariance/NAV/futures.
- Decision: HOLD existing SBER/TATN/YDEX weights; no additions. No new SIBN or other signal candidate despite quant eligibility: TATN already supplies oil/refining exposure with stronger balance-sheet profile, adding SIBN raises correlated commodity/geopolitical risk and its leverage is materially higher. Keep SBMM reserve.


## Process correction — 2026-12-15 selector-only ticker selection

Owner identified that the 15 Dec PM cycle carried forward previous SBER/TATN/YDEX holdings and weights without fresh quantitative justification, while also mentioning T, BAZA and SBLB. This was a valid process defect.

- T and BAZA are not in current RS/Ridge union and are not active holdings: they must not be presented as candidate picks or considered for allocation. They were historical universe/zero-weight names and should not have entered current decision narrative.
- SBLB is not in current quant dataset and is not an active position in the accepted working allocation (0%). It appeared only in stale legacy context; no active ticker-level grade or allocation consideration is warranted. Remove it from current scope.
- Current quant selector union is strictly the 14 names listed in the 15 Dec signal snapshot. This is the only allowed stock-picking universe for new/maintained equity allocation absent a new signal.
- Prior weights SBER/TATN/YDEX are a historical accepted operational state, not evidence that these weights remain optimal. Their current signals (SBER RS10/Ridge9, TATN RS1/Ridge1, YDEX Ridge8 only) establish signal membership, not their current portfolio weights.
- The previous cycle's HOLD/no-change conclusion is withdrawn as insufficiently re-derived. Rebuild selection from quant outputs and portfolio risk budget. Do not anchor to existing names/weights. No fundamentals/narrative may add a name outside quant union or serve as ticker-picker; they may only inform compilation/risk characterization after quant eligibility.
- Rules currently define quant as necessary gate but do not specify deterministic rank aggregation, cutoff within union, or rank-to-weight mapping. Therefore a single unique portfolio cannot be mathematically inferred from ranks alone. PM must make its selection method explicit and quant-derived (e.g. dual-selector intersection/consensus or declared rank aggregation), then use risk-budgeting for sizing; do not pretend existing allocations are validated by the signal.


## Autonomous PM rebuild — 2026-12-15 (selector-only allocation reconstruction)

The previously recorded 15 Dec HOLD/no-change decision was withdrawn as analytically unproven. This is a fresh allocation derivation, not an endorsement of inherited weights. Current quant report remains the 15 Dec 18:29 UTC HEALTHY report, full union 14, OOS monitor HEALTHY/COMPLETE 2,434 paired dates; latest historical OOS endpoint 2026-11-11 (34 days stale), lockbox previously inspected.

### Selector method newly declared for this cycle
- Eligible names are current RS TOP10 ∪ Ridge TOP10 (14-name union). To avoid discretionary fundamentals as ticker picker, PM uses the **dual-selector intersection** as the selected basket; this is a newly explicit operational rule for this allocation, not a pre-existing hard-coded policy.
- Intersection and rank-sum: TATN (RS1/Ridge1; sum2), SIBN (2/2; sum4), DOMRF (6/4; sum10), LKOH (7/5; sum12), POSI (8/6; sum14), SBER (10/9; sum19). Their ordering is purely consensus rank sum.
- One-selector-only names (FESH, CNRU, FLOT, HEAD, ROSN, MOEX, YDEX, NVTK) remain eligible union/watch candidates but are not in the intersection basket this cycle. This is a selector rule, not a negative fundamental verdict.

### Proposed target (awaiting owner acceptance)
- Equal-weight consensus basket, deliberately avoiding pseudo-precision in rank-to-risk conversion: TATN 1.5%, SIBN 1.5%, DOMRF 1.5%, LKOH 1.5%, POSI 1.5%, SBER 1.5% = 9.0% equities.
- SBMM 91.0%; other equities 0%; SBLB 0%; new futures 0%.
- Equal weights only within the selector consensus set; total risk exposure scaled down to 9% due adverse local/global short-term regime, oil shock/downside, high policy rate and missing current portfolio covariance/NAV stress model. Do not treat 9% as a model-optimized weight.
- Current accepted working allocation before owner acceptance remains SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%. Recommendation does not become implemented until owner says accepted.
- Dynamic modeled-MDD target selected -16.5% (conservative region, but not absolute-negative endpoint), judgmental regime score -0.62/1 with high uncertainty; not an observed/model-certified MDD. Actual portfolio MDD cannot be certified absent NAV history, covariance, and complete current holdings/futures notional.

### Context and triggers
Russia long Grade -0.68/Sure0.84, short -0.52/Sure0.73; global long -0.28/Sure0.64, short -0.48/Sure0.72. CBR rate 14%, October inflation 6.9%, December survey 2026 CPI 7.4% and 2027 5.2%; Brent near $82.86 on 15 Dec amid demand concerns. Upcoming CBR meeting 18 Dec. Revisit after decision, inflation/FX/oil stabilization and quant rerun; remove/trim only under explicit updated decision, not mechanical one-day noise.


## Методологическая коррекция — отмена dual-selector reconstruction (2026-12-16)

Владелец отклонил предложенную 15 Dec реконструкцию с шестью бумагами по 1.5%, построенную на пересечении RS/Ridge и rank-sum. Это предложение **не принято и не является рабочей allocation**. Оно сохраняется выше только как историческая запись ошибки.

Ошибка PM: вместо самостоятельной интеграции разнородных свидетельств PM превратил отсутствие формального rank-to-weight mapping в выдуманное правило dual-selector intersection, затем использовал равные веса без достаточного основания. Это не соответствует ожидаемому reasoning process.

Обязательная замена:
- отдельно оценивать RS и Ridge, не превращая overlap в обязательный gate;
- независимо формировать long/short ticker Grades и Sure-scores;
- оценивать long/short market regime и показывать, как он меняет условную интерпретацию каждого значимого ticker;
- включать fundamentals, valuation и narrative в compilation quant-допущенных имён, но не использовать их для обхода quant-gate;
- учитывать горизонты, корреляции, общие факторы и предельный вклад в портфельный риск;
- объяснять конфликты источников, контрфактические условия и причины отказа от альтернатив;
- выводить risk budget и allocation после compilation, не назначать равные веса ради простоты.

Global Macro, когда отдельный слой будет реализован, станет полноценным источником режима в compilation и потенциально самостоятельным торгуемым слоем. Это будущая работа; текущий учебный цикл остаётся на акциях.

**Рабочая allocation не меняется этим методологическим коммитом.** Последнее owner-accepted состояние остаётся SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, остальные акции и новые фьючерсы 0%. Шестипозиционное предложение 1.5% × 6 не принято.


## Historical Narrative Calibration v0.1 — 2026-12-16

Создан и проверен файл `llm_memory/portfolio_agent/HISTORICAL_NARRATIVE_CALIBRATION.md` (v0.1). Это самостоятельный качественный исторический обзор режимов 2022/2023/2024/2025–2026 и нарративов нефтегазового сектора, банков/финансовой инфраструктуры, технологий/платформ, транспорта/логистики. Основан на публичных источниках; пользователь не предоставлял исторические CSV, ценовые датасеты или ежедневные отчёты. Не использовалась Python-песочница.

Статус: qualitative reasoning prior, не обучение модели, не изменение весов GPT, не статистическая калибровка Grade/Sure и не quant signal. Использовать в ежедневном цикле только с проверкой текущей применимости, point-in-time ограничений, контрпримеров и свежих источников. Allocation не меняется этим исследовательским документом: последнее owner-confirmed состояние остаётся SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, остальные активы 0%.


## Governance update (2026-12-16)

- Canonical operating rules: `PORTFOLIO_AGENT_GOVERNANCE.md`.
- Authority: Research Agent → ready Quant Tools → Portfolio Agent. PM interprets outputs and does not rewrite quant code/signals or research hypotheses.
- Daily control covers quant signal refresh, material information-background changes and portfolio composition. Full ten-stage cycle runs only when a substantive change is detected; quant-output changes have primary trigger priority.
- Attribution reference mix is fixed permanently at 50% SBMX / 50% SBMM. Original mandate Reward remains PortfolioReturn − max(SBMX, SBMM).
- Risk hierarchy: Empirical → Scenario → Tail bound. Dynamic modeled-MDD target remains −15% at the extreme negative regime through −30% at the extreme positive regime.
- Full independent meta-audit cadence: every 12 weeks, plus material-change triggers.
- No allocation change was made by this governance update.
