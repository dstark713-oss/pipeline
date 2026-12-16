**Текущая позиция (2026-12-17):** Stage 0 и Stage 4 EDA закрыты; Stage 1 закрыт (4 SURVIVED); Stage 2 Batch 1–5 закрыты. P5: 1 SURVIVED, 5 KILLED, 1 INSUFFICIENT; survivor — историческая зависимость, не OOS alpha и не автоматический Selector input. Актуальная инженерная очередь Stage 3: **C4 Marginal Tail Risk → H6 → C9**. C4 охватывает все 10 инструментов, H5/H20, conditional left VaR 5% (primary) и ES (secondary); используются только собственные ряды активов. Все пять моделей и их спецификации остаются FROZEN / OWNER APPROVED. C4.0 Data Gate PASS; C4.1, C4.2 и C4.3 приняты после пользовательских focused-test PASS. Архитектура C4 — один канонический модуль на 10 инструментов, максимум 5 worker-процессов. **C4.4 OOS protocol FROZEN / OWNER APPROVED**: 120 paired challenger-vs-baseline comparisons; 1% minimum improvement; paired moving-block bootstrap 40 calendar days / 9,999 reps / seed 29; Holm FWER 5%; VaR calibration family 60 checks; fixed GARCH Monte Carlo 500,000 paths per origin (20 × 25,000), без увеличения/повторного запуска; explicit coverage and tail-support gates. Следующий шаг — реализация C4.4 runner/scoring/bootstrap/readiness checks. OOS run ещё не выполнялся и запрещён до завершения реализации и проверки runner. C5 отложена без научного вердикта; H2 закрыта; C7 снята с активного приоритета без научного вердикта. C9 концептуально согласована, технический дизайн не заморожен. Selector и Sizing остаются в Stage 4. См. [C4 design](designs/stage3_c4_marginal_tail_risk_design.md), [C4.4 frozen OOS protocol](designs/stage3_c4_4_frozen_oos_protocol.md) и [Stage 3 priority decision](reports/stage3_priority_decision_2026-12-15.md).

**Текущая позиция (2026-12-17):** Stage 0 и Stage 4 EDA закрыты; Stage 1 закрыт (4 SURVIVED); Stage 2 Batch 1–5 закрыты. P5: 1 SURVIVED, 5 KILLED, 1 INSUFFICIENT; survivor — историческая зависимость, не OOS alpha и не автоматический Selector input. Актуальная инженерная очередь Stage 3: **C4 Marginal Tail Risk → H6 → C9**. C4 охватывает все 10 инструментов, H5/H20, conditional left VaR 5% (primary) и ES (secondary); используются только собственные ряды активов. Модельные спецификации FROZEN / OWNER APPROVED: EWMA-Gaussian, Gaussian GARCH, pooled Student-t GARCH с общим nu>2, per-asset/horizon Quantile Regression с тремя фиксированными own-history features, per-asset/horizon POT-GPD с train-only threshold 90%. C5 отложена без научного вердикта, joint-tail дизайн и вычисления не утверждены. H2 закрыта по уже убитым Ridge/LogReg RS-моделям; C7 снята с активного приоритета без научного вердикта. Подробное решение: [Stage 3 priority decision](reports/stage3_priority_decision_2026-12-15.md); [C4 Marginal Tail Risk design](designs/stage3_c4_marginal_tail_risk_design.md). Selector и Sizing остаются в Stage 4. C4.0 Data Gate пройден пользователем (PASS). C4.1 EWMA-Gaussian и Gaussian GARCH adapters закоммичены; пользователь сообщил, что тесты прошли без падений. C4.2 pooled Student-t GARCH принят после user-reported focused tests PASS. C4.3 QR/POT-GPD adapters, bounded process execution (maximum five workers) and the single canonical ten-instrument C4 module assembler are committed; focused tests are pending user run. Архитектура: [C4 module architecture](reports/stage3_c4_module_architecture.md); реализация: [C4.3 report](reports/stage3_c4_qr_pot_implementation.md). Затем отдельный OOS freeze и walk-forward эксперимент. OOS запрещён до фиксации comparison family, practical-effect criterion, simulation и bootstrap settings.

