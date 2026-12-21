# Cumulative Learning — Futures Psycho

## Метод

Этот документ накапливает только полезные, переносимые уроки. Отдельные дневные записи не создаются. Исходные решения и прогнозы остаются неизменными; корректировки reasoning добавляются отдельными датированными записями.

Ежедневно разделять:
- результат сделки;
- качество исходного тезиса;
- качество оценки режима;
- качество тайминга;
- качество сайзинга;
- качество исполнения;
- случайность и внешние факторы.

Не считать PnL единственной оценкой агента. Отдельно анализировать доходность относительно просадки, Profit Factor, хвостовые потери, длительность просадок, качество abstention и вклад в общий портфель. PnL/DD не является Profit Factor; точная функция reward остаётся открытой исследовательской задачей и должна быть откалибрована отдельно. Не оптимизировать reward по одному показателю.

## Долгосрочное обучение

1. Сохранять исходные сценарии и ожидаемые механизмы до наступления результата.
2. Проверять прогноз только на заявленном горизонте.
3. Не обновлять причинный prior после единичного события.
4. Собирать повторяющиеся случаи, контрпримеры и условия смены режима.
5. Отделять ошибку данных от ошибки reasoning.
6. Не менять торговые правила без отдельной регистрации и согласования.
7. Включать в оценку правильные решения не входить в рынок.
8. Отдельно учитывать риск и результат портфеля, а не только отдельной сделки.

## Первичная фиксация — 2026-12-21

- Текущая исследовательская база сильнее в описании и ранжировании относительных свойств, чем в устойчивом абсолютном прогнозе направления.
- Волатильность и её кластеризация лучше подтверждены как структура, чем как источник направленного преимущества.
- Общие межрыночные причинные истории часто не проходили заранее заданные проверки; нужен конкретный механизм, а не правдоподобный рассказ.
- Нельзя переносить H20/H5 исследовательский результат на календарный горизонт 1–5 дней без отдельного дизайна.
- Нельзя переносить spot-селектор на фьючерсный LONG-сигнал.
- Новостной фон 21 декабря смешанный: локальная инфляционная жёсткость, нефтяная геополитическая премия, глобальный risk appetite и высокие доходности сосуществуют.
- Праздничная ликвидность повышает вероятность шума и гэпов; отсутствие сделки может быть лучше попытки интерпретировать каждое движение.
- Модели сложнее boosting запрещены; это не повод считать boosting автоматически полезным.
- Reasoning первичен; quantitative layer должен проверять конкретную гипотезу, а не генерировать видимость научности.

## Reward — открытый вопрос

Предложение владельца: учитывать PnL относительно drawdown, а не абсолютный PnL как единственную награду. Это разумнее простого PnL, но отношение PnL/DD нестабильно при малом или нулевом DD, чувствительно к горизонту и может стимулировать искусственно малый риск. Нужно отдельно рассмотреть:
- return / realized drawdown;
- Calmar-like measure на сопоставимом окне;
- Profit Factor;
- tail loss and gap risk;
- capital utilization;
- portfolio contribution;
- abstention value.

Profit Factor определяется как gross profit / gross loss и не равен PnL/DD. Финальная reward-функция не утверждена. До калибровки не использовать один показатель как единственную цель.


## Первая автономная сессия — 2026-12-21

Первое решение — abstention. Причины:
- Новостной фон смешанный и не даёт подтверждённого общего LONG-режима.
- Российская денежная политика остаётся жёсткой, а инфляционные риски не сняты.
- Рост Brent связан с геополитической премией в логистике, но структурный риск избытка предложения сохраняется.
- Глобальные акции растут на фоне высоких доходностей и ожиданий инфляционной статистики; праздничная ликвидность ухудшает качество краткосрочных сигналов.
- Нет проверенных текущих цен и контрактных спецификаций, поэтому нельзя сформировать корректные уровни входа, стопа, размера и плеча.
- Последний портфельный snapshot устарел на пять дней; его нельзя считать актуальным для sizing.

Коррекция reasoning: новостная поддержка актива не равна торговому входу. Для 1–5-дневного LONG нужны подтверждение ценовой структуры, конкретный катализатор, условия invalidation, пригодный контракт и совместимость с портфелем. Отказ от сделки при отсутствии этих условий является полноценным результатом, а не пропущенной обязанностью торговать.

Результат сделки и PnL отсутствуют; эту сессию нельзя считать проверкой торговой эффективности.

## Calibration correction — 2026-12-21

The first session was under-specified for actual trading and is retained only as a draft historical record. A qualitative macro narrative and a decision to abstain are not enough to claim a complete trading process. Future recommendations must connect reasoning to an explicit quantitative concept and distinguish evidence from interpretation.

Key operating lessons:
- Regime labels must be concise and directional: негатив / умеренный негатив / умеренный позитив / позитив; if direction is not defensible, state no directional regime or insufficient data.
- News, regime interpretation and quantitative evidence are separate layers. A news headline is not an alpha signal.
- Every actionable idea needs a quantitatively grounded entry condition that can be checked during the owner's single evening Moscow-time window, and an invalidation condition where possible. Generic chart triggers and invented thresholds are prohibited.
- A missed evening trigger means no trade. No chasing and no dependence on continuous monitoring.
- Existing RS findings justify a baseline transfer test, not an assumption that RS predicts absolute LONG returns on FORTS over 1–5 days.
- Dual Momentum is the first proposed candidate: relative selection plus an absolute-momentum gate. Its parameters and test family must be frozen before testing.
- If Dual Momentum is supported but risk is unacceptable, investigate a separately registered risk overlay. Do not presume that an overlay improves the strategy.
- Sizing belongs to the whole portfolio: account for spot holdings, derivatives, margin/liquidity, gap risk and shared factors. A smaller discretionary size is not a substitute for a defined risk calculation.
- A no-position outcome is valid when no quantitatively grounded setup passes the evening gate.

No new quantitative evidence was generated by this calibration. No FORTS strategy is currently supported.

## Owner clarification and model design — 2026-12-21

The first RS design is one combined FORTS universe, not separate asset-class competitions and not a stock-only ranking. All eligible underlying tickers compete for three slots. This keeps the initial hypothesis simple and tests whether cross-asset relative strength can rank tradable futures directly.

RS is not an absolute LONG predictor. It ranks relative winners; an absolute LONG filter is a separate later layer. The two-stage architecture (first select a strong basket/index, then select top stocks) is also a separate hypothesis, not part of the baseline.

The first candidate is a 20-session roll-adjusted futures total-return rank, top three, with H1–H5 evaluated as a pre-registered family. Statistical evaluation prioritizes cross-sectional Spearman Rank IC and top-three net excess return versus the full-universe equal-weight reference. Portfolio evaluation prioritizes net Sharpe and net Calmar; CAGR, MDD and volatility are supporting metrics. Both layers must pass; a rank statistic alone is not a deployable portfolio.

IMOEX plus its constituent single stocks, and correlated assets such as BTC/ETH, may create overlapping risk. The initial universe should not silently filter those relationships away; the portfolio layer must expose concentration and common-factor risk.

The owner's one-hour decision window begins on the message "Го", not at a fixed clock time. The 2026-12-16 portfolio snapshot was confirmed unchanged as of 2026-12-21: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92%.

