# Global Macro Research

Это основная текущая исследовательская программа Pipeline: построение Global Macro Tool для поиска и оценки возможностей на глобальных рынках и между классами активов.

## Текущий статус — 2026-12-12

- **Этапы 1–3:** загрузка, контроль качества, обработка и point-in-time decision panel первого цикла приняты.
- **Stage 4 EDA:** завершена и закрыта как описательный этап.
- **Stage 0:** единый исследовательский протокол согласован и закрыт.
- **Stage 1 / H3-A:** pooled Logistic Regression выполнена на пользовательской базе для десяти инструментов и H5/H20. OOS-отчёт и полный robustness-пакет опубликованы. Рабочая оценка: **Conditionally Survived**.
- **Stage 1 / H3-B:** согласованный pooled-first эксперимент реализован; локальные unit-тесты и OOS-прогон ожидаются. GARCH — одна общая модель на десять инструментов без индивидуальных параметров; EWMA и HAR сравниваются на тех же OOS-датах.
- **Следующий шаг:** локальный запуск и review C1 Stage A. Реализация: `scripts/global_macro_research/c1_association.py`; дизайн — [C1 association design](reports/stage1_c1_association_design.md).
- **Реальные OOS-результаты H3-A:** присутствуют в [отчёте](reports/stage1_h3_a_logreg_report.md). Это прогноз волатильности, не directional alpha и не готовый Risk Module.
- **Global Macro Tool:** верхнеуровневая архитектура описана; сам инструмент ещё не собран.

## Канонические документы

- [PROCESS.md](PROCESS.md) — 14 этапов исследования и методологические правила.
- [WORKFLOW.md](WORKFLOW.md) — контрольные ворота и переходы.
- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура исследовательского контура и технические контракты.
- [JOURNAL.md](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Stage 5 roadmap](reports/eda/stage5_research_roadmap.md) — утверждённая очередность исследования.
- [H3 volatility design](reports/eda/stage1_h3_volatility_design.md) — согласованный дизайн H3-A/H3-B и ограничения.
- [H3 volatility modules](../../../scripts/global_macro_research/volatility/README.md) — запуск H3-A/H3-B, выходные артефакты и тесты.
- [Авторская архитектура Global Macro Tool](reports/eda/user_authored_architecture.md) — H-модули, Selector, Sizing и виртуальный портфель.
- [Research Agent hypothesis map](reports/eda/stage5_hypothesis_map.md) — отдельный пул из шести кандидатов.
- [Claude independent concepts](reports/eda/claude_independent_hypotheses.md) — независимый пул из десяти концепций.
- [EDA atlas](reports/eda/eda_atlas.md) и [review digest](reports/eda/eda_for_review.md) — результаты закрытого Stage 4.

## Первый исследовательский universe

Decision panel содержит 17 рядов:

- **10 торгуемых исследовательских инструментов:** IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper.
- **5 контекстных маркеров:** VIX, DXY, US10Y, US5Y, US13W. Они не ранжируются как самостоятельные торговые инструменты.
- **2 volume-only ряда:** CNYRUBF и IMOEXF. Они используются только как прокси активности/объёма, не как ценовые ряды.

Spot/index серии используются как исследовательские представления рынков. Для Brent, Gold и Copper сохраняется ограничение `VENDOR_CONTINUOUS_ASSUMPTION`: это не подтверждённые same-contract returns и не доказательство исполнимого P&L фьючерсного контракта.

## Архитектурные границы

Global Macro Tool должен формировать собственный виртуальный портфель и рекомендации. Он не подключается к брокеру, не размещает ордера и не управляет реальным счётом. Execution costs моделируются в исследовании; реальные решения остаются за пользователем.

## Данные и воспроизводимость

Большие SQLite-базы, сырые/обработанные данные и машинные результаты запусков находятся локально в `data/gm_dataset/` и не коммитятся. В Git остаются код, тесты, схемы, методология и компактные отчёты. Локальные тесты и эксперименты не считаются выполненными без фактического runtime-вывода.


## C1 Stage A — daily association

Сначала оценивается time-series Spearman association без ML и без оптимизируемых правил. Реализация и команды запуска находятся в [scripts/global_macro_research/README.md](../../../scripts/global_macro_research/README.md). Локальный запуск, тесты и review ещё не считаются выполненными только на основании коммита кода.
