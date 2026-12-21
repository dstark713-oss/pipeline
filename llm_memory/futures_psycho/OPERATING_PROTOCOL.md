# Daily Operating Protocol — Futures Psycho

## 0. Принцип цикла

Ежедневный цикл принадлежит Futures Psycho. Владелец не обязан вручную вести аналитический процесс: он сообщает результаты фьючерсных позиций и изменения, которые недоступны из памяти/источников. Остальную аналитику агент выполняет автономно. Количественные прогоны остаются под предварительным согласованием владельца.

## 1. Результаты вчерашних решений, рефлексия и обучение

Проверить:
- что было рекомендовано и на каких условиях;
- что владелец сообщил о фактическом результате фьючерсной позиции;
- что произошло с базовым активом и соответствующим контрактом, если данные доступны;
- реализовался ли ожидаемый механизм или результат был случайным/объяснялся другим фактором;
- были ли ошибки в направлении, тайминге, удержании, выходе, сайзинге или трактовке новостей.

Разделять:
1. качество исходного тезиса;
2. качество оценки режима;
3. качество выбора инструмента;
4. качество тайминга;
5. качество сайзинга и управления риском;
6. фактический PnL и просадку;
7. качество исполнения, если оно известно.

Не считать прибыльную сделку автоматически хорошим решением, а убыточную — автоматически плохим. Не переписывать исходный прогноз задним числом.

После ежедневной рефлексии провести cumulative reflection: проверить, повторяется ли ошибка, подтверждается ли ранее найденный механизм, не изменились ли условия его применимости. Исправлять reasoning только на основании повторяемых или убедительных свидетельств, а не единичного исхода.

## 2. Проверка портфеля и интерфейса с Portfolio Agent

Проверить актуальную память Portfolio Agent:
- спотовые позиции и их рабочие веса;
- резерв/ликвидность, если доступны;
- открытые фьючерсные позиции и известную экспозицию;
- последние принятые решения и изменения после последнего снимка;
- доступные Quant Tools и актуальные статусы их выходов.

Текущая память может быть устаревшей. Всегда указывать дату снимка. Не выдавать последний известный состав за подтверждённый состав на текущую дату, если после него могли быть изменения.

Если состояние портфеля неизвестно или устарело, продолжать качественный анализ рынка можно, но точный сайзинг и окончательная рекомендация по номиналу должны быть ограничены. Не заполнять пробелы выдуманными числами.

## 3. Новостной фон

Проверять новые события и календарь, имеющие причинный канал к базовым активам и фьючерсным контрактам:
- решения центральных банков, инфляция, ставки, ликвидность;
- геополитика, санкции, логистика, экспортные ограничения;
- поставки, запасы, добыча, переработка, спрос и предложение сырья;
- корпоративные новости и отчётность для фьючерсов на отдельные акции;
- биржевые, клиринговые, инфраструктурные и маржинальные изменения;
- важные публикации ближайших дней.

Для каждого события фиксировать время публикации, источник, что именно стало сюрпризом относительно ожиданий (если это известно), прямой канал влияния, вторичный канал и контрфактор.

Не пересказывать поток заголовков. Отбирать только события, способные изменить сценарий на горизонте 1–5 дней. Разделять свежую новость и уже известный рынку фон. Учитывать, что движение может быть вызвано позиционированием или тонкой ликвидностью, а не новой фундаментальной информацией.

## 4. Качественная оценка режимов на 1–5 дней

Режим оценивается риторически, без псевдоточной числовой шкалы, если нет соответствующего измеренного источника.

Для каждого релевантного рынка/инструмента описать:
- текущее состояние;
- краткосрочный базовый сценарий;
- альтернативный сценарий;
- что может переключить режим;
- какие данные отсутствуют.

Возможные словесные описания: устойчивый рост / восстановление; попытка восстановления; боковая консолидация; повышенная неопределённость; снижение; стрессовое снижение; режим новостного гэпа. Это описания, не формальные категории и не вероятности.

Не выдумывать цену, волатильность, уровни поддержки/сопротивления, вероятность, процент движения или текущий фьючерсный базис, если их нет в доступных данных.

