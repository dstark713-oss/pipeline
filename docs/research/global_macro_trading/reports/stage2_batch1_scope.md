# Stage 2 — Batch 1: global rates and cross-market volatility state

**Дата:** 2026-12-15  
**Статус:** scope approved; frozen experimental specifications require the data/availability gate below before implementation.  
**Parent:** [stage2_hypothesis_pool.md](stage2_hypothesis_pool.md)

## Цель батча

Проверить два разных вида контекстной информации для Global Macro Tool:

1. Изменения краткосрочных US rates как возможный контекст будущей доходности NASDAQ, S&P 500 и BTC.
2. Волатильностное состояние внешнего рынка как возможный дополнительный предиктор будущего риска другого инструмента.

Это две отдельные гипотезы, отдельные targets, baselines, метрики и отчёты. Не объединять их в одну модель.

## B1-A — US nominal yield markers (US13W / US5Y / US10Y) → NASDAQ / S&P 500 / BTC

### Экономический механизм

Изменение краткосрочной стоимости денег и ожиданий денежной политики может менять дисконтирование, условия финансирования и склонность к риску. Чувствительность может различаться у NASDAQ, широкого S&P 500 и BTC.

### Доступный ряд и ограничение интерпретации

В decision-panel builder предусмотрены три yield series: US13W, US5Y и US10Y. До реализации проверить фактическое наличие каждого ряда в processed dataset/decision panel, историю, пропуски, единицы, timestamp, публикационную доступность и PIT freshness.

Это номинальные доходности разных участков кривой, не real yields, breakeven inflation или прямые измерения ожиданий ФРС. В первый проход включить все три только если они проходят data gate; если отдельный ряд не проходит gate, не подменять его другим молча. Зафиксировать точный доступный subset до просмотра OOS.

### Предварительная постановка

- Targets: forward cumulative log return для NASDAQ100, SP500 и BTC.
- Горизонты: H5 и H20; H5 primary, H20 secondary.
- Rate features: изменения US13W, US5Y и US10Y в basis points на заранее фиксированном доступном окне; точное окно и допустимый subset фиксируются после подтверждения частоты и coverage рядов, до просмотра OOS.
- Baseline: own-history-only модель для каждого target.
- Extended model: тот же baseline плюс rate-change features из точного eligible subset среди US13W, US5Y и US10Y, зафиксированного после data gate. Не сводить набор к US13W без отдельного обоснования и не подменять недоступный ряд молча.
- Не включать в первый проход другие ставки, VIX, DXY или дополнительные макро-ряды.
- Основной вопрос — paired incremental OOS improvement расширенной модели против own-history baseline на совпадающих датах. Статистическая ассоциация/коэффициент сами по себе не являются прохождением.

### EXPECTED_TOOL_CONTRIBUTION

PIT state/feature для Selector, способный изменить условную оценку ожидаемой доходности и надёжности сигналов NASDAQ, S&P 500 и BTC. Выход — контекстный, не самостоятельный сигнал покупки/продажи.

### Falsification

KILLED, если rate feature не даёт положительного incremental OOS improvement против own-history baseline по заранее выбранной primary metric/family, эффект неустойчив во времени или зависит от недопустимой синхронизации/availability. До реализации необходимо определить primary metric, минимально практически значимый эффект и bootstrap/inference family.

## B1-B — cross-market volatility-state transmission

### Экономический механизм

Глобальные потоки риска могут менять не только направление доходностей, но и масштаб последующих колебаний других активов. Это отдельный объект от C1, где проверялась добавочная информация для доходностей IMOEX/RGBI в линейной спецификации.

### Предварительно ограниченный набор отношений

- NASDAQ100 → BTC;
- NASDAQ100 → ETH;
- BTC → ETH.

Это три заранее заданных направленных канала. Не расширять список после просмотра результатов и не добавлять автоматический перебор всех пар.

### Target и базовая модель

