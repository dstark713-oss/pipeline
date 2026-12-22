> **Active-method notice (2026-12-17):** Historical entries containing numeric Grade/Sure and older instructions to use them are preserved as records of prior methodology only. They are superseded by the verbal assessment contract in PORTFOLIO_AGENT_GOVERNANCE.md: current state, short-horizon expected state, long-horizon expected state. Do not revive old numeric scales or rewrite historical entries.



## Owner acceptance and execution — 2026-12-16

Владелец принял свежую allocation первого полного цикла по новой методологии и подтвердил, что доли исполнены:

- SBER 3.5%
- TATN 2.5%
- YDEX 2.0%
- SBMM 92.0%
- Прочие cash equities / SBLB 0%
- Новые futures 0%

Это не прогноз и не предложение, а owner-confirmed executed working state. Предыдущие веса SBER 5% / TATN 5% / YDEX 2.5% / SBMM 87.5% остаются только историческим состоянием и не должны восстанавливаться как anchor. С 17.12.2026 разрешён lightweight Daily Run по трём блокам: quant refresh, существенный информационный фон, состав портфеля. Полный цикл запускается только при существенном триггере согласно DAILY_PM_OPERATING_PROTOCOL.

**Correction 2026-12-16:** владелец уточнил, что SIBN futures был закрыт давно. Все более ранние записи о непроверенном/возможно открытом SIBN futures отражают прежнее состояние информации на дату соответствующего цикла и не описывают текущую экспозицию. С 2026-12-16 SIBN futures считается закрытым; текущий notional/margin не требуется отслеживать. Не переносить старое предположение об открытой позиции в будущие циклы.
# Кумулятивное обучение: владелец, PM и рынок

> Архивные циклы A/B ниже сохраняют прежний owner-vs-PM формат как исторические данные. Они не являются шаблоном будущего процесса и не предполагают консенсус. С 2026-12-13 PM действует автономно; новые циклы интегрируются по утверждённому Decision & Learning Loop.

Последняя компиляция: 2026-12-12. Документ объединяет логику владельца, независимую логику PM и реальность. Новые циклы интегрируются в общую картину, а не добавляются как разрозненные дневники.

> **Актуальность:** датированные решения и веса ниже — история соответствующих циклов, а не действующие allocation targets. С 2026-12-16 предыдущая allocation SBER 5% / TATN 5% / YDEX 2.5% / SBMM 87.5% явно снята владельцем с роли целевой/оптимальной и запрещена как anchor. Текущие правила определяются `PORTFOLIO_AGENT_GOVERNANCE.md` и `CURRENT_STATE.md`. Исторические методологические интерпретации, позже отвергнутые владельцем, не являются инструкциями Portfolio Agent.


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


## Автономный PM цикл — 2026-12-15, повтор после исправления датасета

### 1. Input / data-quality gate
Fresh report committed to `docs/tools/rs_ru_stocks/latest.md`, signal and data date 2026-12-15, generated 18:29:06 UTC. HEALTHY: 50 PIT constituents/50 adjusted-close valid, 49 full candidates. Owner's accepted working allocation is 5% SBER, 5% TATN, 2.5% YDEX, 87.5% SBMM; no other listed holdings or futures risk. Owner-reported return input for the date: portfolio 0.00%, SBMM +0.03%, SBMX -0.07%. No reported change in allocation.

### 2. Daily reflection
Reward = 0.00% - max(+0.03%, -0.07%) = **-0.03 pp**. Slight lag to cash benchmark, outperforming SBMX by 7 bp. Single observation, no action inference. Public price/NAV proxy calculation using Finmarket's 15 Dec marks: SBER -0.35%, TATN -0.62%, YDEX -2.18%, SBMM +0.03%; weighted approximation = 5%×(-0.35%) + 5%×(-0.62%) + 2.5%×(-2.18%) + 87.5%×(+0.03%) = **-0.07675% (~-7.7 bp)**. This differs from owner-reported 0.00% by ~7.7 bp. Price/return cutoff, NAV mark, trade timing, fund accounting or data source may differ; public closes are not exact portfolio attribution. Preserve reported PnL, flag same-cutoff mismatch rather than fabricate an explanation.

### 3. Cumulative reflection
Prior observations remain sparse and non-contiguous. Dec 14 reward -0.78 pp (portfolio +0.03%, SBMM +0.04%, SBMX +0.81%) and Dec 15 reward -0.03 pp. Across two consecutive reported observations, portfolio was behind best benchmark each day, but sample is too small to conclude persistent cash drag; the best benchmark switches from equity to cash, which is exactly why daily reward is a max-of-two metric and can be noisy. Quant-only gate participation-lag hypothesis remains open, not confirmed.

### 4. Reasoning correction
Correction from prior stale run: the previous ranks were 14 Dec data and must not inform this decision. Fresh run updates ranking materially: YDEX falls from Ridge #3 to #8; SBER from #7 to #9; ROSN rises #3; DOMRF #4. The corrected monitor is HEALTHY/COMPLETE, not STALE. Still, final_lockbox was previously inspected and is not independent pristine confirmation; last OOS bar is Nov 11 (34 days old). No methodology change warranted.

### 5. Market context
**Global:** long Grade -0.25 / Sure 0.62; short Grade -0.45 / Sure 0.70. Dec 14 US close: S&P 500 -1.15%, Nasdaq -1.18%, Dow -1.01%, VIX 24.61 (+5.85%); broad weakness and renewed volatility, but indices remain positive YTD and no evidence here of a global recession call.  
**Russia:** long Grade -0.65 / Sure 0.82; short Grade -0.45 / Sure 0.70. MOEX on Dec 15 closed near 2,216, sources vary by session/cutoff but report roughly -0.4% official historical close and ~-1.1% evening/late mark; month performance around -11.6%, year around -19.3%. CBR key rate 14%; Dec 18 meeting imminent, consensus 29/30 economists expects hold. Annual inflation estimates around 7.5% as of Dec 7; Dec survey median forecasts 7.4% year-end 2026 inflation, 5.2% 2027, 13.5% average key rate 2027 and 1.1% GDP growth 2027. Brent indicative futures ~$81.6–83.4, with supply-surplus concerns limiting upside despite geopolitical risks. Overall restrictive nominal rates, sticky inflation, weak growth and local equity drawdown keep risk regime negative. Sources: CBR survey https://cbr.ru/eng/statistics/ddkp/mo_br/ ; Reuters CBR preview https://www.reuters.com/markets/europe/surveys-guide-russias-next-key-rate-decision-after-cyberattacks-on-stats-service-2026-12-02/ ; MOEX/index daily https://profinradar.com/en/markets ; oil https://www.oilpriceapi.com/live/brent-crude-oil-price .