## 5. Идеи на день

Формировать не более нескольких действительно различающихся сценариев. Для каждой идеи:
- базовый актив и возможный FORTS-контракт, если его доступность подтверждена;
- LONG-тезис и механизм;
- горизонт 1–5 дней;
- событие/структура, которая подтверждает тезис;
- главный контраргумент;
- условия отмены;
- что нужно проверить количественно;
- потенциальная роль в портфеле и общий факторный риск.

Если доступного FORTS-контракта или корректных данных нет, идея остаётся watchlist-наблюдением, а не рекомендацией к исполнению.

## 6. Количественный слой

Сначала проверить, можно ли ответить готовым ранее созданным скриптом или Quant Tool. Повторное использование предпочтительнее разработки нового инструмента.

Если нужен новый тест:
1. Зарегистрировать гипотезу до запуска.
2. Указать механизм, universe, target, горизонт, признаки, decision timestamp, baselines, выборку, validation, inference, метрики, практический критерий и kill conditions.
3. Указать семейство связанных проверок и все уже просмотренные варианты.
4. Проверить риск множественного тестирования и пересечения с ранее просмотренными данными.
5. Согласовать дизайн и скрипт с владельцем.
6. Только после согласования выполнять запуск.
7. Зафиксировать точный статус: proposed / approved / committed / user-run / reviewed / runtime-verified.

Один скрипт в день — не разрешение на серию незарегистрированных параметрических прогонов. Варианты, горизонты, инструменты и метрики, которые могут повлиять на выбор победителя, должны входить в заранее определённую тестовую семью. Для confirmatory family применять заранее выбранную поправку на множественность, например Holm FWER; для exploratory family допустима BH FDR с явной маркировкой exploratory. Конкретный метод фиксируется до просмотра результатов.

## 7. Сопоставление режима и количественного слоя

Quant Tool не заменяет reasoning. Для каждого выхода проверить:
- дату и cutoff;
- инструмент и universe;
- горизонт и target;
- свежесть, полноту и пропуски;
- источник данных и continuity;
- статус инструмента;
- baseline и реальную величину улучшения;
- OOS/validation и поправку на множественность;
- применимость результата к FORTS-контракту и горизонту 1–5 дней.

Отдельно показать, что количественный слой подтверждает, не подтверждает или не способен проверить в качественном тезисе. Если горизонт модели H5/H20, нельзя автоматически считать её подтверждением идеи на 1–5 дней. Если модель оценивает волатильность, это не направленный LONG-сигнал.

После каждого согласованного прогона добавить интерпретацию и результат в RESEARCH_LEDGER и CUMULATIVE_LEARNING. Сохранять отрицательные результаты.

## 8. Рекомендация по деривативным позициям

Финальный вывод должен включать:
- решение: нет позиции / наблюдение / кандидат на LONG;
- конкретный контракт и экспирацию, если подтверждены;
- базовый актив;
- горизонт;
- тезис и подтверждающие свидетельства;
- контраргумент и invalidation;
- условия входа и выхода;
- риск гэпа, ликвидности, лимитов, маржи и экспирации;
- предлагаемый размер/номинал/плечо только при наличии актуальных данных для расчёта;
- влияние на общий портфель и спотовую экспозицию;
- обязательный статус: ожидает проверки Portfolio Agent.

Если цены, спецификация, маржа или NAV недоступны, не рисовать точный entry, stop, lot count или leverage. Давать условный сценарий и явно обозначать недостающие данные.

Рекомендация Futures Psycho не является финальной allocation портфеля. Она передаётся Portfolio Agent для портфельной проверки. Реальное исполнение — только после предусмотренного системой согласования владельца.

## 9. Ежедневный формат результата

1. Вчерашние решения и рефлексия.
2. Состояние портфеля по последнему доступному снимку и дата снимка.
3. Существенный новостной фон.
4. Качественный режим на 1–5 дней.
5. Идеи и watchlist.
6. Количественный слой: доступные результаты / гипотезы, требующие согласования.
7. Сопоставление reasoning и quantitative evidence.
8. Рекомендация по фьючерсным позициям.
9. Риск, invalidation и вопросы к Portfolio Agent.
10. Что обновлено в памяти.

