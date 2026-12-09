# Журнал количественного исследования

**Состояние на:** 2026-12-06  
**Назначение:** единая хронология исследовательских вопросов, экспериментов, результатов и решений в `pipeline`. Это журнал выводов, а не каталог каждого технического коммита. Подробные спецификации, отчёты и исходный код остаются в профильных папках и указаны ссылками.

## Как читать доказательства

- **Описательная статистика** показывает свойства выборки, но сама по себе не подтверждает прогноз.
- **Статистическая поддержка** относится к заранее заданной метрике, горизонту, выборке и семейству тестов. Она не равна экономической ценности.
- **Портфельный тест** относится только к зафиксированным правилам формирования, исполнения, удержания и издержкам.
- **Исторический OOS** не означает независимую нетронутую репликацию, если данные или результаты уже изучались при разработке.
- Результаты, выполненные пользователем локально, отмечаются как пользовательский запуск. Просмотр кода и отчёта агентом не означает повторного запуска.
- Скорректированные цены в текущем наборе не гарантируют полный total return с реинвестированием денежных дивидендов.

## 1. Данные и EDA

### 1.1. Исторический рынок и PIT-панель

Исследовательская база построена вокруг MOEX common shares и point-in-time TOP50 по денежному обороту. Состав TOP50 реконструируется на каждую дату по скользящему 60-сессионному VALUE, с лагом в одну сессию. Это принципиально: нельзя выбирать сегодняшние ликвидные бумаги и подставлять их в прошлое.

В текущем наборе:
- PIT-панель покрывает 2005 год и последующие сессии;
- состав включает до 50 бумаг, но в ранние годы меньше;
- сырые и скорректированные наблюдения хранятся отдельно;
- цены не forward-fill'ятся, отсутствующие бары не синтезируются;
- TQBR/EQBR оборот агрегируется, OHLC выбирается с одного валидного борда;
- корпоративные действия применяются только по подтверждённым событиям.

Детали источников, схемы и ограничений набора зафиксированы в коде dataset pipeline и в компактном контексте Research Agent.

### 1.2. EDA2: распределения, временная зависимость и структура рынка

EDA2 завершена. Это описательное исследование, без прогнозных моделей и торговых правил.

Ключевые наблюдения:
- Абсолютные доходности имеют заметную временную зависимость: доля бумаг со значимой автокорреляцией после BH-коррекции составляла примерно 96.9–97.9% в зависимости от максимального лага; для квадратов доходностей 85.4–88.5%. Доходности в уровнях заметно менее устойчивы.
- Медианная лаг-1 ACF индивидуальных абсолютных доходностей около 0.253. Это согласуется с кластеризацией волатильности.
- Поперечный масштаб/разброс меняется во времени и демонстрирует персистентность. ACF cross-sectional MAD: 0.55 на лаге 1, 0.47 на лаге 5, 0.32 на лаге 20.
- Доли положительных и отрицательных доходностей почти не имеют автокорреляции на коротких лагах: примерно от -0.012 до +0.019.
- Медианная pooled pairwise корреляция около 0.24–0.25, но измерено лишь 5,390 из 22,791 возможных пар. Это не временная модель системной зависимости.
- Концентрация денежного оборота в TOP50 высока: средняя доля TOP-5 около 70.05%, TOP-10 около 84.40%; средняя HHI по объёму около 0.3419.
- Состав PIT TOP50 меняется: медианная длительность завершённых spell членства снижается от 236 сессий в когорте 2005–2012 до 24.5 в 2013–2019 и 13 в 2020–2026. Это описательная статистика с цензурированием, не прогноз.

**Вывод EDA2:** рынок имеет выраженную персистентность масштаба/волатильности и неоднородность состава/активности. Это основания для гипотез, а не доказательство направленного сигнала.

Основной источник: `docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`.

## 2. Гипотезы первого исследовательского цикла

### 2.1. DM-001: устойчивость относительной доходности

Вопрос: содержит ли прошлая относительная доходность информацию о будущей относительной доходности внутри PIT TOP50?

Проверялись окна формирования 20/60/120/240 и горизонты 5/20/60; первичная семья включала 24 сравнения, с BH-коррекцией. В пользовательском запуске семь комбинаций прошли совместный gate Rank IC и Q5–Q1 spread:

