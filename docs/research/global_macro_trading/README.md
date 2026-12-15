# Global Macro Research

Это активная количественная исследовательская программа репозитория: построение Global Macro Tool для поиска и оценки возможностей на глобальных рынках и между классами активов.

## Текущий статус — 2026-12-15

- **Stage 0 / data foundation:** закрыт.
- **Stage 4 EDA:** закрыта.
- **Stage 1:** закрыт по проверенным гипотезам. Два вердикта: **SURVIVED** и **KILLED**.
- **SURVIVED (4):**
  1. H3-A Logistic Regression — классификация состояния волатильности.
  2. H3-B EWMA(0.94) — оценка непрерывной волатильности.
  3. H1 pooled inter-class RS20 / H20.
  4. H1 rates_fx RS20 / H20 — простое правило выбора RGBI vs CNY/RUB.
- **KILLED:** pooled GARCH, HAR-RV, pooled ML LogReg/Ridge, intra-class RS equities/crypto/commodities, C1 в проверенной линейной спецификации, H4 CNY/RUB Momentum/LinReg/conditional-dependence/ARIMA.
- **Следующий этап:** Stage 2 — экономические межрыночные связи и состояния. Начинаем с пользовательской H5: заранее обоснованные экономические отношения между рынками.
- Для rates_fx ML-слой не разрабатываем: оставляем простое правило RS20.
- Selector и Sizing & Portfolio остаются последующими этапами; четыре выжившие гипотезы ещё не интегрированы в end-to-end инструмент.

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