- Target: future cumulative daily close-to-close variance proxy на H5 и H20, по той же концепции RV_future_H, что использовалась в H3-B.
- Дополнительно: бинарный future volatility-state target по концепции H3-A (будущая RV выше сопоставимого past RV). Классификационная и количественная задачи анализируются отдельно.
- Baseline: собственная история целевого инструмента, с использованием замороженных H3-подходов как исходной точки: EWMA(0.94) для количественной RV и Logistic Regression для бинарного state.
- Extended: тот же baseline плюс заранее определённые PIT volatility features источника (не доходностные признаки и не будущая информация).
- Primary comparison: own-history-only vs own-history-plus-source volatility features на matched OOS dates.
- H5/H20 и три отношения образуют confirmatory family, размер которой фиксируется в frozen design до запуска. Не выбирать лучший горизонт или пару после результата.

### EXPECTED_TOOL_CONTRIBUTION

Risk/state output для Selector: оценка будущего масштаба риска целевого актива, способная изменить доверие к направленным alpha-прогнозам и/или вызвать abstention. Risk output не превращается в дополнительный bullish/bearish голос.

### Falsification

KILLED, если внешний volatility block не улучшает OOS loss/skill относительно own-history baseline по заранее зарегистрированным критериям, если эффект нестабилен между временными блоками или исчезает при корректном matched-date/purge design.

## Запуск узкого data gate

Из корня репозитория:

    python -m unittest scripts.global_macro_research.tests.test_stage2_batch1_data_gate -v
    python -m scripts.global_macro_research.stage2_batch1_data_gate

Скрипт читает обе SQLite базы в read-only режиме. Широкий аудит покрытия/качества исходных наблюдений повторно не выполняется: он закрыт на Stage 0. Gate проверяет только lineage metadata, нужные поля decision panel, matched dates для US13W/US5Y/US10Y × NASDAQ100/S&P500/BTC на H5/H20 и наличие полей для B1-B. Для B1-A выводятся диагностические age cohorts 1/3/7/14 дней без выбора порога свежести. Для B1-B проверяется наличие явных source-volatility features и future-variance targets; если их нет, это фиксируется как блокер отдельного расширения panel. Отчёт сохраняется в docs/research/global_macro_trading/reports/stage2_batch1_data_gate.md. Базы не меняются.

## Узкий data gate до реализации

Stage 0 уже закрыл общий аудит качества, покрытия, timestamp/continuity и исходных наблюдений. Не повторять эти проверки на Stage 2. Для Batch 1 остаются только:

1. Сверить lineage metadata processed DB и decision panel.
2. Проверить наличие специфических decision-panel полей для rate features и H5/H20 return targets.
3. Посчитать matched decision dates для B1-A по каждому rate marker, target и горизонту; вывести возрастные когорты 1/3/7/14 дней как диагностику, не выбирая порог свежести.
4. Проверить, существуют ли в canonical panel явные source-volatility features и future-variance targets для B1-B. Если нет, отдельно спроектировать минимальное расширение panel.

## Что должно быть зафиксировано в frozen design после data gate

- точные feature definitions и окна;
- точные targets и horizons;
- модель и baseline для каждой задачи;
- expanding walk-forward geometry, train minimum и purge;
- primary metrics, MDE/practical threshold и inference/bootstrap;
- confirmatory family и Holm correction;
- coverage/stability criteria;
- все исключения и expected output schema.

До утверждения этих пунктов не реализовывать модельный/экспериментальный код. После утверждения — отдельные scripts/tests/reports; результаты локального запуска фиксируются пользователем, ассистент проверяет committed artifacts и не заявляет о локальном запуске самостоятельно.


## Data availability gate — reviewed (2026-12-15)

Report: [stage2_batch1_data_gate.md](stage2_batch1_data_gate.md).

- The earlier broad inventory is superseded by the focused gate implementation. Regenerate `stage2_batch1_data_gate.md` before using any counts for Batch 1 decisions.
- The focused gate computes matched decision-date availability for B1-A under descriptive age caps; these are not matched OOS sample sizes and do not select a freshness rule.
- B1-B is currently blocked because the canonical decision-panel schema exposes no explicit source-volatility feature columns or future-variance target columns. A minimal panel extension must be designed and tested.
- No hypothesis verdict is assigned by this availability gate. B1-A/B1-B experiment specifications are not yet frozen.
