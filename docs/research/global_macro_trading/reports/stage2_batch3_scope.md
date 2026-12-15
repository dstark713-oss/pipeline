# Stage 2 — Batch 3 scope: relative reaction speed

**Дата:** 2026-12-15  
**Статус:** APPROVED / FROZEN — 2026-12-15. Реализация закоммичена; пользовательский Data Gate = PASS, эксперимент user-run, отчёт проверен 2026-12-15. Все три P3 отношения получили **KILLED**.  
**Parent:** Stage 2 / P3 — относительная скорость реакции глобальных активов.

## 1. Исследовательский вопрос

Для заранее заданных направленных пар NASDAQ100 → S&P500, BTC → S&P500 и ETH → BTC проверить, содержит ли недавняя доходность источника дополнительную OOS-информацию о будущей доходности целевого инструмента сверх его собственной истории и contemporaneous доступной доходности источника.

Это тест incremental predictive information, а не утверждение о причинности, «лидерстве» рынка или торговой стратегии.

## 2. EXPECTED_TOOL_CONTRIBUTION

Стандартизированный выход H-модуля: PIT feature/alpha estimate о дополнительной условной ожидаемой доходности target, связанной с заранее определённой недавней доходностью source.

- **Targets:** S&P500 для NASDAQ100 и BTC; BTC для ETH.
- **Horizons:** H5 primary, H20 secondary.
- **Тип:** alpha-information candidate, не risk-state и не торговая инструкция.
- **Потребитель:** Selector может изменить conditional expected-return estimate / относительное ранжирование target только если feature показывает incremental OOS value.
- **Incremental contribution:** сравнение собственной истории target + доступная текущая доходность source с тем же baseline, расширенным фиксированным source-return feature.
- **Недостаточно:** простая корреляция, высокая beta, синхронное движение, лидерство по амплитуде или in-sample значимость.

Если source feature не улучшает OOS baseline на заданный минимальный эффект и не проходит inference, гипотеза KILLED.

## 3. Зафиксированные отношения

| ID | Source | Target | Экономическая мотивация |
|---|---|---|---|
| P3-A | NASDAQ100 | S&P500 | технологический сегмент может раньше/сильнее отражать изменение risk appetite, передаваемое широкому рынку |
| P3-B | BTC | S&P500 | криптоактив торгуется непрерывно и может отражать изменение глобального risk appetite до следующей доступной сессии США; проверяется только на корректно синхронизированных PIT наблюдениях |
| P3-C | ETH | BTC | внутрикриптовалютное отношение: ETH может содержать дополнительную информацию о последующем движении BTC |

Пары, направления, target и горизонты не расширяются после просмотра результатов.

## 4. Decision timestamp и alignment

- Decision timestamp: 00:05 UTC, согласно Stage 0.
- Для каждой пары source и target использовать только наблюдения, доступные к decision timestamp; доступность определяется canonical processed panel / timestamp metadata, а не календарной датой без времени.
- Не подменять закрытие рынка целевого актива будущим закрытием source.
- Не использовать forward-fill, синтетические нули или искусственное выравнивание закрытий.
- Не использовать target return, который уже реализовался к decision timestamp, как future outcome.
- Source/target observation age и фактические interval start/end сохранять в диагностике.
- Максимальный source age: 3 календарных дня, в соответствии с Stage 2 common policy. Для каждого target observation age также должен быть явным; stale target observation не включается в decision row.
- Для NASDAQ100/S&P500 и крипто пар явно проверить, что календарная синхронизация не создаёт look-ahead; BTC→S&P500 требует отдельной проверки выходных/праздничных сессий, но без создания weekend strategy.

## 5. Feature и baseline

На каждом decision date строить фиксированные cumulative source returns:

- source H1;
- source H5.

Target own-history baseline:
- target trailing returns H1, H5, H20.

**Baseline OLS:** target trailing returns H1/H5/H20 + source contemporaneous available return H1.

**Extended OLS:** тот же baseline + source trailing cumulative return H5.

Это проверяет, добавляет ли source recent momentum/relative reaction signal сверх source H1 и target own history. H1 и H5 source features не перебираются: H1 включён в baseline, H5 — единственный incremental feature.

Не вводить rolling correlation, arbitrary lags, cross-correlation scans, Granger lag fishing, nonlinear models или дополнительные predictors в рамках Batch 3. Корреляционные/state hypotheses оформлены отдельно в P5.