### 6. Quant audit
Signal/data date 2026-12-15, generated 18:29 UTC; HEALTHY current RS and Ridge. Universe 50, 49 complete model candidates. RS 240/60 TOP10: TATN #1, SIBN #2, FESH #3, CNRU #4, FLOT #5, DOMRF #6, LKOH #7, POSI #8, HEAD #9, SBER #10. Ridge Target B/H20 TOP10: TATN #1, SIBN #2, ROSN #3, DOMRF #4, LKOH #5, POSI #6, MOEX #7, YDEX #8, SBER #9, NVTK #10. Union 14 unique. Ridge version ridge-b-h20-b47f36edc847, 150,611 rows, data window through Nov 22, last matured endpoint Dec 14. Historical OOS HEALTHY, COMPLETE, 2,434 paired dates (wf1 549, wf2 550, wf3 395, wf4 410, final_lockbox 530). Last historical bar Nov 11, age 34d. Ridge minus frozen RS lift: 63d +1.4635 pp (Ridge -4.9478%, RS -6.4113%); 126d +0.3968 pp (Ridge -3.2284%, RS -3.6252%); 252d +2.8173 pp (Ridge +1.1377%, RS -1.6796%). Relative advantage is positive in these windows; short windows' absolute returns are still negative. Lockbox was previously inspected, so evidence complete but not untouched independent confirmation. HEALTHY is not a forecast guarantee.

### 7. Full Per-Ticker Grades (14/14 quant union; PM subjective, not statistically calibrated)
Grades show expected direction on the stated horizon; Sure is confidence in that assessment, not probability. Short horizon = roughly 1–4 weeks; long = 3–6 months.

| Ticker | RS rank | Ridge rank | Long Grade / Sure | Short-horizon Grade / Sure | Main reason / key risk |
|---|---:|---:|---:|---:|---|
| TATN | 1 | 1 | +0.20 / 0.62 | -0.25 / 0.65 | Dual selector leader, net cash/FCF profile; oil and refining margin, export/logistics, sanctions and falling Brent |
| SIBN | 2 | 2 | +0.10 / 0.56 | -0.30 / 0.65 | Strong dual rank and operating scale; leverage ~1.4x, parent/Gazprom policy, refinery and sanctions risk |
| FESH | 3 | — | +0.05 / 0.43 | -0.15 / 0.50 | RS-only freight/logistics momentum; trade-flow, capex, governance and liquidity sensitivity |
| CNRU | 4 | — | +0.05 / 0.43 | -0.15 / 0.50 | RS-only real-estate marketplace; possible low-rate benefit, but mortgage/transaction cycle and high-rate demand sensitivity |
| FLOT | 5 | — | -0.10 / 0.45 | -0.25 / 0.55 | RS-only; fleet/shipping cash-flow optionality; sanctions, fleet access, charter rates and liquidity |
| DOMRF | 6 | 4 | -0.15 / 0.54 | -0.30 / 0.60 | Dual selector; mortgage/credit and rate-sensitive balance sheet; IPO/float liquidity and credit-cycle risk |
| LKOH | 7 | 5 | -0.05 / 0.52 | -0.20 / 0.55 | Dual selector, historically cash-generative; oil-price decline, sanctions/foreign assets and capital allocation uncertainty |
| POSI | 8 | 6 | -0.05 / 0.47 | -0.25 / 0.55 | Dual selector; security demand and recurring software potential; high valuation, budget timing, execution and liquidity |
| HEAD | 9 | — | +0.05 / 0.44 | -0.15 / 0.50 | RS-only, platform economics; hiring slowdown, cyclicality, labor market normalization and valuation |
| SBER | 10 | 9 | +0.10 / 0.58 | -0.10 / 0.52 | Dual selector but bottom ranks; strong franchise/low P-B relative, high rates, credit quality, capital/dividend policy |
| ROSN | — | 3 | -0.20 / 0.52 | -0.30 / 0.62 | Ridge-only high rank; integrated scale; oil pressure, capex/debt, sanctions, fiscal extraction and low dividend visibility |
| MOEX | — | 7 | -0.10 / 0.50 | -0.20 / 0.55 | Ridge-only; high rates support cash income but depress trading/valuation and turnover; market activity and regulation |
| YDEX | — | 8 | +0.10 / 0.52 | -0.20 / 0.55 | Ridge-only; digital ecosystem/operating growth, but valuation, capex, dilution and no RS confirmation |
| NVTK | — | 10 | -0.15 / 0.50 | -0.30 / 0.60 | Ridge-only bottom; LNG asset optionality, but sanctions/technology/transport, financing and export constraints |