| Окно формирования / горизонт | Mean Rank IC | Q5–Q1 spread | BH q для Rank IC / spread |
|---|---:|---:|---:|
| 20 / 20 | 0.0314 | 0.901% | 0.0093 / 0.0101 |
| 120 / 5 | 0.0282 | 0.343% | 0.0025 / 0.0092 |
| 120 / 20 | 0.0430 | 1.290% | 0.0101 / 0.0093 |
| 120 / 60 | 0.0746 | 3.268% | 0.0047 / 0.0093 |
| 240 / 5 | 0.0444 | 0.464% | 0.000013 / 0.000146 |
| 240 / 20 | 0.0713 | 1.852% | 0.000041 / 0.000146 |
| 240 / 60 | 0.1074 | 5.297% | 0.000146 / 0.000146 |

Окно 240 было наиболее устойчивым в трёх широких периодах, но spread 240/60 снизился примерно с 8.20% в 2005–2012 до 4.05% в 2020–2026. Контрольные регрессии оставались положительными при включении доступных beta/volatility/VALUE контролей, но исторические PIT sector и capitalization controls отсутствовали.

**Решение:** сохранить RS 240/60 как замороженный исследовательский benchmark, не считать его доказанной net-alpha стратегией. Результат ограничен PIT TOP50, не включает издержки и полный total return.

Отчёты: `docs/research/hypothesis_research/results/dm001/`.

### 2.2. RC-001: волатильность и риск-контроль

Part 1 выявила сильную cross-sectional регулярность ранжирования будущей относительной волатильности: средние Rank IC около 0.337–0.496 в девяти сочетаниях окон/горизонтов, с положительными bootstrap-интервалами и BH-значимостью. Это не абсолютный прогноз волатильности и не торговая модель.

Part 2 проверяла исторические портфельные варианты с исключением наиболее волатильных бумаг. Для H20 базовый RS TOP10 имел CAGR 3.34%, волатильность 25.85%, MDD -79.91%. Исключение верхних 20% RV с удержанием освободившегося капитала в нулевой доходности cash дало CAGR 4.68%, vol 18.81%, MDD -68.30%; исключение верхних 40% дало CAGR 3.62%, vol 13.02%, MDD -52.07%.

Но это были gross-диагностики без издержек и доходности cash; не было статистического теста различий портфельных метрик. Часть эффекта объясняется меньшей экспозицией. 60-сессионный proxy для терминального исчезновения мог ошибочно классифицировать длительные приостановки.

**Решение:** не превращать это в готовое правило аллокации. Сохранить как исследование риска, не как доказательство альфы.

Отчёты: `docs/research/hypothesis_research/results/rc001/`.

### 2.3. DM-002: необычная торговая активность

Проверялась робастно нормированная аномальность VALUE относительно собственной истории инструмента с контролями прошлой доходности, RV60 и ликвидности.

На полном периоде Rank IC был мал и незначим:
- H5: 0.00660, BH q=0.2017;
- H20: 0.00931, BH q=0.2017;
- H60: 0.00854, BH q=0.3187.

В диагностике по периодам средний Rank IC стал отрицательным в 2020–2026 на всех горизонтах (примерно -0.023…-0.033). Устойчивого incremental signal не обнаружено.

**Решение:** DM-002 не поддержана; не реанимировать без новой экономической гипотезы.

Отчёт: `docs/research/hypothesis_research/results/dm002/DM002_PART1_REPORT.md`.

## 3. Замороженный benchmark RS 240/60

Отдельный falsification-run сравнил TOP10 по относительной доходности за 240 сессий с matched random TOP10 на 4,010 валидных датах.

- Среднее преимущество: +0.013574 log-return units, около 135.74 bp на 60-сессионном outcome.
- HAC/Newey–West, lag 299: SE 0.003900, p=0.000501.
- Circular block-bootstrap 95% CI, block 300: [0.005340, 0.020736].
- Доля дат с положительным преимуществом: 63.3%.

Это историческое свидетельство селекторного преимущества, но не независимая репликация: параметры 240/60 выбраны после предыдущего исследования DM-001. Нет комиссий, проскальзывания, capacity и дивидендного total return.

Отчёт: `docs/research/models/results/rs_selector/RS_SELECTOR_FALSIFICATION_REPORT.md`.

## 4. Модельный цикл: селектор, режимы, направление

### 4.1. Level 1: Target B + Ridge H20

