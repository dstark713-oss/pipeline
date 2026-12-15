# Кумулятивное обучение: владелец, PM и рынок

> Архивные циклы A/B ниже сохраняют прежний owner-vs-PM формат как исторические данные. Они не являются шаблоном будущего процесса и не предполагают консенсус. С 2026-12-13 PM действует автономно; новые циклы интегрируются по утверждённому Decision & Learning Loop.

Последняя компиляция: 2026-12-12. Документ объединяет логику владельца, независимую логику PM и реальность. Новые циклы интегрируются в общую картину, а не добавляются как разрозненные дневники.

## Метод

Сохраняются три объекта: (1) исходное дерево владельца; (2) независимое дерево PM, построенное до сравнения; (3) фактическая реальность — доходности, позиции, исполнение, бенчмарки и атрибуция.

Исходные прогнозы неизменяемы. Сравнивать только сопоставимые интервалы и горизонты. Портфель/SBMM/SBMX — одинаковые даты и база доходности. Кумулятивную доходность считать компаундированием. Внешние потоки учитывать отдельно. MDD считать по NAV/equity series. Разделять целевые веса, фактические NAV-веса, futures gross/net notional и маржу. Атрибуция возможна только при наличии позиций, исполнений и цен. Решение ex ante и результат оцениваются отдельно. Неизвестное остаётся неизвестным.

## Цикл A — решения 2026-12-10, результат 2026-12-11

**Логика владельца**
- SBER 7.5%; YDEX увеличить к 5%; TATN 5%.
- Закрыть SIBN futures.
- ROSN futures 2.5% NAV gross notional; POSI futures 5%.
- Владелец видел общий нефтяной/инфраструктурный риск TATN/ROSN, но считал бизнес-драйверы POSI/YDEX относительно независимыми. Рыночная корреляция POSI/YDEX не была измерена.

**Независимая логика PM**
- SBER 7.5% оставить, не наращивать; YDEX добирать ступенчато к 5%.
- TATN 3.5% вместо 5% из-за общего нефтяного/перерабатывающего риска с ROSN.
- SIBN закрыть; ROSN 1.5% gross notional, POSI 1.0%, общий спекулятивный слой не выше 2.5%.
- Логическая диверсификация бизнесов не равна измеренной рыночной диверсификации; в risk-off корреляции могут расти.

**Согласие**
Закрытие SIBN; не увеличивать SBER; ступенчатый подход к YDEX; разделять инвестиционную и спекулятивную логику; не заполнять резерв ради списка.

**Расхождения**
TATN: 5.0% против 3.5%; ROSN: 2.5% против 1.5%; POSI: 5.0% против 1.0%. Основной спор — размер фьючерсного риска и общая нефтяная экспозиция. Для разрешения не хватало фактических позиций, контрактных параметров, ликвидности и стресс-атрибуции.

**Консенсус**
ROSN и POSI по 1.0% gross notional; TATN 5%; YDEX ступенчато к 5%; T 3.5%, LKOH 1.5%, OZPH 0.75%, BAZA 0.75% — условные лимиты, не обязательные покупки. Резерв не заполнять ради формального веса. Сообщалось об исполнении согласно консенсусу, но точные сделки и веса не были сверены.

**Результат 2026-12-11, сообщён владельцем**
Портфель 0.00%; SBMM +0.11%; SBMX -0.64%. Разница: -0.11 п.п. к SBMM; +0.64 п.п. к SBMX. Позиции, сделки, комиссии, NAV-веса и атрибуция отсутствуют. Результат обошёл SBMX и уступил SBMM, но не позволяет присвоить успех или ошибку конкретным решениям.

**Оценка цикла**
Разногласия сохранены, фьючерсный номинал на консенсусе уменьшен. Правильность решения не проверена из-за отсутствия фактической экспозиции и атрибуции.

## Цикл B — решения 2026-12-11, результат ожидает сопоставимого окна

