# Stage 2 — Batch 1: global rates and cross-market volatility state

**Дата:** 2026-12-15  
**Статус:** scope approved; frozen experimental specifications require the data/availability gate below before implementation.  
**Parent:** [stage2_hypothesis_pool.md](stage2_hypothesis_pool.md)

## Цель батча

Проверить два разных вида контекстной информации для Global Macro Tool:

1. Изменения краткосрочных US rates как возможный контекст будущей доходности NASDAQ, S&P 500 и BTC.
2. Волатильностное состояние внешнего рынка как возможный дополнительный предиктор будущего риска другого инструмента.

Это две отдельные гипотезы, отдельные targets, baselines, метрики и отчёты. Не объединять их в одну модель.

## B1-A — US13W rates marker → NASDAQ / S&P 500 / BTC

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
- Extended model: тот же baseline плюс US13W rate-change feature.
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

Скрипт читает обе SQLite базы в read-only режиме, проверяет только ставки US13W/US5Y/US10Y и целевые ряды NASDAQ100/S&P500/BTC/ETH, печатает coverage/PIT summary и сохраняет локальный отчёт в data/gm_dataset/stage2_batch1_data_gate.md. Он не обучает модели и не меняет базы.

## Общий data gate до реализации

Для обеих гипотез пользователь/исследовательский процесс должен подтвердить на локальном dataset:

1. точное имя и версию источника каждого ряда;
2. фактические observation dates, timestamp/timezone и PIT availability;
3. coverage по каждому target и горизонту;
4. пропуски, stale observations и continuity breaks;
5. доступность истории, достаточной для walk-forward и purge;
6. совпадение decision dates и возможность matched OOS comparison.

Не запускать полный аудит базы. Проверить только конкретные ряды и поля, необходимые Batch 1.

## Что должно быть зафиксировано в frozen design после data gate

- точные feature definitions и окна;
- точные targets и horizons;
- модель и baseline для каждой задачи;
- expanding walk-forward geometry, train minimum и purge;
- primary metrics, MDE/practical threshold и inference/bootstrap;
- confirmatory family и Holm correction;
- coverage/stability criteria;
- все исключения и expected output schema.

До утверждения этих пунктов код не реализовывать. После утверждения — отдельные scripts/tests/reports; результаты локального запуска фиксируются пользователем, ассистент проверяет committed artifacts и не заявляет о локальном запуске самостоятельно.