### 8. Compilation
- Quant eligible (necessary gate only): all 14 union candidates. No eligible signal is automatically a BUY.
- Highest concordance: TATN and SIBN (#1/#1, #2/#2), then DOMRF, LKOH, POSI dual-ranked. RS-only names FESH/CNRU/FLOT/HEAD; Ridge-only ROSN/MOEX/YDEX/NVTK.
- Current portfolio already holds the strongest dual name TATN, plus SBER (dual rank #10/#9) and YDEX (Ridge #8 only). Their present weights are modest; fresh ranks do not justify adding into adverse local regime.
- SIBN is the strongest marginal challenger but would add correlated oil/refining exposure; compared with TATN, leverage and parent/policy risk are less attractive. No initiation.
- DOMRF is dual rank but direct high-rate mortgage/credit exposure is a poor fit while 14% policy rate and ~7.5% inflation persist. LKOH dual rank but oil downside/sanctions risk and already energy exposure argue no add. POSI dual rank but expensive execution/valuation and technology risk. RS-only candidates not enough to overcome market regime; Ridge-only YDEX has lower rank and model-specific evidence.
- SBER is qualitatively stronger on valuation/quality but has only #10/#9 ranks, short-term resilience not enough to expand. Hold.
- TATN strongest cross-sectional signal, but falling Brent/supply surplus and existing 5% exposure: hold, no chase.
- YDEX long-term positive business narrative, yet Ridge #8 only, no RS and risk-off short horizon: hold 2.5%, no add.

### 9. Risk budget
Regime is negative, but not absolute catastrophe: global indices remain modestly positive YTD and Ridge relative evidence has positive lift; Russia local drawdown and sticky inflation are materially adverse. Dynamic modeled-MDD allowance selected **-17.5%** (between policy endpoints -15% absolute negative and -30% absolute positive), near conservative end. Not a fixed maximum, not observed MDD, not a hard guarantee. Current 12.5% equity allocation; total-equity-loss stress alone = -12.5% NAV before fees and residual risk. 87.5% SBMM is not identical to zero risk but is a liquid reserve sleeve. No leverage/new futures; this keeps risk below the selected allowance because covariance/gap/stress model and full portfolio NAV series are not available. Do not spend remaining modeled risk budget merely because it exists.

### 10. Allocation / triggers
**No change** to adopted working state:
- SBER 5.0% HOLD
- TATN 5.0% HOLD
- YDEX 2.5% HOLD
- SBMM 87.5%
- T, OZPH, LKOH, BAZA, SBLB 0%
- new futures 0%

No SELL/REDUCE: three holdings retain fresh quant eligibility, and none shows a single-factor deterioration enough to outweigh the costs of churn. No BUY/ADD: negative local regime, current 12.5% equity sleeve, oil/sector concentration and uncertain actual-return attribution. Reassess after Dec 18 CBR decision, fresh CPI/full November data, sustained breadth recovery, Brent stabilization, and continued signal/OOS health. If regime worsens or current signals leave union, re-underwrite holdings; no automatic liquidation from rank alone.

**Process/data issue:** public same-date weighted proxy implies roughly -7.7 bp vs owner-reported 0.00%; preserve the owner series as authoritative for reported reward and investigate cutoff/marking only if repeatable. This does not alter current weights.


## Owner audit / PM correction — selector-only ticker universe, 2026-12-15

> **Historical review, partially superseded:** the following audit correctly identified anchoring to inherited weights and missing rule definitions, but its interpretation that “quant alone defines ticker selection and non-quant inputs may only characterize risk/scale” was not accepted as a final policy. The owner clarified on 2026-12-16 that quant eligibility is a necessary BUY/ADD gate, while fundamentals, valuation, narrative, macro, correlations and horizon interactions participate in nonlinear compilation and may affect the final decision among eligible candidates. No dual-selector intersection, rank-sum or equal-weight method is mandatory. The approved rule is in `PORTFOLIO_AGENT_GOVERNANCE.md`.


Owner correctly challenged the latest cycle: PM anchored to inherited SBER/TATN/YDEX weights, used fundamental/sector narratives to choose between quant-qualified candidates, and carried T/BAZA/SBLB into the discussion despite those not belonging to current selector union/active allocation. This is a process error, not merely a presentation issue.

### Findings against current written rules
- ROLE_AND_RULES says RS/Ridge are selectors, and BUY/ADD requires current quant signal. It permits HOLD/SELL for existing positions without signal, but this exception does not authorize carrying forward old weights as if they were newly optimized.
- DAILY_PM_OPERATING_PROTOCOL asks compilation to combine quant, fundamentals, valuation, market context, correlations and risk. The coherent interpretation: **quant layer alone defines ticker eligibility/selection; non-quant inputs may characterize risk and determine whether/how much portfolio risk to allocate, but cannot nominate or substitute a ticker.** If the owner intended fundamentals to rank eligible names against each other as ticker-picker, this would conflict with “only quantitative layer signals.”
- No written deterministic rank aggregation / selector cutoff / rank-to-weight rule exists. A 14-name union is the eligible signal universe; a dual-selector subset is an objectively stronger consensus set, but selecting it as a hard rule would itself be a newly adopted methodology. Existing rules do not uniquely derive weights.
- T and BAZA: absent from current quant union and not active accepted holdings; should not have been included as current candidate allocation decisions.
- SBLB: absent from quant dataset and 0% in current accepted allocation; it is not an active holding/control case. Its inclusion was stale memory contamination and must be removed from current scope.
- Current signal membership for old equity positions: TATN #1/#1, SBER #10/#9, YDEX Ridge #8 only. That supports their quant eligibility, but does not support inherited 5/5/2.5 weights.
- Withdraw prior 15 Dec “no-change” allocation conclusion as analytically unproven. Do not claim prior weights are revalidated. Need rebuild from quant union using explicit selector-derived method, then sizing/risk budget. Fundamental narratives cannot justify TATN over SIBN or pick a name outside the selector set.

This correction preserves historical audit trail; it does not rewrite the prior ex ante decision.


## Autonomous PM cycle — 2026-12-15: selector-only reconstruction

### Input / reward / reflection
Owner-reported 15 Dec: portfolio 0.00%, SBMM +0.03%, SBMX -0.07%; reward = 0.00 − max(+0.03,−0.07) = −0.03 pp. Relative SBMM −0.03 pp; relative SBMX +0.07 pp. Single day; no allocation inference. Public-price weighted proxy discrepancy (~−0.077% vs reported 0.00%) remains a cutoff/marking/return-basis issue, not permission to overwrite owner NAV return.

### Correction
Prior HOLD/no-change was withdrawn. Previous holdings are not anchors. Quant is sole ticker picker; fundamentals, valuation, narrative and macro may characterize risk/scale only after signal eligibility, not choose a name. The written process lacked selector aggregation/cutoff and rank-to-weight rules. For this cycle I declare a transparent new method: dual-selector intersection, ordered by rank sum; equal weights inside selected basket; discretionary overall sleeve scaled by risk regime. This is not retroactively claimed as an existing rule.

### Market context (PM judgment, not calibrated)
- Russia long Grade -0.68 / Sure 0.84; short -0.52 / Sure 0.73.
- Global long Grade -0.28 / Sure 0.64; short -0.48 / Sure 0.72.
- Local is strongly adverse: key rate 14%, Oct CPI 6.9%, December CBR survey expects 2026 year-end inflation 7.4%, 2027 5.2%; market remains rate-sensitive. Brent fell to about $82.86 on 15 Dec, demand/supply outlook concerns outweighing geopolitical supply risks. CBR meeting 18 Dec is near-term event risk. A one-day MOEX rebound on 14 Dec is not durable regime confirmation.

### Quant audit
Signal date 2026-12-15; report 18:29 UTC; HEALTHY; PIT adjusted-close coverage 50/50, 49 complete model candidates. RS 240/60: TATN1, SIBN2, FESH3, CNRU4, FLOT5, DOMRF6, LKOH7, POSI8, HEAD9, SBER10. Ridge Target B/H20: TATN1, SIBN2, ROSN3, DOMRF4, LKOH5, POSI6, MOEX7, YDEX8, SBER9, NVTK10. Union 14. Ridge version ridge-b-h20-b47f36edc847, 150,611 training rows, training through 2026-11-22, latest matured endpoint 2026-12-14. Historical OOS HEALTHY/COMPLETE 2,434 paired dates: wf1 549, wf2 550, wf3 395, wf4 410, final_lockbox 530; latest OOS bar 2026-11-11 (34 days old). Ridge-minus-RS lift 63d +1.4635pp, 126d +0.3968pp, 252d +2.8173pp. Absolute returns on 63/126d Ridge windows were negative; positive relative lift is not absolute alpha. Lockbox inspected earlier, not untouched independent confirmation.

### Per-ticker grade refresh (subjective, not calibrated; short=1–4 weeks, long=3–6 months)
| Ticker | RS/Ridge | Long Grade/Sure | Short Grade/Sure | Main risk characterization |
|---|---|---|---|---|
| TATN | 1/1 | +0.15/0.60 | -0.35/0.70 | dual leader; crude price, export/refining margin, sanctions |
| SIBN | 2/2 | +0.05/0.54 | -0.40/0.70 | consensus; leverage, parent policy, refining and oil beta |
| FESH | 3/— | 0.00/0.42 | -0.20/0.50 | RS only; trade flows, capex, governance/liquidity |
| CNRU | 4/— | +0.05/0.42 | -0.20/0.52 | RS only; mortgage/transaction cycle and high-rate sensitivity |
| FLOT | 5/— | -0.10/0.44 | -0.30/0.56 | RS only; shipping rates, sanctions, fleet access/liquidity |
| DOMRF | 6/4 | -0.20/0.55 | -0.35/0.62 | dual; mortgage credit, funding/rate regime, float/liquidity |
| LKOH | 7/5 | -0.10/0.53 | -0.25/0.58 | dual; crude downside, sanctions/assets, capital allocation |
| POSI | 8/6 | -0.10/0.48 | -0.30/0.58 | dual; valuation, procurement/budget timing, execution |
| HEAD | 9/— | +0.05/0.43 | -0.20/0.51 | RS only; hiring cycle and valuation |
| SBER | 10/9 | +0.05/0.56 | -0.20/0.57 | dual but low consensus rank; credit quality and rate sensitivity |
| ROSN | —/3 | -0.25/0.51 | -0.40/0.65 | Ridge only; crude, capex/debt, sanctions/fiscal extraction |
| MOEX | —/7 | -0.10/0.50 | -0.25/0.56 | Ridge only; trading activity/regulation vs high-rate cash income |
| YDEX | —/8 | +0.05/0.51 | -0.25/0.57 | Ridge only; growth/capex/valuation, no RS confirmation |
| NVTK | —/10 | -0.20/0.49 | -0.35/0.62 | Ridge only; LNG technology, transport, sanctions/financing |

### Compilation
Selector intersection = TATN, SIBN, DOMRF, LKOH, POSI, SBER; rank sums respectively 2,4,10,12,14,19. Highest consensus is objectively TATN/SIBN, then DOMRF/LKOH/POSI/SBER. No fundamental story was used to pick among names. The remaining eight names stay in union but fail this cycle's declared two-model consensus selector, not necessarily their business case.

### Risk budget and allocation
Investment regime judged -0.62 (0=neutral, -1=absolute adverse), uncertainty high. Dynamic modeled-MDD target -16.5%: near conservative endpoint given restrictive domestic rates, falling oil, risk-off short-term price action; not the absolute-negative floor because there is no evidence of systemic global market collapse. This is a subjective target inside approved [-15%, -30%], not a realized/model-certified MDD. No covariance/NAV/futures complete data to claim portfolio model certification.

**Proposed (not yet owner-accepted):** six-way equal consensus basket at 1.5% each = 9% equity; SBMM 91%; all other equity 0%; SBLB 0%; new futures 0%. Equal weights avoid false precision in mapping ordinal ranks to expected return. Scale the sleeve to 9% because the regime is negative and correlated commodity cluster TATN/SIBN/LKOH plus broad local rate risk makes a larger allocation unjustified absent stress/covariance evidence. This remains a judgmental sleeve cap, not optimized risk parity. No modeled-loss guarantee.

### Alternatives rejected
- Inherited SBER/TATN/YDEX 5/5/2.5: rejected as anchor; YDEX is Ridge-only and outside intersection, SBER rank-sum 19 vs stronger consensus names.
- Single-selector names as additions: rejected by explicit dual-consensus rule this cycle, while retained in union for re-evaluation.
- Futures: zero, because contract notional/margin/current positions not reconciled and no need to lever the same commodity exposures.
- Full 14-name union: rejected as noisy and dilution of selector agreement; union defines eligible set, not automatic basket.

### Invalidation
Review following CBR 18 Dec decision; sustained breadth and oil stabilization; quant ranks leaving intersection or fresh OOS degradation; verified NAV/covariance stress model; user reports of execution/position mismatch. No automatic sell purely due one rank change; rerun full cycle.


## Learning correction — 2026-12-16: compilation must integrate, not intersect

### Ошибка PM
После выявления пробела в письменных правилах PM самовольно подменил reasoning жёстким dual-selector intersection RS/Ridge, затем построил шестипозиционную equal-weight allocation (1.5% на бумагу). Владелец прямо отклонил этот подход. Проблема не в том, что итоговое действие «ничего не менять» совпало с ожидаемым; проблема в том, что ход анализа был неверным и не демонстрировал самостоятельной интеграции evidence.

### Что исправлено в методе
- RS и Ridge должны рассматриваться раздельно, с анализом каждого типа сигнала и его горизонта/качества. Их overlap — дополнительное свидетельство, не обязательный selector.
- Market Context должен реально взаимодействовать с ticker-level grades и quant signals: режим меняет условную интерпретацию, уверенность, timing и допустимый риск.
- Long/short ticker Grades и Sure-scores должны быть рабочими переменными compilation, а не декоративной таблицей.
- Fundamentals/valuation/narrative входят в синтез quant-допущенных кандидатов и влияют на относительную привлекательность, качество риска и размер; они не открывают обходной путь для тикеров без quant-сигнала.
- Корреляции, общие факторы и концентрация учитываются на уровне предельного портфельного риска, а не только на уровне названий бумаг.
- Конфликты сигналов и горизонтов требуют объяснения. Ни RS-only, ни Ridge-only, ни двойное подтверждение не дают автоматического действия.
- Никакой default equal-weight, rank-sum или dual-selector basket без отдельного обоснования.
- «Ничего не менять» может остаться правильным решением, но должно быть выведено из сравнения альтернатив и сценариев, а не из инерции.

### Global Macro — future architecture
Когда Global Macro layer будет добавлен, он должен быть полноценным входом compilation для оценки режима, а не только контекстным комментарием или stock-risk modifier. В дальнейшем он также должен рассматриваться как потенциально торгуемый слой с собственными сигналами, горизонтом, risk budget и allocation. До его реализации текущая учебная практика ограничена акциями.

### Поведенческий критерий прогресса
Владелец не должен ежедневно выполнять за PM работу аналитика и аудитора reasoning. PM обязан самостоятельно проходить полный цикл, выявлять собственные ошибки, проверять замечания владельца по существу и сохранять в cumulative learning подтверждённые методологические исправления. Контроль владельца — quality gate, а не замена автономного анализа. Не оптимизировать под похвалу; измерять прогресс по качеству evidence integration, калибровке прогнозов, воспроизводимости и уменьшению повторяющихся ошибок.

### Статус портфеля
Шестипозиционное предложение 1.5% × 6 отклонено и не является принятой allocation. Методологический коммит не меняет последнее owner-accepted рабочее состояние: SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%; прочие акции и новые фьючерсы 0%.


## Governance correction — 2026-12-16: source hierarchy, risk and audit discipline

The owner approved the meta-audit fixes with the following explicit boundaries. The canonical rules are in `PORTFOLIO_AGENT_GOVERNANCE.md`.

- Research Agent is primary for research scope, frozen hypotheses and methodological verdicts; ready Quant Tools are primary for actual computed signals; Portfolio Agent is the downstream interpreter. PM does not rewrite tool code/signals to fit its own preferred interpretation.
- Daily work is a three-part control (quant refresh, information background, portfolio composition). Full PM cycle is conditional on substantive change, with quant-output change as the primary trigger. No full cycle for unchanged daily noise.
- SBMX/SBMM attribution reference mix is permanently 50/50. Original max-benchmark Reward remains the mandate hurdle; exposure, selection and residual attribution are separate diagnostics.
- Risk hierarchy is Empirical, Scenario, Tail bound. Dynamic modeled-MDD policy remains −15% at the extreme negative regime to −30% at the extreme positive regime.
- No separate pristine holdout requirement is imposed by Portfolio Agent unless present in the approved Research Agent design/tool contract. Existing Research Agent/tool labels are provenance, not a new PM gate. No Research Agent or Quant Tool code was modified by this audit.
- Grade/Sure forecasts require a dated horizon/target/benchmark/thesis/falsifier/maturity/outcome contract; Sure is not automatically a probability. Historical narrative remains a qualitative prior, not statistical calibration.
- Shadow portfolios, rank robustness, beta/relative diagnostics, NAV proxy attribution, SPEC-GAP handling and pre-report self-audit are now governed by the canonical document.
- Full external meta-audit cadence: every 12 weeks, with event-driven early review for material architecture or persistent process failures.

This governance correction does not change the accepted allocation: SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, other assets 0%.


## Correction — 2026-12-16: no pre-approved pristine holdout

Earlier entries in this archive used the term `final_lockbox` and described it as though it were an originally specified independent holdout. **That framing was incorrect.** The owner confirms that no separate lockbox/untouched holdout was part of the original research design; the framing was introduced later during assistant-led review and tooling/monitoring changes. The existence of a partition label in a later artifact does not retroactively make it an owner-approved pristine holdout or independent confirmation.

This correction supersedes any earlier interpretation in this learning archive that treated that label as a separate validation standard. Portfolio Agent must use the actual Research Agent design and Quant Tool outputs, without imposing an extra holdout gate or claiming independence from a label. This governance correction does not authorize edits to Research Agent code, Quant Tool code, frozen designs or research journals. Those remain under the Research Agent's authority.


## Owner correction — previous allocation is not an anchor (2026-12-16)

The owner explicitly clarified that the allocation SBER 5% / TATN 5% / YDEX 2.5% / SBMM 87.5%, produced by the previous Portfolio Agent version and accepted at the time, is **not an optimal allocation** and must not anchor future decisions. It is historical evidence of a prior process output only. The first full run under the updated governance was completed on 2026-12-16; its fresh allocation is a PM proposal pending owner approval. Existing holdings remain relevant as portfolio state and transition constraints, not as target weights to preserve. From 2026-12-17, run the lightweight daily control unless a substantive trigger requires a full cycle.

The owner also directed Portfolio Agent to absorb completed quantitative research findings, not merely Research Agent process documentation. The canonical synthesis is `PORTFOLIO_AGENT_QUANT_KNOWLEDGE.md`, built from `docs/research`, `llm_memory/research_agent`, and `docs/research/global_macro_trading/reports/eda` plus completed experiment reports. It includes supported, limited, killed and descriptive findings, with scope and limitations. It does not override the Research Agent's current state or current tool outputs.


## Первый полный PM baseline по новым правилам — 2026-12-16

Owner correction: вчера 15.12, сегодня 16.12 — первая полная сборка по новой методологии; быстрый Daily Run начинается 17.12. Предыдущий план 17/18 декабря отменён.

Owner-reported daily result 16.12: portfolio +0.13%, SBMM +0.03%, SBMX +0.49%. Mandate Reward = −0.36 pp. Fixed 50/50 mix = +0.26%; mix-relative = −0.13 pp. Exact attribution unavailable. Previous daily rewards: 14.12 −0.78 pp; 15.12 −0.03 pp. Repeated short sample lag is a diagnostic only, not a reason to raise risk.

Fresh quant snapshot 16.12 HEALTHY. RS top: FESH, TATN, SIBN, CNRU, DOMRF, FLOT, LKOH, POSI, HEAD, SBER. Ridge top: TATN, SBER, SIBN, YDEX, LKOH, POSI, NVTK, ROSN, MOEX, DOMRF. Union 14. Model output changes materially from 15.12; full cycle triggered. Historical OOS monitor's last bar remains 11.11.2026, so current fit health and historical evidence freshness are distinct.

Market read: Russia remains negative under 14% key rate, October inflation 6.87%, December analyst survey 2026 CPI 7.4% / GDP 0.7%, 2027 CPI 5.2% / GDP 1.1%, upcoming CBR decision 18.12. MOEX's 15.12 close was a three-month low with weak breadth; 16.12 rebound is not a confirmed regime shift. Oil rebounded from four-month lows but supply surplus/demand concerns remain.

PM Grades (subjective, not calibrated probabilities): Russia long −0.58/Sure .76, short −0.48/.72; Global long −0.25/.58, short −0.38/.65. Ticker Grades and synthesis are recorded in CURRENT_STATE.

Fresh target proposal, not owner-approved: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92%, all other cash equities/SBLB 0%, new futures 0%. No BUY/ADD; reduce equity concentration in adverse local regime. Dynamic modeled-MDD target −18%, a judgmental budget objective and not certified actual MDD. SIBN futures were closed long before 2026-12-16, per owner correction; no current futures exposure.

Learning:
1. Quant health does not erase stale historical OOS evidence.
2. Strong relative ranks do not imply positive absolute expected returns in a negative local regime.
3. High rank in a commodity name must be discounted for common oil exposure already present in the portfolio.
4. Good reported operating growth is not enough for BUY/ADD without valuation and marginal-risk evidence.
5. Daily benchmark lag is monitored, not optimized away by increasing risk.
6. Allocation weights are a fresh risk-budget judgement, not a mapping from ranks or prior holdings.


## Методологическая перекалибровка оценочного языка — 2026-12-17

### Вывод аудита
В нескольких циклах Portfolio Agent использовал числовые Long/Short Grade и Sure в диапазонах [−1,+1] и [0,1]. Эти числа не были получены из обученной/калиброванной модели, статистической выборки или формализованного отображения исходных факторов. Формулировки «не calibrated probability» не устраняли проблему: сами числа создавали впечатление измерения, которого фактически не было. Это ложная точность и дефект представления качественного суждения.

### Повторный проход по истории
- В записях 14–16 декабря числовые оценки сопровождались реальными основаниями: ставка и инфляция РФ, слабость/отскоки MOEX, сырьевые риски, данные компаний, quant ranks и общие факторы. Содержательная аргументация полезна; числовая упаковка не добавляла доказательности.
- Оценка России 14 декабря разделяла негативный длинный фон и краткий контртрендовый отскок. Движение 15–16 декабря включало дальнейшую слабость и внутридневное восстановление. Это не позволяет объявить краткий прогноз «верным» или «ошибочным»: горизонт 1–4 недели ещё не созрел, а отдельные дневные движения не являются target outcome.
- Глобальные оценки в тех же записях были качественными интерпретациями неоднозначной картины, но не имели заранее определённого числового outcome, пригодного для проверки калибровки.
- Старые per-ticker оценки смешивали горизонт, относительную привлекательность, фундаментальное качество и краткосрочный риск. Их нельзя корректно пересчитать в новый словарь по одному только знаку/величине Grade. Новый baseline составлен заново по записанным фактам и рискам; он не объявляется задним числом результатом прежней шкалы.
- Три дневных Reward наблюдения 14–16 декабря показывают отставание портфеля от mandate hurdle. Это факт результата портфеля, но не outcome для словесной оценки режима или отдельного тикера и не доказательство точности/неточности прежних Grade/Sure.

### Активное правило с 2026-12-17
Использовать ровно три поля: **текущее состояние**, **ожидание состояния на коротком горизонте**, **ожидание состояния на длинном горизонте**. Словарь и горизонты закреплены в PORTFOLIO_AGENT_GOVERNANCE.md. Короткий горизонт — 1–4 недели; длинный — 3–6 месяцев. Не добавлять отдельную уверенность, score, проценты или альтернативную числовую шкалу. История датированных оценок показывает динамику; исходные записи не переписываются.

Для будущей качественной калибровки: фиксировать оценку до исхода; по maturity сравнивать ожидаемое и фактическое состояние на том же горизонте; отдельно разбирать причинные механизмы, контрпримеры и пропущенные факты. Не считать попадание в широкую категорию доказательством прогнозного мастерства и не делать статистических заявлений без достаточной однородной выборки.

Это корректировка только оценочного языка и его исторического контроля. Она не меняет quant-gate, compilation, risk budget, динамический MDD, BUY/ADD/HOLD/SELL правила или owner-approved allocation.


## Daily PM cycle — 2026-12-17 (fresh quant trigger)

### Quant update
- Signal/data date 2026-12-17; generated 18:10:14 UTC; current RS/Ridge status HEALTHY.
- PIT TOP50 50/50 valid adjusted-close; 49 complete candidates.
- RS TOP10: SIBN, FESH, TATN, CNRU, FLOT, DOMRF, POSI, LKOH, HEAD, SBER.
- Ridge H20 TOP10: TATN, SIBN, LKOH, SBER, YDEX, ROSN, MOEX, NVTK, POSI, PHOR.
- Union expanded 14→15 with PHOR. SIBN moved to RS #1/Ridge #2; TATN retained Ridge #1. Ridge model version a7325d150cda; last matured endpoint 2026-12-16.
- Historical OOS remains HEALTHY/COMPLETE, 2,434 paired dates, latest bar 2026-11-11 (36 calendar days old). This is historical selector evidence, not fresh absolute-return confirmation.

### Market and fundamental evidence
- Rosstat November CPI accelerated to 7.29% y/y from 6.87% in October; November monthly CPI +0.81%. CBR meeting 18.12 consensus overwhelmingly expects 14% hold, but hawkish communication risk remains.
- Brent rose above $88 intraday on 17.12 amid tanker attacks and supply-disruption concerns. Short-term support for oil producers is offset by weak demand and 2027 supply-surplus expectations.
- SIBN 9M26 EBITDA increased materially, but tax reductions were a major contributor and construction financing repayments left RUB 63bn cash after construction financing; strong relative ranks do not erase cash-conversion/debt risks.
- PHOR is a new Ridge-only candidate. Net debt around RUB 359bn / 2.61x EBITDA, weaker operating cash flow and 2027 fertilizer-price headwinds limit the investment case despite supply-disruption upside risk.
- SBER 10M26 net profit +17.6% y/y, ROE 22.9%, cost of risk 1.4%; strong operating results coexist with high-rate and capital/credit-cycle risks.
- YDEX 9M26 revenue +16%, adjusted EBITDA +30%, adjusted net profit +46%; 2026 guidance visibility was previously affected by data-centre attacks and capex remains material.

### Portfolio result and decision
- Public quote-based proxy for 17.12: SBER −0.19% (source discrepancy), TATN +1.47%, YDEX +0.11%, SBMM +0.03%. Applying working weights gives roughly +0.05% to +0.06% price-return proxy before distributions/costs.
- SBMX quotes clustered around +0.14% to +0.18%; mandate Reward proxy approximately −0.08 to −0.13 pp. Exact Reward remains unfinalized pending matched official closes/total-return series and actual portfolio return.
- No false cumulative compounding. The three owner-reported exact Rewards for 14–16 Dec remain −0.78, −0.03 and −0.36 pp. The 17 Dec proxy is not a verified fourth exact observation.
- Full PM cycle triggered by material quant change and union expansion. All 15 candidates reviewed. No BUY/ADD/REDUCE/SELL justified after compilation; maintain owner-approved SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, no futures.
- Dynamic modeled-MDD target remains −18% as a working risk-budget point in a materially adverse but not absolute-negative regime. Empirical portfolio MDD remains unverified without a complete NAV/flows/fees ledger.

### Learning / process note
Relative-selector rank changes are not absolute directional forecasts. PHOR's admission to the quant union is eligibility for compilation, not a buy signal. SIBN's jump to the top of both selectors does not justify an automatic oil-sector addition. The high-cash allocation continues to trade lower participation for downside optionality; benchmark lag alone is not sufficient evidence to increase risk.


## Independent audit and exact daily outcome — 2026-12-17

Owner supplied exact daily result, superseding the earlier public-quote proxy in the 17.12 daily cycle record:
- Portfolio -0.04%; SBMM +0.03%; SBMX -1.28%.
- Mandate hurdle max(SBMM, SBMX) = +0.03%; exact Reward = -0.07 pp.
- Relative to SBMX the portfolio outperformed by +1.24 pp.
- Fixed 50/50 attribution mix returned -0.625%; portfolio outperformed the mix by +0.585 pp.
This is a clear downside-protection win versus SBMX, but not a mandate win because SBMM was positive. The old 17.12 public quote proxy is superseded and must not be used as the exact result.

### Qwen audit: accepted corrections, rejected inferences, and follow-up tests

**Accepted factual correction — SIBN.** SIBN is Gazprom Neft, not Surgutneftegas. Prior issuer misidentification is a PM factual error. Oil-factor overlap with TATN is a hypothesis worth testing, not something established solely by both being in oil & gas.

**Accepted factor-classification correction — NVTK.** Novatek is primarily a gas/LNG business and should not have been mechanically grouped with oil producers. Reclassify it as a distinct gas/LNG/export-energy factor. However, calling it a diversifier is premature: LNG contract formulas, global energy prices, sanctions, export infrastructure and geopolitical shocks can create shared risk. Need rolling return correlations, factor attribution and stress scenarios. NVTK's Ridge #8 eligibility and moderately positive verbal horizons warrant deeper compilation, not automatic BUY/ADD.

**Corrected rank fact — TATN.** On the 17.12 snapshot TATN is RS #3 / Ridge #1, not #1/#1. SIBN is RS #1 / Ridge #2. Both signals are strong relative evidence; they do not mechanically decide which holding or candidate has the better marginal portfolio contribution.

**Rejected interpretation — “44% of risk budget used.”** The arithmetic 8/18 ≈ 44% is not a valid risk-budget utilization metric. -8% is the simple NAV tail bound if the entire current 8% equity sleeve is wiped out; -18% is the dynamic modeled-MDD objective. They are different measures. No unused capacity can be inferred from their ratio. The dynamic MDD target is not a loss allowance that must be spent.

**Open challenge — potential overconservatism.** The 8% equity sleeve may be suboptimal, but HEALTHY quant status, relative ranks and a few benchmark observations do not prove that. Evaluate counterfactual equity sleeves at 8%, 10%, 12% and 15% using matched expected-return assumptions, current covariance and common-factor exposures, empirical/scenario drawdowns, liquidity and stress losses. The comparison must assess both mandate Reward and downside risk. No target increase is approved until the analysis supports it.

**Futures are not risk-free capacity outside the cash sleeve.** They introduce leverage, gross exposure, margin/liquidation, gap, basis, roll and liquidity risks. SIBN futures remain closed and current futures exposure is zero. LKOH/ROSN/SIBN futures may be researched only under a dedicated derivative signal, contract/basis review, sizing and portfolio-risk framework. Cash-equity selector ranks alone are not derivative trade signals.

**De-anchoring test retained.** A reduction in holdings on 16.12 followed by HOLD on 17.12 does not by itself disprove anchoring. For the next substantive comparison, ask counterfactually: if the portfolio were cash today, would each current holding be initiated at its current weight? Compare that answer with NVTK, SIBN, LKOH, ROSN and the full eligible union on marginal expected return, valuation and risk contribution. This is a diagnostic, not a command to replace holdings.

### Learning from the exact 14–17 December Reward sequence

Owner-reported exact daily Rewards: 14.12 -0.78 pp; 15.12 -0.03 pp; 16.12 -0.36 pp; 17.12 -0.07 pp. The 17.12 outcome materially changes the interpretation of that session: portfolio strongly beat SBMX on a down day, but still missed the max(SBMX, SBMM) hurdle because SBMM was positive. Four observations are too few to establish structural underperformance or forecast skill. Do not sum daily Reward gaps and label the sum cumulative total return; cumulative returns require compounding matched portfolio and benchmark series with flows treated consistently.

**Disposition:** no allocation change follows from this audit. Working allocation remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other cash equities/SBLB 0%, futures 0%. Next research priorities: correct NVTK factor treatment, marginal candidate-vs-holding comparison, counterfactual sleeve sizing, and a properly specified derivatives framework if futures are to be reconsidered.


## Owner-confirmed executed allocation — HOLD, 2026-12-17

После независимого аудита Qwen PM не выносит изменений на согласование: **HOLD без изменений**. Владелец подтвердил, что сегодня портфель не трогает. Allocation повторно зафиксирована как фактически исполненная на 17.12.2026: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, прочие cash equities/SBLB 0%, futures 0%. Новых сделок и новых futures позиций нет.

Причина HOLD: найденные ошибки и пробелы требуют исправления исследовательской логики, но пока не дают количественно обоснованного основания менять портфель. NVTK нужно оценивать как отдельный gas/LNG/export-energy фактор; размер equity sleeve сравнить на вариантах 8/10/12/15%; проверить de-anchoring текущих позиций; разработать отдельную систему derivative signals и risk controls до рассмотрения фьючерсов. Ни одна из этих задач не является автоматическим разрешением на увеличение риска или замену бумаг.

Это owner-confirmed фактическое состояние, не proposal и не pending execution.


## Governance learning — derivatives as proposals under unified Portfolio PM control (2026-12-21)

The owner-approved architecture separates **signal generation** from **capital allocation** without splitting ownership of portfolio risk.

A dedicated speculative entity is restricted to derivatives research and recommendations. Its short-horizon mandate and performance evaluation are separate from the Portfolio Agent's spot-investment mandate. However, the derivative recommendation is not self-authorizing: Portfolio Agent must evaluate it against the current spot book and the entire portfolio, then make the sole approval/sizing decision and produce the consolidated spot + derivatives + cash allocation.

Key learning: operational separation of agents must not become economic separation of risk. Derivatives remain exposures of the same capital pool and must be included in gross/net exposure, factor concentration, leverage, margin/liquidation, liquidity, gap, basis, roll and stress analysis. A standalone speculative P&L cannot override whole-portfolio constraints or justify autonomous risk expansion.

This clarification does not change the Portfolio Agent's version, reasoning, investment methodology, benchmark mandate, dynamic MDD framework or current holdings. It creates no current derivatives position and grants no execution authority to the speculative entity. Incomplete derivative trade proposals are not approvable.

 
## Full PM cycle — 2026-12-21 signal date / 2026-12-22 decision

Owner-reported daily returns: portfolio -0.05%, SBMM +0.04%, SBMX -1.86%. Mandate Reward = -0.09 pp; relative to SBMX +1.81 pp; fixed 50/50 benchmark mix return -0.91%, so mix-relative result +0.86 pp. This is another observation of strong downside protection versus equities but a miss versus the stricter max(SBMX, SBMM) hurdle. Exact owner-reported Reward observations now available for 14, 15, 16, 17 and 21 December are all negative (-0.78, -0.03, -0.36, -0.07, -0.09 pp). This remains a short, incomplete sample; do not sum daily Reward gaps or infer cumulative return.

The CBR's 18 December decision to hold 14% was materially hawkish despite matching the expected rate level: underlying inflation remained elevated, the annualized Oct-Nov price pace accelerated, pro-inflationary risks became dominant, and the regulator explicitly retained the option of rate hikes. The 21 December equity and OFZ repricing confirms that the event mattered for local risk pricing. The local regime is therefore more adverse than the 17 December assessment. The dynamic modeled-MDD working point is tightened from -18% to -16.5%, still not the absolute-negative floor and not a measured/guaranteed drawdown.

The 21 December RS/Ridge snapshot is HEALTHY and fresh to signal date 21.12, but the union changed from 15 to 13. Current RS leaders include SIBN/TATN/LKOH; Ridge leaders include TATN/LKOH/ROSN, with NVTK and GAZP Ridge-only. YDEX is no longer in the union. Rank remains relative evidence, not an absolute forecast or allocation. Existing YDEX is not automatically sold, but no ADD is permitted without a current quant signal. All 13 current candidates were reviewed; no candidate passed valuation, marginal expected-return and whole-portfolio risk compilation. Existing SBER/TATN/YDEX holdings remain HOLD.

The H6 shared-state M1 output produced 0 Holm rejections among 80 available joint tests in the fixed 140-hypothesis family. Its 70/200 local stability passes are diagnostic only; no confirmatory state-conditioned alpha or survival verdict is established. Do not use H6 M1 to override the portfolio risk regime or allocate capital.

Futures Psycho's corrected H-FP-001 result has limited statistically significant rank association at H2-H5, but the economic TOP3-vs-universe gate fails at every horizon even before costs. The result is spot-proxy only, not a futures backtest; final status NO TRADES. No derivative recommendation was submitted for Portfolio PM approval and derivatives exposure remains zero. Operational separation of agents does not separate economic portfolio risk.

Data provenance correction: the RS/Ridge signal snapshot and H-FP-001 result are present in Git with 21 December data/generation timestamps. The separate working Global Macro refresh entrypoint is committed, but the state record says its end-to-end refresh and full test suite have not been run; generated working refresh artifacts are not in Git. Do not label that separate pipeline runtime-verified.

**Decision:** HOLD. Keep SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot 0%, derivatives 0%. No BUY/ADD/REDUCE/SELL and no futures approval. The portfolio's defensive stance is retained because the local regime worsened and no candidate cleared the full investment/valuation/risk gate.

## Cumulative learning — 2026-12-22 full PM cycle

1. **Daily selector health is not evidence of fresh absolute alpha.** The 22.12 RS/Ridge report is HEALTHY and the historical OOS package COMPLETE, but the latest historical OOS bar is still 11.11 (41 days old). Trailing 63/126 Ridge lifts are negative in absolute terms, even though Ridge is less negative than RS; only the 252-date Ridge lift is positive. Preserve the tool's status while reducing confidence in a claim of recent absolute selector strength.
2. **Cross-sectional rank movement is not a trade trigger.** SBER improved to Ridge #3 and TATN remains #2/#1; this permits consideration under the quant-only purchase gate but does not compel ADD. Valuation, factor exposure, regime and marginal portfolio utility remain mandatory.
3. **Energy rank concentration is not diversification.** SIBN, TATN, LKOH and ROSN cluster around export oil/fiscal/sanctions risk. A Brent spike from geopolitical supply concerns may improve near-term price realization but is not a stable independent alpha source; EU maritime/port/insurance measures raise structural friction.
4. **Selector exit is not automatic thesis failure.** YDEX left RS/Ridge TOP10 but retained strong 9M growth, net cash and a restored FY26 EBITDA outlook. Keep as a holding-control case; no ADD without signal, but no forced SELL without a thesis break.
5. **Relative strength should be compiled with rate sensitivity.** CNRU/DOMRF are high-rate-sensitive; SBER may benefit from net interest income but rising provisioning and cost of risk are counterweights; POSI's growth duration is exposed to high rates.
6. **Regime stability requires more than one quiet session.** A near-flat local index day after a sharp decline is not enough to relax dynamic MDD allowance. Retain -16.5% pending sustained evidence of disinflation/easing and broader market recovery.
7. **Research failures constrain overlays.** Futures Psycho H-FP-001 remains NO TRADES; HMM-A/B failed their frozen shared-state criteria. Neither can be used to increase risk or authorize derivatives.
8. **Process limitation:** daily Reward was not calculated because matched portfolio/SBMM/SBMX returns were unavailable. Do not infer it from index or holdings prices.

**Disposition:** independently derived allocation remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; no other spot or derivatives. HOLD.