**Логика владельца**
- Глобальный и локальный режим -1; максимум моделируемой просадки 15%.
- Сохранить восемь имён исследовательского списка.
- В негативном локальном рынке новые лонги только при RS.
- Цели: SBER 5%; YDEX 7.5%; TATN 5%; T 5%; LKOH 0%; OZPH 2.5%; BAZA 2.5%; ОФЗ 2.5% условно после улучшения локального режима.
- Закрыть POSI и ROSN futures перед выходными.

**Независимая логика PM**
- Глобальный -1 + локальный -1 означают сохранение капитала, не широкое размещение.
- 15% — потолок, не цель.
- Для новых покупок при заданном локальном фильтре требуется RS; Ridge-only его не заменяет.
- Цели: SBER 5%; YDEX 2.5%; TATN 5%; T 2.5%; LKOH 0%; OZPH 2.5%; BAZA 0%; ОФЗ 0% сейчас, 2.5% условно.
- POSI/ROSN закрыть; проверить, что SIBN остаётся закрытым. Не открывать замену ради активности.
- Активные акции 17.5%; активные ОФЗ 0%; денежный резерв 82.5%.

**Согласие**
Режим -1; список исследований прежний; SBER 5%, TATN 5%, LKOH 0%, OZPH 2.5%; не добавлять TATN при негативном локальном нарративе; ждать улучшения для ОФЗ; закрыть POSI/ROSN; не поддерживать активность ради активности.

**Расхождения**
- YDEX: владелец 7.5%, PM 2.5%. Владелец принимает Ridge и позитивный локальный/среднесрочный нарратив; PM требует RS для нового лонга, которого у YDEX нет в RS TOP10.
- T: владелец 5%, PM 2.5%. Владелец позитивнее общей нарративной оценки; PM учитывает отсутствие quant-подтверждения и кредитный риск.
- BAZA: владелец 2.5%, PM 0%. PM придаёт больший вес отрицательному FCF, слабой конверсии прибыли в деньги и отсутствию quant-подтверждения.
- Главный методологический спор: насколько строго применять локальный RS-фильтр при позитивном фундаменте, Ridge или нарративе.

**Консенсус**
SBER 5%; YDEX 2.5%; TATN 5%; T 2.5%; LKOH 0%; OZPH 2.5%; BAZA 0%; ОФЗ 0% сейчас, 2.5% условно после улучшения. Активная доля 17.5%, остаток 82.5% в денежном резерве. Это целевые веса, не подтверждение исполнения.

**Результат**
Ожидает правильного окна наблюдения и фактических данных. Результат 2026-12-11 относится к предыдущему циклу и не должен приписываться решению этого цикла.

## Дневные наблюдения

Значения сообщены владельцем; полная брокерская верификация и атрибуция отсутствуют.

| Дата | Портфель | SBMM | SBMX | Δ к SBMM | Δ к SBMX |
|---|---:|---:|---:|---:|---:|
| 2026-12-03 | +0.03% | +0.04% | +0.29% | -0.01 п.п. | -0.26 п.п. |
| 2026-12-04 | +0.06% | +0.11% | -0.61% | -0.05 п.п. | +0.67 п.п. |
| 2026-12-07 | -0.04% | +0.04% | -1.00% | -0.08 п.п. | +0.96 п.п. |
| 2026-12-09 | +0.04% | +0.04% | +1.18% | 0.00 п.п. | -1.14 п.п. |
| 2026-12-11 | 0.00% | +0.11% | -0.64% | -0.11 п.п. | +0.64 п.п. |

Пропуски дат не заполнять. Это не непрерывная серия; по ней нельзя корректно объявить CAGR или MDD.

## Предварительные паттерны — гипотезы, не черты характера

**Владелец**
- В цикле B готов выделять больший вес качественным/позитивно нарративным компаниям без RS, особенно YDEX и T.
- В цикле A предлагал более высокий фьючерсный номинал POSI/ROSN, чем PM.
- Возможная сила: готовность действовать на основе бизнес-качества и опережающего нарратива.
- Возможный риск: фундамент/нарратив может перевешивать тайминг, денежную конверсию и совокупную экспозицию.
- Для подтверждения нужны повторные сопоставимые случаи.

