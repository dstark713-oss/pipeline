# Global Macro Trading Research

Рабочая документация программы по построению исследовательской системы для поиска и ранжирования торговых возможностей на глобальных макроинструментах.

## Документы

- [Поэтапный процесс](PROCESS.md) — 14 этапов исследования и обязательные методологические правила.
- [Журнал](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Workflow](WORKFLOW.md) — схема движения гипотезы через этапы и контрольные ворота.
- [Архитектура](ARCHITECTURE.md) — целевая структура системы и технические решения.

## Текущий статус

- Обработка и decision panel приняты; повторный аудит данных не открывать без конкретного дефекта.
- Stage 4.1 Edge Discovery расширен до длинных lookback/horizon и остаётся активным до нового локального прогона и проверки отчёта.
- Торгуемые активы и неторгуемые маркеры анализируются раздельно.
- Следующий модуль Risk пока не запускать.

**Стадия:** обработка и подготовка point-in-time decision panel приняты для первого исследовательского цикла. Commodity continuous futures сохранены с явным ограничением по невалидированной методологии ролла. Следующий этап — Stage 4: descriptive/exploratory EDA.

**Юниверс:** 17 рядов из MOEX ISS и Yahoo Finance, включая BTC/ETH, индексы США, российские индексы/FX, контекстные ставки/волатильность и три vendor futures ряда по Brent/Gold/Copper.

**Хранилище:** отдельные SQLite-базы под `data/gm_dataset/`; raw dataset остаётся неизменным.

**Обработка:** завершена для текущего цикла. Не возобновлять календарную археологию и commodity roll audit без конкретного дефекта, который меняет выводы или делает расчёт некорректным.

**Следующий шаг:** Stage 4 EDA на принятом decision panel. Результат — карта поведения данных и кандидатов экономических связей, не статистическое подтверждение и не торговая стратегия.

## Временные допущения

- Разные времена/границы дневных закрытий IMOEX, S&P 500, Nasdaq и криптовалют принимаются как ограничение бесплатной дневной истории. На первом цикле пользователь осознанно принимает date-based использование полностью закрытых дневных свечей на решающей дате ради глубины истории. Это упрощение, а не утверждение о точной синхронности и не блокер аудита. Позже влияние временного лага оценивается отдельной поправкой/sensitivity analysis.
- BTC/ETH остаются 24/7 рядами. Субботние и воскресные свечи не удаляются.
- В будущей обработке торговые строки формируются по календарю рынка/решения; закрытые рынки не получают синтетические свечи или нулевые доходности.
- Движение криптовалют за выходные может быть включено в понедельничный признак как накопленное изменение от пятничного закрытия до последней полностью закрытой выходной свечи согласно принятому date-based допущению первого цикла. Фактический availability lag будет оценён позже.
- Дневные данные не позволяют восстановить точную внутридневную цену криптовалюты на открытии фондового рынка. Это известное ограничение, но intraday источник не требуется для первого цикла; позже проверим чувствительность к лагу.

## Границы

- Это отдельная исследовательская программа внутри pipeline.
- Стратегические приоритеты и очередность программ заданы в llm_memory/research_agent/CONTEXT.md.
- Техническая память агента остаётся в llm_memory/research_agent/; эта папка предназначена для документации самой исследовательской программы.
- Большие датасеты, кэши и машинные результаты хранятся вне Git. В Git остаются код, схемы, метаданные источников и компактные выводы.


## First-pass processing

A conservative processing implementation is available at scripts/global_macro_research/process_dataset.py. It uses the already approved historical cutoff (2026-12-01 inclusive), reads raw SQLite in read-only mode, and writes a separate processed SQLite database under data/gm_dataset/. It does not require another download or a row-by-row historical calendar certification.

The first pass keeps BTC/ETH weekends, treats 2025-11-01 as a regular MOEX working Saturday, excludes other MOEX weekend-labelled rows from ordinary daily-close features, applies the approved commodity cutoffs/masks, masks invalid OHLC rows, excludes empty placeholders/partial bars, and never fills missing observations. The output retains row status/reason codes and previous-observation changes with the calendar gap recorded. This is intentionally a conservative research sample, not a claim that every historical session calendar is certified.

