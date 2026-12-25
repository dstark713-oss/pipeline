# Global Macro Research

Активная программа: построить исследовательский Global Macro Tool для оценки возможностей на глобальных рынках и между классами активов. Рабочий checkpoint: [Research Agent CURRENT_STATE](../../../llm_memory/research_agent/CURRENT_STATE.md). Хронология: [JOURNAL](JOURNAL.md).

## Статус на 2026-12-25

- **Stage 0 / data foundation:** закрыт.
- **Stage 4 EDA:** выполнен и закрыт. Общий EDA и data audit не повторять без подтверждённого дефекта.
- **Stage 1:** закрыт; retained findings: H1 pooled RS20, H1 rates_fx RS20, H3-A, H3-B с зафиксированными ограничениями.
- **Stage 2:** Batches 1–4 KILLED для проверенных спецификаций; P5 сохранил один исторический survivor NASDAQ100/S&P500. C5 deferred; C7 deprioritized.
- **C4.4:** формально 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT. EWMA-Gaussian отдельно retained как architectural reference; он производен от H3-B.
- **H6 → C9:** последовательность закрыта; C9.4 confirmatory OOS 8/8 KILLED, без post-hoc rescue.
- **Selector Concept E:** утверждённый нормативный план, синтез четырёх независимых концептов A–D.
- **Selector Stage I:** source audit/type admission принят.
- **Selector Stage II:** Oracle, matched-sample rebuild, T3/coverage refresh and final paired comparison выполнены. Common-sample summary показывает T2 выше всех T4 по expectancy и ES5 во всех U10/U7 × H5/H20 cells; T4 risk overlay не поддержан. Исправлен дефект маркировки T4-кандидатов в paired-inference таблице; требуется один повторный `--finalize-stage-ii` из сохранённой панели для корректного отчёта. OOS внутри hindsight Oracle не требуется.
- **Stage III Deterministic Selector:** четыре независимые версии зафиксированы и прошли design-level cross-review. Owner VaR/RS partitions clarified: U10 5+5, U7 3+4. Statistical comparison protocol frozen around T2, paired date-level inference and Holm correction; no Sharpe/CAGR/MDD promotion metrics. [Сравнительный анализ](reports/selector/selector_stage_iii_comparative_review.md); [Deterministic design](reports/selector/selector_stage_iii_deterministic_design.md); [Baseline Contract](reports/selector/selector_stage_iii_baseline_contract.md). Winner not selected; no implementation or empirical comparison yet.

## Каноническая навигация

- [Research Agent README](../../../llm_memory/research_agent/README.md) — обязательный context-refresh sequence.
- [CURRENT_STATE](../../../llm_memory/research_agent/CURRENT_STATE.md) — точка остановки, факты, открытый вопрос и next action.
- [CONTEXT](../../../llm_memory/research_agent/CONTEXT.md) — методологические и операционные инварианты.
- [PROCESS](PROCESS.md) — исследовательский цикл и literature review.
- [WORKFLOW](WORKFLOW.md) — контрольные ворота.
- [ARCHITECTURE](ARCHITECTURE.md) — архитектурная карта.
- [JOURNAL](JOURNAL.md) — хронология решений и результатов.
- [Selector Concept E](reports/selector/selector_concept_e_integrated.md) — нормативный план.
- [Stage II Oracle design](reports/selector/selector_stage_ii_oracle_design.md) — targets, методология и границы Oracle.
- [Stage II Oracle report](reports/selector/selector_stage_ii_oracle_report.md) — текущие результаты.
- [Stage III deterministic design](reports/selector/selector_stage_iii_deterministic_design.md) — независимые предложения и comparison protocol.
- [Stage III baseline contract](reports/selector/selector_stage_iii_baseline_contract.md) — точная Dual Momentum арифметика и Markowitz sizing formula.
- [Survived hypotheses](survived_hipos.md) — retained findings.

## Universe and data contract

Decision panel: 10 research instruments (IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper), 5 context markers (VIX, DXY, US10Y, US5Y, US13W), 2 volume-only proxies (CNYRUBF, IMOEXF).

- CNYRUBF/IMOEXF are volume-only, not price targets.
- BTC/ETH weekends remain; no synthetic bars, forward-fill or zero-return imputation.
- H counts usable observations, not equal calendar days or certified sessions.
- Brent, Gold and Copper carry `VENDOR_CONTINUOUS_ASSUMPTION`; do not claim verified same-contract futures returns or executable futures P&L.
- First-cycle decision-time approximation: 00:05 UTC on date D, using observations strictly before D. This is date-based, not proof of synchronized market closes.

## Architecture and artifacts

Selector preserves Alpha / State / Risk / Dependence semantics and nominate / constrain / inform permissions. Sizing is a separate downstream layer. No broker execution or autonomous real-account management is part of this tool.

Human-readable Markdown belongs in `docs/`; machine-readable CSV/JSON/row panels/manifests belong in `data/`. Selector Oracle machine outputs: `data/gm_dataset/selector_oracle/`. Oracle report: `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_report.md`. Large databases, caches and bulky outputs remain local and out of Git.
