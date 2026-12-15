# Global Macro Research

Это активная количественная исследовательская программа репозитория: построение Global Macro Tool для поиска и оценки возможностей на глобальных рынках и между классами активов.

## Текущий статус — 2026-12-14

- **Data / processing / decision panel:** первый цикл принят и закрыт.
- **Stage 4 EDA:** закрыта как описательный этап. Не является predictive validation, causal identification или стратегией.
- **Stage 0:** общий исследовательский протокол утверждён и закрыт.
- **Stage 1:** активная проверка отдельных гипотез.
- **H3-A:** pooled Logistic Regression — Conditionally Survived как бинарный volatility/state signal. Не directional alpha и не готовый Risk Module.
- **H3-B:** pooled GARCH не поддержан как универсальная модель; HAR-RV Killed в прямом сравнении; EWMA(0.94) оставлен рабочим estimator/benchmark, но не доказан как победитель и не валидирован для sizing.
- **C1:** закрыта Not Survived в проверенной линейной incremental-prediction спецификации.
- **H4 CNY/RUB:** Momentum-20, LinReg-slope-60 и bounded ARIMA закрыты как Killed в соответствующих замороженных спецификациях. Не возобновлять подбор вариантов задним числом.
- **H1 pooled inter-class RS:** RS20 lookback на H5 не прошёл gate; на H20 все три зарегистрированные метрики прошли Holm gate. По решению владельца дальнейшая работа продолжается от H20. Это рабочий исследовательский сигнал, не готовая стратегия.
- **Pooled ML H20:** закрыт как incremental challenger. LogReg и Ridge не улучшили простой RS20 на matched OOS; все четыре combined Holm-adjusted p=1.0.
- **Следующий активный слой:** simple intra-class RS20 / H20 Top-1; реализация и synthetic tests committed, локальный запуск ожидается. Группы: Equities (3), Crypto (2), Commodities (3), Rates+FX (RGBI/CNYRUB, 2). H5 не добавляем.
- **Global Macro Tool:** архитектура описана; полноценный end-to-end инструмент и виртуальный портфель ещё не собраны.

## Каноническая навигация

- [PROCESS.md](PROCESS.md) — этапы исследования и методологические правила.
- [WORKFLOW.md](WORKFLOW.md) — контрольные ворота и переходы.
- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура исследовательского контура и технические контракты.
- [JOURNAL.md](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Stage 5 roadmap](reports/eda/stage5_research_roadmap.md) — утверждённая очередность исследования.
- [H3 volatility design](reports/eda/stage1_h3_volatility_design.md) — H3-A/H3-B design.
- [H3-A report](reports/stage1_h3_a_logreg_report.md) — бинарный volatility/state результат.
- [H3-B report](reports/stage1_h3_b_volatility_report.md) — pooled volatility models.
- [EWMA/HAR comparison](reports/stage1_h3_b_ewma_har_comparison.md) — прямое сравнение continuous estimators.
- [H1 RS design](reports/stage1_h1_relative_strength_design.md) — intra/inter-class RS and ML challenger rules.
- [H1 pooled RS report](reports/stage1_h1_pooled_rs_report.md) — последний локальный pooled RS run.
- [User-authored Tool architecture](reports/eda/user_authored_architecture.md) — H-modules, Selector, Sizing & Portfolio.
- [Research Agent current state](../../../llm_memory/research_agent/CURRENT_STATE.md) — единый актуальный checkpoint.

## Первый исследовательский universe

Decision panel содержит 17 рядов:
- **10 tradable research instruments:** IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper.
- **5 context markers:** VIX, DXY, US10Y, US5Y, US13W. Не самостоятельные торговые инструменты.
- **2 volume-only proxies:** CNYRUBF и IMOEXF. Не ценовые ряды.

Spot/index серии являются исследовательскими прокси. Brent, Gold и Copper сохраняют ограничение `VENDOR_CONTINUOUS_ASSUMPTION`; это не подтверждённые same-contract returns и не доказательство исполнимого futures P&L.

## Архитектурные границы

H-modules формируют стандартизированные прогнозы, state- и risk-оценки. Selector оценивает условную полезность, избыточность, конфликты и надёжность выходов. Отдельный Sizing & Portfolio строит совместный вектор целевых весов собственного виртуального портфеля инструмента.

Виртуальный портфель не обязан совпадать с реальным портфелем владельца. Брокерского API, автоматического размещения ордеров и управления реальным счётом нет. Издержки моделируются в исследовании; реальные решения и исполнение остаются за владельцем.

## Данные и воспроизводимость

Сырые и обработанные базы, SQLite, кэши и большие machine outputs остаются локально в `data/gm_dataset/` и не коммитятся. В Git хранятся код, тесты, схемы, методология и компактные отчёты. Коммит кода не доказывает, что локальные тесты или эксперимент успешно выполнены.