**PM**
- В цикле A ограничивал фьючерсный номинал и общий отраслевой риск.
- В цикле B строже применял RS-фильтр и оставлял больше капитала в резерве.
- Возможная сила: ограничение цены ошибки и неподтверждённого риска.
- Возможный риск: чрезмерно строгие фильтры могут пропускать ранние возможности и задерживать участие в восстановлении.
- Проверять упущенные возможности по последующей доходности и просадке, а не только открытые позиции.

**Совместно**
Согласие есть по широкому режиму и части действий; расхождения чаще возникают в маржинальном размере и допуске к позиции. Сравнивать не только итог консенсуса, но и контрфактическую разницу двух деревьев на одинаковых входах и горизонтах.

## Проверяемые гипотезы

1. Ridge positive / RS absent: дают ли добавления владельца лучший результат, чем ожидание PM, после учёта просадки, волатильности и opportunity cost?
2. Фьючерсное увеличение: компенсирует ли доходность большего номинала дополнительный риск гэпов, ликвидности и маржи?
3. RS в негативном режиме: уменьшает ли плохие входы или задерживает участие в восстановлении?
4. Качество бизнеса без подтверждения цены: возможность или value trap в разных режимах?
5. SBMM-резерв: цена ожидания в растущем рынке и ценность защиты в падающем?

Для каждой гипотезы накапливать число случаев, горизонт, режим, доказательства и контрпримеры.

## Текущий вердикт

- Сохранено независимых циклов: 2.
- Циклов с наблюдаемым, но неатрибутированным результатом: 1.
- Циклов с ожидающим результатом: 1.
- Данных для вывода о превосходстве владельца или PM: недостаточно.
- Уверенность в предварительных паттернах: низкая.
- Главный дефицит: нет регулярной сверки фактических весов, сделок, фьючерсного номинала и атрибуции.

Каждая новая сессия сохраняет исходные деревья, консенсус и исполнение; затем привязывает результат к правильному горизонту, обновляет накопительные метрики и интегрирует подтверждённые уроки. Один эпизод не становится правилом.


## Daily observation — 2026-12-14

**Данные сообщил владелец; broker/NAV verification отсутствует.**
- Portfolio: +0.03%
- SBMM: +0.04%
- SBMX: +0.81%
- Reward = PortfolioReturn − max(SBMXReturn, SBMMReturn) = +0.03% − 0.81% = **−0.78 п.п.**
- Relative to SBMM: −0.01 п.п.
- Relative to SBMX: −0.78 п.п.

**Интерпретация:** за этот дневной интервал портфель почти совпал с денежным ориентиром, но существенно отстал от растущего рынка. Это единичное наблюдение, не доказательство ошибки allocation или устойчивого defensive bias. Без фактических NAV-весов, исполнений и атрибуции нельзя установить вклад конкретных позиций или решений. Сигнал для cumulative review: проверить, соответствует ли текущая экспозиция режиму участия в rally и не создаёт ли quant-only BUY gate систематическую задержку входа; оценивать по серии и горизонту, не менять правила по одному дню.


## Автономный PM цикл — 2026-12-14

### Вход и daily learning
Owner сообщил за день: portfolio +0.03%, SBMM +0.04%, SBMX +0.81%. Reward = 0.03% − max(0.04%, 0.81%) = **−0.78 п.п.**; к SBMM −0.01 п.п., к SBMX −0.78 п.п. Интервал/срез заявлен владельцем; broker NAV/fees/cashflow attribution не предоставлены. Портфель практически повторил денежный ориентир, но отстал от equity benchmark на этом интервале. Это не основание механически увеличить риск.