```mermaid
flowchart TD
    A["1. Получение данных"] --> B["2. Контроль качества"]
    B --> C{"Данные пригодны?"}
    C -- Нет --> B1["Исправить источник / ограничить выборку / закрыть"]
    B1 --> B
    C -- Да --> D["3. Обработка датасета"]
    D --> D1["3a. Календарь и точка решения"]
    D1 --> E["4. EDA"]
    E --> F["5. Экономическая гипотеза"]
    F --> G["6. Статистическая проверка"]
    G --> H{"Есть устойчивое свидетельство?"}
    H -- Нет --> X["Зафиксировать отказ / сформулировать новую гипотезу"]
    H -- Да --> I["7. Торговая логика"]
    I --> J["8. Портфельный бэктест"]
    J --> K["9. Аудит"]
    K --> L{"Есть дефект?"}
    L -- Да --> M["10. Обоснованная корректировка"]
    M --> N["11. Полный повторный тест"]
    N --> K
    L -- Нет --> O["12. Kill gate"]
    O --> P{"Результат пережил попытки опровержения?"}
    P -- Нет --> X
    P -- Да --> Q["13. Зафиксировать остаточный результат"]
    Q --> R["14. Инструмент для агента"]
    R --> S["Мониторинг, обновление и контроль деградации"]
    S --> G
```

## Контрольные ворота

- **G1 — пригодность данных:** история, временная зона, спецификации и доступность информации понятны.
- **G2 — экономическая гипотеза:** до тестирования зафиксированы механизм, цель, горизонт и критерии решения.
- **G3 — статистическое свидетельство:** учтены временная зависимость, множественные проверки, базовые модели и устойчивость.
- **G4 — портфельная реализуемость:** торговая логика учитывает исполнение, издержки, капитал и риск.
- **G5 — аудит и опровержение:** результат воспроизводим и выдерживает заранее определённые попытки фальсификации.
- **G6 — эксплуатация:** известны область применимости, мониторинг, условия деградации и правила остановки.

## Повторяющийся цикл обновления

После запуска инструмента обновление данных и моделей выполняется по контролируемому расписанию. Каждая версия отчёта сравнивается с предыдущей; деградация не должна автоматически приводить к продвижению модели или увеличению риска.


## G1a — календарь и point-in-time decision panel

До EDA строится единая дата решения D с условным timestamp **00:05 UTC**. В признаки на D допускаются только полностью завершённые дневные наблюдения с датой строго раньше D. По принятому date-based допущению свечи D-1 считаются завершёнными к этому времени; это не утверждение о точном историческом времени публикации.

- Для понедельничного решения завершённые BTC/ETH-свечи выходных доступны; по традиционным рынкам используется последний завершённый close с явным возрастом наблюдения.
- Возраст и точные границы каждого feature-return сохраняются. Корреляции между доходностями разных инструментов сопоставимы только при совпадающих start/end датах интервала.
- Forward targets хранятся отдельно от features. Их начальная цена — первый usable close на/после D; горизонт H заканчивается через H дополнительных usable наблюдений; точный календарный интервал сохраняется, поскольку календарь не сертифицирован по каждому празднику. Доходность, ведущая к первой post-decision цене, не приписывается сигналу.
- Календарь различает наблюдение, маску, исключённое качество, выходное закрытие, исключённую спецсессию и неразрешённое отсутствие строки. Будний пропуск не объявляется праздником без подтверждения.
- Полная выборочная корреляция остаётся описательной. Отбор признаков и проверка прогнозной силы выполняются по временным train/validation/test отрезкам; holdout нельзя использовать при выборе гипотезы.
- Это первая приближённая точка решения, не execution model. Исполнение, проскальзывание и реальные availability timestamps остаются отдельными этапами.

- CNYRUBF и IMOEXF сохраняются как `VOLUME_PROXY_ONLY`: доступны только объём/оборот, ценовые признаки и forward price targets не строятся. Эти ряды не сшиваются с CNYRUB_TOM/IMOEX.