Выполнены этапы формирования таргетов, десяти признаков, walk-forward folds, обучения и dependence-aware inference. Stage 4 показал, что преимущество Ridge над RS заметнее в верхней части ранжирования, чем по всей cross-section; H5 был слабее. Stage 5 зафиксировал один поддержанный вариант:

| Показатель | Результат |
|---|---:|
| Сравнение | Target B + Ridge H20 против frozen RS 240/60 |
| Парные OOS даты | 1,904 |
| Средняя разница Top-10 lift | +0.016532 |
| HAC(299) 95% CI | [+0.007933, +0.025130] |
| Raw p | 0.000167706 |
| Holm p по 18 selector comparisons | 0.00301871 |
| Положительные folds | 4/4 |
| Leave-one-fold-out | все положительные |

H60 имел положительный mean delta +0.016653, но не прошёл Holm gate (adjusted p=0.500416). Ни одно семейство признаков не прошло 72-test Holm gate для incremental contribution.

**Интерпретация:** Target B + Ridge H20 поддержан как cross-sectional selector относительно frozen RS. Это не абсолютный прогноз доходности, не причинная модель и не торговая стратегия.

Отчёт: `docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md`.

### 4.2. Level 2: Breadth × Dispersion

Проверялось, различаются ли будущие доходности фиксированной PIT TOP50 когорты между четырьмя режимами. Omnibus Wald tests не прошли Holm correction ни на одном горизонте:

| Горизонт | Дат | Raw p | Holm p |
|---|---:|---:|---:|
| H5 | 4,912 | 0.3593 | 0.9188 |
| H20 | 4,868 | 0.6940 | 0.9188 |
| H60 | 4,772 | 0.3063 | 0.9188 |

**Решение:** этот режимный классификатор не поддержан. Это не тест качества селектора и не доказательство отсутствия любой режимной информации.

Отчёт: `docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md`.

### 4.3. Panel-direction ML: закрытая ветка

Проверены 36 frozen comparisons: 2 алгоритма × 6 feature specifications × 3 горизонта; 98,124 OOS prediction rows. Основная метрика Brier Skill против fold-specific matured-training prevalence baseline. Ни один кандидат не прошёл predeclared gate; все Holm-adjusted p-values равны 1.0.

Наименее слабый вариант: Logistic Regression / Core+B20 / H5, BSS +0.00075, но HAC(59) 95% lower bound -0.00397, raw p=0.46535, только 2/5 положительных folds. Остальные кандидаты имели отрицательный Brier Skill; Gradient Boosting уступил prevalence baseline.

**Решение:** ML-ветка закрыта без тюнинга и rescue-поиска. Положительные диагностические метрики против более слабого baseline не меняют основной вывод.

Отчёт: `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`.

### 4.4. Trend × Volatility Gate: закрытая простая гипотеза

После закрытия ML была заранее зафиксирована одна простая проверка: Risk-on при положительном compounded trend20 и V20/V60 не выше предыдущего 756-сессионного q80; outcome H20.

- 2,126 валидных state/outcome наблюдений.
- Risk-on 1,007; Risk-off 1,119.
- Разница средних Risk-on minus Risk-off: +0.0061695.
- HAC(59) 95% CI: [-0.0086016, +0.0209406], one-sided p=0.2065.
- Bootstrap интервалы для block 60/120/240 пересекали ноль.
- Хронологическая и leave-one-period-out устойчивость не прошла.

**Решение:** гипотеза закрыта. Не подбирать HMM/PCA, другие пороги или if-else правила для спасения этого результата.

Отчёт: `docs/research/models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`.

## 5. Прямой портфельный тест Ridge H20

Пользователь утвердил отдельный портфельный тест, чтобы измерить риск поддержанного селектора без режимного overlay. Использовались OOS predictions wf1–wf4, 1,904 signal dates с 2016-01-13 по 2024-10-10; final lockbox исключён.

Механика: сигнал на закрытии, исполнение на следующем adjusted open; 20 перекрывающихся buy-and-hold vintages, каждый до 1/20 NAV, удержание 20 open-to-open интервалов. Сравнение с matched frozen RS TOP10 и equal-weight PIT TOP50. Издержки 0/5/10/25/50 bps на сторону, cash return 0.

При 10 bps на сторону:

| Метрика | Ridge TOP10 | Frozen RS TOP10 | PIT TOP50 |
|---|---:|---:|---:|
| CAGR | 17.59% | 15.76% | 7.12% |
| Annualized volatility | 17.37% | 19.68% | 14.88% |
| Sharpe, rf=0 | 1.0203 | 0.8426 | 0.5371 |
| Maximum drawdown | -31.61% | -35.31% | -31.83% |
| Worst session | -8.24% | -9.06% | -9.65% |