### First processing run

From the repository root, after pulling main:

```bash
python -m unittest discover -s scripts/global_macro_research/tests -v
python -m unittest discover -s scripts/global_macro_research/downloads/tests -v
python scripts/global_macro_research/process_dataset.py
```

The processor writes the local processed database to data/gm_dataset/global_macro_processed.sqlite and generates reports/processed_dataset_report.md. Push the report, not the local SQLite database. The old MOEX diagnostic does not need another run for this handoff.


## Point-in-time decision panel

Before EDA, build the explicit calendar and decision panel. The decision clock is 00:05 UTC on date D; features may use only observations dated before D. The accepted daily-bar approximation assumes D-1 bars are complete by then. Feature returns retain their exact interval dates; correlations must not mix mismatched intervals. Forward targets are stored separately: anchor at the last usable close strictly before D; horizon H ends at the H-th usable close on/after D. H counts usable observations, not certified exchange sessions. The current panel includes H=1,5,20,60.

The calendar does not pretend every weekday gap is a holiday: absent weekday observations remain `NO_OBSERVATION_UNRESOLVED`. Weekend closures for non-crypto instruments are approximate; crypto weekends remain continuous. This is a conservative first-cycle status calendar, not a fully certified exchange calendar.

After pulling the latest main:

```bash
python -m unittest discover -s scripts/global_macro_research/tests -v
python -m unittest discover -s scripts/global_macro_research/downloads/tests -v
python scripts/global_macro_research/process_dataset.py
python scripts/global_macro_research/build_decision_panel.py
```

The processor must run first because v4 adds exact return interval starts and continuity segments. Outputs are local SQLite files under `data/gm_dataset/`; push only the human-readable `processed_dataset_report.md` and `decision_panel_report.md`, not the databases. The decision panel retains Brent/Gold/Copper as Yahoo vendor continuous-series proxies. Their forward targets are available under `VENDOR_CONTINUOUS_ASSUMPTION` when continuity is intact; this accepted research assumption is not verified same-contract construction.

**Correlation rule:** compare feature returns only when their start and end observation dates match. A same-decision-date row does not guarantee synchronized return intervals. Full-sample correlations are descriptive only; predictive selection requires chronological splits and an untouched holdout. The forward-target table is separate from the feature table to make the information boundary explicit.

The two MOEX perpetual-futures instruments CNYRUBF and IMOEXF remain separate `VOLUME_PROXY_ONLY` series: their volume/turnover fields are available, but close-price features and forward price targets are suppressed. They are never merged into CNYRUB_TOM or IMOEX.

The post-decision target closes are not assumed to be intraday-synchronized across MOEX, US markets and crypto. They are all strictly after the decision timestamp, but the elapsed clock time to each market's close differs. Any cross-market target comparison must retain this limitation and later test timing sensitivity.


## Commodity continuous futures: EDA limitation

Brent (`BZ=F`), Gold (`GC=F`) and Copper (`HG=F`) are retained for exploratory descriptive analysis under status `UNVALIDATED_VENDOR_ROLL`. Yahoo contract identity and continuous-series roll construction were not independently established. Use these series as predictive inputs and targets under the accepted `VENDOR_CONTINUOUS_ASSUMPTION`; do not describe them as verified same-contract returns or validated executable futures P&L. Preserve genuine market shocks in the base sample. Any later predictive or trading hypothesis materially dependent on these futures must reopen contract-level validation before validation/backtesting.


## Edge Discovery scope (2026-12-10)

The research universe is split into 10 tradable asset series (CNYRUB_TOM, IMOEX, RGBI, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper) and five non-tradable markers (VIX, DXY, US10Y, US5Y, US13W). Spot/index series are intentionally accepted as research representations for their corresponding assets; this is predictive research, not derivatives arbitrage. Markers are analyzed separately and are not ranked as trading targets.

Expanded own-series grid: lookbacks 1,2,3,5,10,20,40,60,120,240; forward horizons 1,5,20,60; return autocorrelation lags 1,2,3,5,10,20,40,60,120,240. After pulling main, run the full tests, rebuild the decision panel, run edge discovery, and push the generated Markdown report. Risk analysis remains a separate later module.
