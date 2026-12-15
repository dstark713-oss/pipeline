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


## Data availability gate — reviewed (2026-12-15)

Report: [stage2_batch1_data_gate.md](stage2_batch1_data_gate.md).

- Processed database and decision panel metadata match: processing version `2026-12-14-mox-working-saturday-v5`, sample upper bound `2026-12-01`, identical source inventory fingerprint.
- US13W, US5Y and US10Y are all present from 1990-01-02 through 2026-12-01. Their processed observation counts are 9,297 each; usable counts are 9,257 / 9,266 / 9,266 respectively.
- Decision-panel rate features are classified `DATE_BASED_APPROXIMATION`, not verified publication-time PIT. Each marker has roughly 9.2k fresh previous-calendar-day rows and roughly 4.2k stale-as-of rows. Maximum observed feature age is 14 days for US13W and 7 days for US5Y/US10Y. These statuses must be handled explicitly in the frozen design; do not silently treat stale observations as fresh.
- NASDAQ100 and SP500 have 13,475 valid H5 and 13,454 valid H20 target rows each. BTC has 4,454 H5 / 4,439 H20; ETH has 3,305 H5 / 3,290 H20. The large `NO_PRIOR_ANCHOR` counts for crypto reflect pre-inception decision-calendar dates, not missing crypto history after launch.
- These are marginal counts, not matched feature/target OOS counts. The common eligible dates must still be computed under the frozen PIT/staleness rule.
- This gate does not inventory B1-B source volatility features or future variance targets. B1-B remains blocked on a separate narrow availability check for those fields.
- No hypothesis verdict is assigned by this inventory. B1-A/B1-B experiment specifications are not yet frozen.