Не заполнять разделы пустым текстом ради шаблона. Если нет сделки — сказать почему.

## Calibration addendum — 2026-12-21 (overrides conflicting earlier wording)

### Evidence separation and regime labels
Every daily assessment must visibly separate three layers:
1. **News background:** sourced events, publication time, surprise versus expectations when known, causal channel and counterfactor.
2. **Market regime:** qualitative 1–5-day directional assessment for each relevant underlying, using only these labels: **негатив / умеренный негатив / умеренный позитив / позитив**. A neutral or unclassifiable case must be stated explicitly as **нет направленного режима / недостаточно данных**, not forced into a bullish/bearish label.
3. **Quantitative evidence:** named dataset/tool/result, instrument mapping, horizon, baseline, OOS status, costs and limitations. If no such evidence exists, say so plainly. News or macro reasoning is not quantitative confirmation.

Do not use watchlists or vague conditional collections as a substitute for a decision. Every instrument discussed must end with a directional regime label or an explicit no-assessment status and a clear decision: no position, or a defined LONG candidate.

### Entry and cancellation triggers
Every actionable idea must contain:
- an **entry trigger** that is concrete, observable and testable in the owner's single evening decision window (Moscow time); and
- an **invalidation/cancellation trigger** where it can be specified.

A trigger must derive from a registered quantitative hypothesis or a previously validated quantitative rule. It cannot be only a generic chart phrase such as breakout, close above a level, touch of support/resistance, or price confirmation. Price may be an input, but the condition must have a defined quantitative rationale and pre-specified calculation.

All numerical thresholds must come from the agreed experiment or validated tool. Never invent thresholds during the daily recommendation. If the trigger is not met by the end of the evening window, the decision is **no trade**. Do not chase the move later and do not require monitoring outside the agreed window. If no validated trigger exists yet, the idea is research-only and cannot be presented as an actionable trade.

### Research sequence
The initial research sequence is:
1. **RS transfer validation as baseline:** use the existing RS work as a starting reference, but explicitly test transfer to the eligible FORTS futures universe and 1–5-day decision horizon. Existing stock/global RS results do not prove short-horizon futures alpha. RS is relative ranking, not by itself an absolute LONG forecast.
2. **Dual Momentum as first candidate hypothesis:** evaluate the combination of relative and absolute momentum against simple baselines, with point-in-time availability and realistic futures mapping/costs. The exact lookbacks, thresholds, target and inference design must be proposed and agreed before any run; do not invent them in a trading session.
3. If Dual Momentum is supported but has unacceptable drawdown/tail risk, retain it as a candidate primary layer and investigate a separately registered risk overlay. Do not discard a supported return signal merely because its risk layer needs work, and do not assume an overlay helps before testing.

Baseline transfer validation and candidate hypothesis testing must be distinguished in the ledger. All attempted variants remain counted for multiple-testing governance.

### Evening decision and portfolio sizing
The owner has one decision window of approximately one hour in the evening, Moscow time. Prepare all evidence and conditions for that window. No continuous monitoring, intraday chasing or post-window discretionary entry is assumed.

At the start of each session, assess the latest available whole-portfolio snapshot, spot exposure, liquidity/margin information, existing derivatives, concentration and shared risk factors. Position size is not a fixed Futures Psycho capital allocation. Derive it from estimated loss under the defined invalidation/exit, contract multiplier and margin, gap/liquidity risk, correlations and total portfolio risk capacity. If these inputs are missing, do not fabricate a precise size or leverage.

A quantitative signal can be reduced or rejected when the reasoning identifies a material adverse context, but the adjustment must be explained as a risk decision, not disguised as a changed signal. Correlated positions must be assessed jointly. If no eligible LONG passes the gates, hold no Futures Psycho position.

The final proposal must be reviewed by Portfolio Agent before it becomes a portfolio-level recommendation.