Чувствительность Ridge CAGR: 18.43% gross; 17.59% при 10 bps; 14.31% при 50 bps. При 10 bps worst 20-session return -27.71%, worst 60-session return -28.30%.

**Вывод:** в зафиксированной исторической механике Ridge TOP10 обогнал оба сравнения по CAGR и имел меньшую волатильность/просадку, чем matched RS TOP10. Но просадка около 32% и тяжёлые хвостовые потери остаются. Это не гарантия live результата.

Ограничения: adjusted prices не реинвестируют cash dividends; нет market impact, налогов, capacity и доходности cash; метрики рассчитаны open-to-open без intraday drawdown; это исторический OOS по folds, но не независимая нетронутая репликация. В отчёте остаётся диагностический вопрос по концентрации, который пользователь решил не продолжать исследовать. Доходностные и риск-метрики от этой диагностики не зависят.

Отчёт и дизайн:
- `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md`
- `docs/research/models/RIDGE_H20_PORTFOLIO_TEST_DESIGN_01.md`

## 6. Операционный инструмент текущих сигналов

Реализован one-click инструмент, который ежедневно строит RS 240/60 TOP10 и Ridge Target B/H20 TOP10 на актуальном PIT-срезе. Ridge переобучается на всех complete-case Target B labels, чьи H20 endpoints строго раньше даты сигнала. Оба источника используют одинаковый complete-case cohort.

Важная поправка мониторинга: свежесть исторического OOS parquet отделена от здоровья текущего сигнала. OOS старше 365 дней получает статус STALE, но не должен автоматически переводить свежепереобученный Ridge в DEGRADED. Свежая парная OOS деградация по обоим окнам 63/126 по-прежнему может ухудшить статус Ridge.

Код:
- `scripts/tools/01_rs_ru_stocks/run.py`
- `scripts/tools/01_rs_ru_stocks/orchestrator.py`
- `scripts/tools/01_rs_ru_stocks/signals.py`
- `scripts/tools/01_rs_ru_stocks/degradation.py`
- `scripts/tools/01_rs_ru_stocks/tests/test_core.py`

Документация: `docs/tools/rs_ru_stocks/README.md`. Последний опубликованный user-run report: `docs/tools/rs_ru_stocks/latest.md` (signal date 2026-12-05). Код после исправления stale OOS monitor закоммичен; локальные unit tests и полный запуск агент самостоятельно не выполнял.

## 7. Текущий вывод и границы

1. **Поддержано как селектор:** Target B + Ridge H20 относительно frozen RS 240/60.
2. **Исторически перспективно, но ограничено:** прямой портфельный тест Ridge TOP10 показал сильные результаты при заданных допущениях, однако существенный drawdown и неполный учет издержек/дивидендов не позволяют считать его production strategy.
3. **Закрыто:** DM-002, RV60 sizing как улучшение эффективности капитала, Layer 2 Breadth × Dispersion, panel-direction ML и Trend × Volatility Gate.
4. **Не доказано:** устойчивое превосходство Ridge в независимой будущей выборке, net profitability после реальных торговых издержек и полная пригодность для live deployment.
5. **Активный операционный объект:** генератор текущих RS/Ridge сигналов и корректная интерпретация его статусов.
6. Новая исследовательская ветка не выбрана. Не запускать новую модельную/режимную ветку автоматически: сначала сформулировать экономический вопрос и критерий, который реально меняет решение.

## Ссылки на основные спецификации и результаты

- [DM-001 report](hypothesis_research/results/dm001/DM001_RESEARCH_REPORT.md)
- [DM-002 report](hypothesis_research/results/dm002/DM002_PART1_REPORT.md)
- [RC-001 portfolio report](hypothesis_research/results/rc001/RC001_PART2_REPORT.md)
- [RS selector falsification](models/results/rs_selector/RS_SELECTOR_FALSIFICATION_REPORT.md)
- [Level 1 Stage 5 inference](models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md)
- [Level 2 regime review](models/results/stock_picking/LEVEL2_REGIME_REVIEW.md)
- [Panel-direction Stage 5](models/results/panel_direction/PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md)
- [Trend × Volatility Gate](models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md)
- [Ridge portfolio test](models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md)


