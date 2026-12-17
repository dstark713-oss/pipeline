# Global Macro Research

Это активная количественная исследовательская программа репозитория: построение Global Macro Tool для поиска и оценки возможностей на глобальных рынках и между классами активов.

## Текущий статус — 2026-12-17

- **Stage 0 / data foundation:** закрыт.
- **Stage 4 EDA:** закрыта.
- **Stage 1:** закрыт по проверенным гипотезам. **SURVIVED (4):** H3-A Logistic Regression; H3-B EWMA(0.94); H1 pooled inter-class RS20/H20; H1 rates_fx RS20/H20. Остальные проверенные Stage 1 гипотезы — **KILLED**.
- **Stage 2 / Batch 1:** обе ветви KILLED: P1.1 US rates → NASDAQ/S&P500/BTC; P1.2 cross-market volatility transmission.
- **Stage 2 / Batch 2:** все три confirmatory H5 отношения KILLED: P2.1 → IMOEX; P2.1 → CNYRUB_TOM; P2.2 → IMOEX.
- **Stage 2 / Batch 3:** все три P3 отношения KILLED: NASDAQ→S&P500; BTC→S&P500; ETH→BTC. Отчёт user-run и reviewed.
- **Stage 2 / Batch 4 / P4:** **KILLED** по пользовательскому OOS запуску. H5 OOS N=2644; relative MSE reduction=-0.5851%; MDE 1% FAIL; paired block-bootstrap one-sided p=0.8435. H20 +0.6963% — secondary и не спасает H5. [P4 results](reports/stage2_batch4_p4_results.md).
- **Stage 2 / Batch 5 / P5:** **CLOSED**. 1 SURVIVED (NASDAQ100/S&P500), 5 KILLED, 1 INSUFFICIENT. Diagnostic audit PASS; temporal stability weakens in later slices. The survivor is a historical dependence finding only, not a directional forecast or automatic Selector input. [P5 results](reports/stage2_p5_results.md), [diagnostics](reports/stage2_p5_diagnostics.md).
- Selector и Sizing & Portfolio не реализуются на основании отдельных выживших гипотез без отдельного интеграционного этапа.
- **Актуальная очередь Stage 3:** **C4 Marginal Tail Risk → H6 → C9**. C4 охватывает все 10 инструментов, H5/H20, conditional left VaR 5% (primary) и ES (secondary); own-asset history only. Модельные спецификации FROZEN / OWNER APPROVED: EWMA-Gaussian, Gaussian GARCH, pooled Student-t GARCH с общим nu>2, per-asset/horizon Quantile Regression с тремя фиксированными own-history features, per-asset/horizon POT-GPD с train-only threshold 90%. C4.0 Data Gate PASS; C4.1/C4.2/C4.3 implementation stages accepted after user-reported focused tests PASS. C4.4 OOS protocol frozen and owner-approved: 120 paired comparisons, 1% practical-effect threshold, 40-calendar-day paired moving-block bootstrap (9,999, seed 29), Holm FWER 5%, fixed 500,000 GARCH paths per origin (20 × 25,000), and explicit calibration/coverage/tail-support gates. C4.4 runner/scoring/bootstrap/calibration/support gates are committed. Next step is user-run focused tests and deterministic readiness PASS; no OOS run is yet authorized. C5 отложена без научного вердикта: joint-tail дизайн и вычисления не утверждены. [C4 design](designs/stage3_c4_marginal_tail_risk_design.md), [Stage 3 priority decision](reports/stage3_priority_decision_2026-12-15.md). H2 закрыта; C7 снята с активного приоритета без научного вердикта. Selector и Sizing входят в Stage 4 Tool assembly.

## Каноническая навигация

- [PROCESS.md](PROCESS.md) — этапы исследования и методологические правила.
- [WORKFLOW.md](WORKFLOW.md) — контрольные ворота и переходы.
- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура исследовательского контура и технические контракты.
- [JOURNAL.md](JOURNAL.md) — хронология решений, согласований, запусков и результатов.
- [Stage 5 roadmap](reports/eda/stage5_research_roadmap.md) — утверждённая очередность исследования.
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
