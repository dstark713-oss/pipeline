# Global Macro Trading Research

Рабочая документация программы по построению исследовательской системы для поиска и ранжирования торговых возможностей на глобальных макроинструментах.

## Документы

- [Поэтапный процесс](PROCESS.md) — 14 этапов исследования и обязательные методологические правила.
- [Журнал](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Workflow](WORKFLOW.md) — схема движения гипотезы через этапы и контрольные ворота.
- [Архитектура](ARCHITECTURE.md) — целевая структура системы и технические решения.

## Текущий статус

**Стадия:** исторические дневные свечи скачаны пользователем; реализован read-only аудит, ожидается локальный запуск и разбор результатов. Этап загрузки закрыт. Аудит пока не закрыт.

**Юниверс:** 17 рядов из MOEX ISS и Yahoo Finance, включая BTC/ETH, индексы США, российские индексы/FX, контекстные ставки/волатильность и три vendor futures ряда по Brent/Gold/Copper.

**Хранилище:** отдельная SQLite-база data/gm_dataset/global_macro.sqlite, не связанная с датасетом российских акций.

**Аудит:** scripts/global_macro_research/downloads/audit.py и diagnose.py. Сводные локальные outputs остаются в data/gm_dataset/; подробный человекочитаемый отчёт после генерации и review коммитится в reports/data_quality_diagnostics.md.

**Следующий шаг:** выполнить unit-тесты и аудит на локальной БД, разобрать фактические дефекты и ограничения. Обработку начинать только после закрытия аудита.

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
