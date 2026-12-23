# Global Macro Research

Это активная количественная исследовательская программа репозитория: построение Global Macro Tool для поиска и оценки возможностей на глобальных рынках и между классами активов.

## Текущий статус — 2026-12-20

- **Stage 0 / data foundation, Stage 4 EDA:** закрыты.
- **Stage 1:** закрыт; четыре survivors: H3-A volatility-state classification, H3-B EWMA(0.94), H1 pooled inter-class RS20/H20, H1 rates_fx RS20/H20 (RGBI vs CNY/RUB).
- **Stage 2:** Batches 1–4 KILLED; P5 закрыт с одним историческим survivor (NASDAQ100/S&P500 correlation persistence), пятью KILLED и одним INSUFFICIENT. P5 survivor не является alpha или автоматическим Selector input.
- **C4.4:** OOS run завершён и reviewed. 577,690 forecast rows, 444 monthly folds, Data Gate PASS, 4,440/4,440 tasks, 40,960 Sobol paths/origin (20 × 2,048). Формальный протокол: 0 challenger SURVIVED, 0 KILLED, 60 INSUFFICIENT; детали и все пять модельных метрик — [C4.4 OOS report](reports/stage3_c4_4_oos_report.md).
- **Независимое архитектурное решение по пяти моделям:** EWMA-Gaussian SURVIVED как единственный retained candidate для C4 marginal VaR; POT-GPD KILLED для допуска, поскольку положительные matched VaR ячейки не имеют статистически подтверждённого превосходства над EWMA (paired CI пересекают ноль, Holm significance отсутствует); Gaussian GARCH, Student-t GARCH и текущая QR-спецификация KILLED. Ни одна модель не продвинута в Selector. Подробное различие формального протокола и архитектурного решения — [Research Agent state](../../../llm_memory/research_agent/CURRENT_STATE.md).
- **H6 per-instrument ветка:** Phase 1 Matching закрыта как описательный baseline без SURVIVED; Phase 2 Elastic Net — KILLED; Phase 3 Decision Tree и HistGradientBoosting — KILLED. Phase 3 OOS: 26.2 минуты, 323,908 prediction rows. Обе nonlinear-модели проиграли train-fold climatology во всех binary instrument/horizon комбинациях; ни одно положительное сравнение не прошло Holm. Следующая отдельная гипотеза — общее пространство состояний рынков и инструмент-специфичные условные профили реакций: [ChatGPT H6 shared market-state design](designs/h6_shared_market_state_design_chatgpt.md). Документ PROPOSED; реализация не разрешена до согласования. Подробности — [JOURNAL.md](JOURNAL.md).
- Длинные/дорогие OOS-прогоны и повтор C4.4 не предлагаются без отдельного явного разрешения владельца.

- **C9 Factor / Residual Decomposition:** спецификация и архитектура полностью согласованы 2026-12-23; C9.1 Component Construction implementation committed, awaiting owner pull and synthetic tests. Подтверждающий OOS остаётся отдельным execution gate. См. [C9 specification](designs/c9_factor_residual_decomposition_spec.md), [C9 architecture](designs/c9_architecture.md) и [Research Agent current state](../../../llm_memory/research_agent/CURRENT_STATE.md).

## Каноническая навигация

- [PROCESS.md](PROCESS.md) — этапы исследования, включая обязательный literature/research review перед новыми концептуальными дизайнами.
- [WORKFLOW.md](WORKFLOW.md) — контрольные ворота и переходы.
- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура исследовательского контура и технические контракты.
- [JOURNAL.md](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Stage 5 roadmap](reports/eda/stage5_research_roadmap.md) — утверждённая очередность исследования.
- [H6 owner original research design](designs/h6_owner_original_research_design.md) — исходная per-ticker гипотеза владельца: EDA features, regularized linear model, conditional historical analogues, trees and boosting.
- [H6 ChatGPT independent design proposal](designs/h6_shared_market_state_design_chatgpt.md) — shared market-state classification and instrument-specific conditional price-response profiles; no volatility/direction/VaR forecast.
- [H6 Qwen independent design proposal](designs/h6_shared_market_state_design_qwen.md) — оригинальная версия Qwen с LOIO-family; архивирована без правки, включая исходный H3-A volatility-expansion target, не согласованный владельцем.
- [Qwen H6 independent design prompt](prompts/qwen_h6_independent_design_prompt.md) — исходный запрос, по которому Qwen готовил независимое предложение.
- [C4 Marginal Tail Risk design](designs/stage3_c4_marginal_tail_risk_design.md) — frozen owner-approved model specifications, PIT controls and staged implementation gates.
- [C4.4 frozen OOS protocol](designs/stage3_c4_4_frozen_oos_protocol.md) — owner-approved scoring, comparison family, bootstrap, calibration, tail-support and fixed Monte Carlo contract.
- [C4.4 implementation report](reports/stage3_c4_4_implementation.md) — runner, evaluation engine, test commands and explicit OOS execution gate.
- [P5 frozen design](designs/stage2_p5_frozen_design.md) — единственная утверждённая спецификация Batch 5.
- [Stage 3 priority decision](reports/stage3_priority_decision_2026-12-15.md) — практическая ценность C4/C5, сравнение с H6 и C9, финальная инженерная очередь.
- [P5 implementation README](../../../scripts/global_macro_research/stage2_p5_README.md) — тесты, Data Gate, runner и локальные outputs.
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
