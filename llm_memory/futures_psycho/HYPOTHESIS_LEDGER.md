# Hypothesis Ledger

## Назначение

Реестр всех гипотез, проверок и семейств тестов Futures Psycho. Его задача — не допускать скрытого перебора и постфактум выбора удачного результата.

На дату первичной калибровки подтверждённых фьючерсных торговых гипотез нет. Никакая гипотеза не считается проверенной только потому, что она выглядит экономически правдоподобно.

## Статусы

- PROPOSED — идея записана, дизайн ещё не согласован.
- OWNER_APPROVED — владелец согласовал конкретный дизайн.
- IMPLEMENTED — код/скрипт создан.
- OWNER_RUN — владелец сообщил о запуске.
- REVIEWED — результаты и ограничения проверены.
- SUPPORTED — заранее заданный gate пройден в указанной спецификации.
- KILLED — заранее заданный gate не пройден.
- INSUFFICIENT — данных/мощности недостаточно для вердикта.
- MONITORING — гипотеза не тестируется повторно, наблюдается по заранее указанным условиям.

Статусы не взаимозаменяемы. Commit не доказывает запуск; запуск не доказывает валидность; статистическая поддержка не означает торговую ценность.

## Обязательная карточка гипотезы

Для каждой гипотезы фиксировать до теста:
1. ID и дату регистрации.
2. Наблюдаемый факт и экономический механизм.
3. Объект решения: какой конкретный выбор должен улучшиться.
4. Universe и правила допуска инструментов.
5. Target и точное определение результата.
6. Горизонт 1–5 дней и единицу времени.
7. Decision timestamp и PIT-доступность каждого признака.
8. Baseline, с которым сравнивается гипотеза.
9. Validation / walk-forward / purge / embargo.
10. Primary metric и практический минимальный эффект.
11. Семейство тестов: все варианты инструмента, горизонта, признаков, порогов и моделей, которые могут повлиять на выбор.
12. Inference и correction method.
13. Missingness, continuity, contract roll и execution-cost assumptions.
14. Условия SUPPORTED, KILLED и INSUFFICIENT.
15. Kill conditions и дата maturity.
16. Статус согласования владельца.

## Multiple-testing governance

- Один скрипт в день не отменяет множественное тестирование.
- Нельзя последовательно пробовать варианты до появления положительного p-value, а затем показывать только победителя.
- Все confirmatory варианты и метрики регистрируются как одна заранее заданная family.
- Для confirmatory family метод коррекции фиксируется до просмотра результата; стандартный кандидат — Holm FWER.
- Для exploratory screening можно применять BH FDR, но exploratory результат не становится подтверждающим без отдельной заранее зафиксированной проверки.
- Повторное использование тех же данных после просмотра результатов увеличивает исследовательскую множественность; новый запуск не является независимой репликацией.
- Результаты по разным контрактам/экспирациям, горизонтам и режимам не объединяются без обоснованного estimand.
- Если данных недостаточно, результат INSUFFICIENT, а не «почти поддержан».

## Первичный статус

- Активные зарегистрированные Futures Psycho hypotheses: 0.
- SUPPORTED trading hypotheses: 0.
- KILLED trading hypotheses: 0.
- Quantitative runs performed by Futures Psycho: 0.
- Новые количественные запуски требуют согласования владельца.

## Calibration update — initial research queue (2026-12-21)

The following sequence is recorded as proposed work, not as evidence of profitability and not as authorization to run tests.

### Transfer baseline: existing RS
- **Role:** baseline/transfer-validation task, not a new candidate trading hypothesis.
- **Question:** does the existing relative-strength information retain useful ranking value when mapped to actually tradable FORTS futures and evaluated at the 1–5-day decision horizon?
- **Prior limitation:** existing stock RS and global RS findings were produced on different universes and/or horizons. They do not establish absolute LONG alpha for short-horizon futures.
- **Required controls:** eligible contract mapping, point-in-time universe, realistic roll/expiry treatment, costs and execution assumptions, matched simple baselines, walk-forward/OOS evaluation and explicit separation of relative ranking from absolute direction.
- **Status:** PROPOSED transfer validation. No run authorized or performed.

### Candidate hypothesis H-FP-001: Dual Momentum
- **Role:** first candidate trading hypothesis after the RS baseline is specified.
- **Mechanism:** combine relative momentum (which eligible instrument is stronger) with absolute momentum (whether its own trend/return state supports a LONG rather than merely being less weak than peers).
- **Decision object:** select or abstain from LONG exposure in eligible FORTS contracts over a 1–5-day holding horizon.
- **Status:** PROPOSED. The exact lookbacks, thresholds, target, decision timestamp, universe eligibility, baselines, costs, validation, primary metric, practical effect threshold and multiple-testing family remain to be designed and approved before any run.
- **Important:** do not count parameter variants as independent hypotheses or conceal them. Register the full family before examining results.
- **Conditional next step:** only if the agreed Dual Momentum specification is supported but exhibits unacceptable drawdown/tail risk, propose a separately registered risk-overlay family. No overlay is presumed effective.

The active count must distinguish registered candidate hypotheses from baseline transfer tasks. Current quantitative runs remain 0. No quantitative run is authorized by this entry.