## 8. Data-quality incident: unadjusted T reverse split (2026-12-07)

The T historical price series used in the portfolio/risk review contains an unadjusted reverse split. The resulting return and drawdown metrics are invalid and must not be interpreted as genuine market performance. The user identified the corporate action; the research process failed to detect it before the series entered downstream diagnostics.

- Status: incident documented; **no data correction, rerun or code change authorized in this sprint**.
- Root cause for why the corporate action escaped detection: unknown. Do not invent an explanation.
- Until the user explicitly reopens the issue, quarantine T-specific return/drawdown conclusions from investment decisions. Do not infer that this incident invalidates unrelated tickers' metrics.
- The completed RS validation is not rerun. Ridge OOS, model, features and monitoring remain unchanged.

This entry records a process failure, not a new research hypothesis or a request to repair the pipeline.


## 2026-12-09 — H4/H5/H6 combined runner: first-run defect and correction

The user approved one combined implementation of H4 (Ridge H20 volatility overlay), H5 (cross-asset macro stress state) and H6 (BTC/ETH incremental lead-lag). The runner and design contract are in `scripts/portfolio/run_three_hypotheses.py` and `docs/portfolio/THREE_HYPOTHESES_DESIGN_2026-12-09.md`. The user explicitly authorized including all Ridge folds, including consuming `final_lockbox`; it must no longer be described as untouched validation.

The user's first local run stopped before producing research results:

`AttributeError: 'DataFrame' object has no attribute 'exposure'`

Root cause: H4's vectorized daily aggregation stored `n_kept` but not the derived `exposure` field, while the fold summary still calculated `mean_exposure` from `z.exposure`. Corrected the runner by deriving `exposure = n_kept / 10` after the grouped aggregation and using the same vectorized exposure for residual SBMM cash. Added a unit regression test for exposure values at 10/8/5/0 retained names.

Commits:
- Runner correction: `2ad33824574479abd59f29080421d5f7d0f52a8b`
- Regression test: `2120c9627f5ae4ab92410b9bb547fed9292e6662`

The code fix has been inspected in GitHub. No local unit tests or full data run have been executed by the agent. The initial run is invalid/blocked and provides no empirical evidence for H4/H5/H6. User must pull, run `python -m unittest scripts.portfolio.test_three_hypotheses -v`, then `python scripts/portfolio/run_three_hypotheses.py`; inspect the next output before drawing any research conclusion.


## 2026-12-09 — Second H4/H5/H6 runner blocker: wrong SQLite schema

The second local run failed in H5/H6 with `no such table: observations`. The code opened `global_macro_decision_panel.sqlite` but queried `observations`, which belongs to the separate processed source database. This was an implementation mismatch, not a missing user data file.

Corrected lag construction to read `features` from the decision panel (`source_observation_date`, `feature_change_start_date`, `feature_return`, `feature_yield_change_bps`). Continuity is reconstructed by requiring each change interval to start at the immediately preceding observed close. The unit fixture now uses the actual decision-panel schema and includes a continuity-break case.

Commits: runner `f8ad7d44b31d43e77bbac6ee4ce11c30eae17b07`; initial test `bedb9668baba1c71a97eac0bf2baa154442752a3`; continuity test extension `8721f22e2d67647aab952e3b5e00f21e9d8e8a91`.

The run is blocked and yields no H4/H5/H6 empirical results. Agent did not execute local tests or the full run. Next step is to pull, run the focused unittest, then rerun the combined runner.


## 2026-12-09 — Third H4/H5/H6 debug: test fixture was inconsistent

The user's focused test run showed 4/5 tests passing; the lag test failed because the expected .04 observation was not present in the fixture. The attempted extension had duplicated source observation date 2020-01-04 rather than inserting a new observation date. This created a test-data defect, not a meaningful result about the actual dataset.

Corrected the fixture to use unique dates, with a null feature at 2020-01-05 marking a continuity break and .04 for the 2020-01-05→2020-01-06 interval. The test decision date is 2020-01-08, strictly after the latest source observation. It now asserts lag 1 .04, lag 2 null, and lag 3 null to ensure no lag crosses the break into the earlier .03 observation.

Commits: c10b097b621d25dea612bcc9204b41d470952d29 and 19d12ff9a253d1fbc6f919c7e34678a57b40be2f. Agent has not executed tests locally; rerun the focused test suite after pulling.