### Cumulative reflection / correction
Один дневной benchmark lag не доказывает устойчивую underexposure. Однако наблюдение усиливает ранее сформулированную гипотезу: quant-only gate + высокий cash reserve могут задерживать участие в rebound. Пока нет непрерывной серии и actual allocation attribution, это только исследовательская гипотеза. Правила BUY/ADD и adaptive risk не меняются.

### Market context
**Global:** Grade long −0.20 / Sure 0.56; short −0.10 / Sure 0.48. Интерпретация: shock-prone expansion, не глобальная рецессия, но supply/financial shock risks и повышенная ставка дисконтирования.

**Russia:** long Grade −0.60 / Sure 0.76; short Grade +0.12 / Sure 0.42. На 14.12 ключевая ставка 14%; официальный ряд показывал октябрьскую инфляцию 6.87% y/y. Декабрьский опрос ЦБ поднял прогноз инфляции 2026 до 7.4%, 2027 до 5.2%; ожидаемая средняя ставка 2027 13.5%, рост ВВП 2026 0.7%, 2027 1.1%. Рынок 11.12 упал 1.8%; 14.12 внутри дня отскочил ~1.5% на геополитических ожиданиях. Отскок интерпретирован как технический, без смены негативного long regime.

### Quant layer (user-run and pushed)
Signal date 2026-12-14, HEALTHY; PIT TOP50=50, valid adjusted close=50, complete model candidates=49. RS 240/60 TOP10: TATN #1, SIBN #2, CNRU #3, FESH #4, FLOT #5, DOMRF #6, LKOH #7, POSI #8, HEAD #9, SBER #10. Ridge Target B/H20 TOP10: TATN #1, SIBN #2, YDEX #3, ROSN #4, LKOH #5, MOEX #6, SBER #7, POSI #8, DOMRF #9, NVTK #10. Ridge version ridge-b-h20-8d01fda5c72a, n=150,562, last matured target endpoint 2026-12-13. OOS monitor STALE, last paired bar 2024-10-10 (795 calendar days). Current pipeline health and stale historical OOS evidence are separate: current signal valid, predictive edge not freshly re-certified.

### Per-ticker grades (PM judgment, not calibrated forecasts)
| Ticker | Long Grade / Sure | Short Grade / Sure | Decision basis |
|---|---|---|---|
| SBER | +0.10 / 0.58 | +0.15 / 0.45 | dual TOP10 but ranks RS10/Ridge7; quality franchise, high-rate/credit-cycle exposure |
| TATN | +0.25 / 0.62 | +0.35 / 0.55 | strongest dual selector #1/#1; oil/price, refinery and geopolitical risk keep size capped |
| YDEX | +0.30 / 0.56 | +0.20 / 0.43 | Ridge #3 only, RS absent; model OOS stale and valuation/capex uncertainty |
| T | +0.05 / 0.48 | +0.05 / 0.40 | no current RS/Ridge TOP10 signal; credit risk at restrictive rates |
| OZPH | 0.00 / 0.42 | −0.05 / 0.40 | no current selector signal; rate/working-capital exposure |
| LKOH | −0.10 / 0.50 | +0.10 / 0.42 | RS7/Ridge5 quant-positive but oil sanctions, capex/netback and portfolio sector exposure; no existing allocation/strong entry case |
| SBLB | −0.15 / 0.55 | +0.10 / 0.40 | long-duration OFZ convexity if easing, but inflation forecast revisions and high yields keep regime uncertain |

### Compilation
- Quant gate allows candidates TATN, SBER (both lists), YDEX (Ridge only); does not force trade.
- TATN at already reported 5% is held; avoid adding into negative long regime.
- YDEX at 2.5% held; Ridge ranking passes gate but stale OOS and absent RS prevent scaling.
- SBER latest explicitly reported actual 7.5% (10 Dec) reduced to 5% target; quant is present but rank modest and concentration/risk regime dominate.
- T and OZPH absent in current top10 lists. New positions prohibited by quant-only gate, so target 0% each, superseding 12/11 target weights of 2.5%.
- SBLB is a long-duration sovereign bond fund, not cash. Latest reported 2.5% reduced to 0% pending sustained local improvement/disinflation signal; single-day bounce does not satisfy condition.
- No new futures. Prior close instructions POSI/ROSN/SIBN do not substitute for broker confirmation; unresolved exposure is a data-quality/risk-control item.