## 6. Targets

- Forward cumulative log return target H5 — primary.
- Forward cumulative log return target H20 — secondary.
- H20 не может спасти провал H5.
- H1 не тестируется как отдельный target в этой постановке.

Forward target начинается с первого target return strictly after decision timestamp и включает ровно H наблюдаемых target returns. Проверять continuity segment на всём интервале; если недостаёт наблюдения или интервал пересекает недопустимый segment break, target invalid.

## 7. Walk-forward и inference

- Monthly expanding walk-forward.
- Minimum 756 complete training observations.
- Full purge по target-end date; train target interval не должен пересекать OOS decision/target interval.
- Сравнение только на matched OOS dates baseline vs extended.
- Primary metric: relative OOS MSE reduction.
- MDE: 1% relative OOS MSE reduction.
- Paired circular moving-block bootstrap: 9,999 replicates, block length 40, seed 29.
- Confirmatory family: три H5 теста P3-A/B/C, joint Holm FWER 5%.
- H20 secondary/exploratory; не спасает primary.
- Annual и five-year stability diagnostics; после statistical+MDE pass требуется temporal stability review.
- Все feature transformations, если появятся как необходимая техническая операция, fit только на train fold. В текущей спецификации стандартизация не требуется.

## 8. Verdict rule

**SURVIVED** только если:
1. OOS relative MSE reduction достигает заранее установленного MDE 1%;
2. paired inference и joint Holm-adjusted primary p-value проходят FWER 5%;
3. временная стабильность не показывает, что эффект является результатом единственного изолированного периода;
4. нет alignment/availability/target leakage нарушений.

Иначе **KILLED**. Отдельно указывать причину: отсутствие эффекта, отрицательный эффект, недостаточная мощность/валидные наблюдения или нарушение данных. Однако итоговый статус завершённой гипотезы остаётся бинарным; при невалидном запуске это не verdict, а требуется исправить run до тестирования.

## 9. Diagnostics / audit outputs

Для каждого relation:
- N total / train / matched OOS;
- source/target date coverage, observation age, skipped dates and reasons;
- baseline vs extended OOS MSE;
- relative MSE change;
- raw and adjusted p-values, bootstrap CI;
- H5 primary and H20 secondary results;
- annual/five-year stability;
- actual interval start/end and target-end date;
- reproducibility metadata: seed, block length, feature definitions, processed DB lineage.

## 10. Explicit exclusions

- No automatic search over pairs, lags, windows, horizons, model families or transformations.
- No rolling correlation feature or pair-spread strategy here; reserved for P5 classic economically motivated correlation pairs.
- No portfolio metrics, position sizing, strategy returns, or backtest.
- No causal claims based on predictive association.
- No resurrection of killed C1 under renamed features. Batch 3 is a distinct, pre-specified source-return incremental test with different relation set and targets; it must not be broadened into a general cross-market search.

## 11. Implementation order

1. Inspect Stage 0 processed-panel semantics for exact timestamps, source availability, target calendar and segment fields; reuse existing artifacts, do not repeat broad data audit.
2. Build common alignment/forward-target helpers with unit tests.
3. Build one fixed experiment runner over the three pre-registered relations.
4. Run data/coverage gate and publish diagnostics before inferential results.
5. Run primary OOS family and joint Holm finalize.
6. Publish per-relation results and consolidated Batch 3 report.

At the time this scope was frozen, no local test, data gate or model run had yet been executed. This statement is historical and is superseded by the completed user-run and reviewed result recorded in `reports/stage2_batch3_data_gate.md` and `reports/stage2_batch3_results.md`.


## Implementation handoff

Implementation entry point: `scripts.global_macro_research.stage2_batch3_relative_reaction`.
Focused readiness gate: `scripts.global_macro_research.stage2_batch3_data_gate`.
Unit tests: `scripts.global_macro_research.tests.test_stage2_batch3_relative_reaction`.
Run instructions: `scripts/global_macro_research/stage2_batch3_README.md`.

The implementation and focused tests are committed. The user subsequently ran the Data Gate (PASS) and experiment; the committed results report was reviewed. The assistant did not independently execute local tests or SQLite runs. Do not rerun this closed batch or treat the report as assistant-executed.