### Risk budget and allocation
Latest explicitly reported holdings snapshot found: 10 Dec (owner-reported, not broker-verified): SBER 7.5%, TATN 5%, YDEX 2.5%, SBLB 2.5%, SBMM 82.5%. No subsequent broker snapshot or execution reconciliation.

PM target after this review: SBER 5%, TATN 5%, YDEX 2.5%, all other named equities 0%, SBLB 0%, SBMM 87.5%, no new futures. Net equity sleeve 12.5%; reserve 87.5%. Proposed deltas vs latest reported snapshot: SBER −2.5 pp, SBLB −2.5 pp, SBMM +5 pp. This is intentionally lower risk than 15% reference because local long regime remains negative and short rebound is low-confidence. Equity zero-loss stress contributes −12.5% NAV before costs/other exposures; it is not a modeled MDD and no MDD/SBMX comparability certification is possible without NAV time series and full risk data.

### Decision and triggers
Decision: REDUCE SBER to 5%; REDUCE SBLB to 0%; HOLD TATN 5%; HOLD YDEX 2.5%; no BUY/ADD T or OZPH; no new futures; increase SBMM sleeve to 87.5% after execution. No orders were placed and no trade is claimed executed.

Reopen regime only on sustained price/breadth recovery plus oil stabilization and macro confirmation; consider long OFZ only after credible disinflation/easing trajectory. Reopen any new ticker only when quant layer provides a fresh eligible signal and compilation/risk pass. Track whether conservative gate creates persistent benchmark lag over rolling comparable samples, but do not modify it from one day's Reward.


## Process corrections approved by owner — 2026-12-14

Owner accepted PM allocation and raised three process defects:
1. Per-Ticker Grades must cover the **full union of current quantitative outputs** (all RS/Ridge/other selectors), not merely portfolio names or allocation shortlist. Include all unique signal tickers, ranks/scores and source membership; then include current holdings outside signal union as a separate no-current-signal group. PM must produce full long/short Grade+Sure for each relevant name and explicitly show coverage count. Quant-universe candidates cannot disappear silently during compilation.
2. **Accepted allocation is operationally treated as executed.** Owner explicitly stated: if allocation is accepted/in work, assume implementation. Do not request broker reports, label adopted allocation unexecuted, or repeatedly hedge against lack of broker confirmation. Exceptions/deviations are supplied by owner as additional input. This convention is a workflow state assumption, not a claim that external brokerage records were independently inspected.
3. **Attribution research is PM responsibility.** For instrument contributions, first source public historical prices, dividends/corporate actions, fund NAV/total-return data, benchmark series, and futures contract specifications online; compute approximate ticker-level contribution using adopted weights and applicable return intervals. Clearly distinguish exact contribution (when full holdings/flows and total-return series are available), estimate/proxy, and unresolved futures/cash/fees. Do not ask owner to manually prepare ticker return tables or configure QUIK/Luma as default. Only ask for inputs that cannot reasonably be recovered publicly and materially change the answer.

This supersedes previous workflow language requiring broker verification for accepted allocations and narrow ticker-grade coverage. Owner approved these corrections in chat.


## Daily observation — 2026-12-15

Owner-reported: portfolio 0.00%, SBMM +0.03%, SBMX −0.07%. Reward −0.03 pp; excess vs SBMM −0.03 pp; excess vs SBMX +0.07 pp. Defensive outcome on a down-market day, with small underperformance of cash benchmark. One day cannot establish skill, regime or a policy flaw. Current adopted allocation is SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, other listed assets 0%, new futures 0%; owner says allocation accepted for execution, and PM convention treats it as implemented working state. Public market closes provide only proxy attribution; do not infer actual NAV-level contribution without full adopted weights/flows.
