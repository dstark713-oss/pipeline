> **Authoritative Stage 3 decision — 2026-12-16 (supersedes the 2026-12-15 C4/C5 order):** active engineering order is **C4 Marginal Tail Risk → H6 → C9**. C4 covers all ten tradable instruments, H5/H20 cumulative returns, conditional left VaR(5%) primary and ES(5%) secondary, using own-asset history only. Reuse EWMA(0.94), retain Gaussian GARCH and propose a Student-t GARCH variation; Quantile Regression and EVT/POT specifications await owner approval. C5 is deferred without a scientific KILLED verdict; no joint-tail design or compute is authorized. H2 is closed; C7 is deprioritized, not scientifically KILLED; C9 remains conceptually agreed but technically unfrozen. Details: [C4 Marginal Tail Risk design](../../designs/stage3_c4_marginal_tail_risk_design.md) and [Stage 3 engineering decision](../stage3_priority_decision_2026-12-15.md).

## Superseding decision — 2026-12-16: C4 Marginal Tail Risk / C5 deferred

This decision supersedes the earlier C4/C5-first plan in this document.

- Active C4 scope: **Marginal Tail Risk**, all ten tradable instruments, H5/H20 cumulative future returns, conditional 5% left VaR primary and ES secondary.
- C4 is now a predictive risk-model experiment, not the original descriptive drift/jump decomposition. Own-asset history only; no VIX/DXY/S&P500/Brent trigger set.
- Existing EWMA(0.94) is to be reused. Existing Gaussian GARCH(1,1) remains a baseline; a Student-t innovation variation is proposed.
- Quantile Regression and EVT/POT are model proposals awaiting owner approval. No implementation or experiment until the exact model specification is approved.
- C5 is deferred without a scientific KILLED verdict. No pair map, joint-tail model or compute is authorized. The Tail Risk Layer remains an architectural concept; only Marginal Tail Risk is active.
- Rationale: descriptive tail summaries do not provide a forecast target; Stage 2 weakened generic cross-market transmission priors; C5 lacks a sufficiently precise economic mechanism and incremental forecast target beyond marginal tail risk.
- Detailed design and model proposals: [C4 Marginal Tail Risk design](../../designs/stage3_c4_marginal_tail_risk_design.md).


> **Authoritative update 2026-12-15:** Stage 2 pool is consolidated across all three idea sources without author attribution. EXPECTED_TOOL_CONTRIBUTION is mandatory for every proposed H-module. The approved priority pool and exclusions are in [stage2_hypothesis_pool.md](../stage2_hypothesis_pool.md); Batch 1 scope and its data gate are in [stage2_batch1_scope.md](../stage2_batch1_scope.md). Older planning sections below are historical and are superseded wherever they conflict with this update.

# Stage 5 — согласованный план дальнейшей исследовательской работы

> **Актуальный статус на 2026-12-15 (заменяет устаревшие статусы ниже в исторических записях):** Stage 1 закрыт по проверенным гипотезам. Два вердикта: **SURVIVED** и **KILLED**. Выжили четыре: H3-A Logistic Regression, H3-B EWMA(0.94), H1 pooled inter-class RS20/H20 и H1 rates_fx RS20/H20. Убиты остальные проверенные гипотезы: pooled GARCH, HAR-RV, pooled ML LogReg/Ridge, intra-class RS equities/crypto/commodities, C1 в тестированной линейной спецификации и H4 CNY/RUB Momentum/LinReg/conditional-dependence/ARIMA. Следующий активный этап — **Stage 2: экономические межрыночные связи и состояния**, начиная с пользовательской H5. Для rates_fx остаётся простое правило RS20; ML-слой не разрабатывается.


**Дата фиксации:** 2026-12-10; уточнение C1 зафиксировано 2026-12-12  
**Исторический статус на момент первоначальной фиксации 2026-12-10; заменён актуальным статусом в блоке выше.**  
**Актуальная точка:** Stage 1 закрыт; четыре гипотезы SURVIVED. Следующий этап — Stage 2 / H5.

## Цель

Проверить авторские и независимые гипотезы для Global Macro Tool, сохраняя их самостоятельность и допуская отрицательный результат. В Tool переходят только гипотезы, выдержавшие собственные проверки. Одна-две выжившие гипотезы — полноценный исследовательский результат; количество выживших не является целевым показателем.

## Исследовательские пулы

Сохраняются отдельно, без преждевременного слияния:

- Research Agent: `stage5_hypothesis_map.md` — шесть гипотез по прогнозу волатильности, межрыночной передаче информации, условной ковариации, сырьевым связям, динамике CNY/RUB и маркерам рыночного состояния.
- Claude: `claude_independent_hypotheses.md` — десять независимых концепций C1–C10.
- Пользователь: H1–H6 в `user_authored_architecture.md` — Relative Strength; Ridge/Boosting для прогноза RS; волатильность; CNY/RUB; экономически обоснованные межрыночные отношения; единое пространство состояний.

Тематические пересечения могут помогать планировать последовательность, но не дают права автоматически объединять разные гипотезы или считать их независимыми подтверждениями.

## Этап 0. Единый исследовательский протокол — ЗАКРЫТ

Согласованный стандарт сохранён в [STAGE_0_RESEARCH_PROTOCOL.md](STAGE_0_RESEARCH_PROTOCOL.md). Он задаёт горизонты H1/H5/H20/H60, targets, ограничения признаков, baseline, walk-forward OOS, метрики, множественные проверки, рыночные состояния и отдельный Risk Module protocol.

Параметры, зависящие от конкретной гипотезы (окна, точные тесты, thresholds), фиксируются до соответствующего эксперимента. Они не блокируют закрытие Stage 0.

## Этап 1. Первые конкретные проверки — В РАБОТЕ

Очередность согласована; статусы ниже отражают актуальное состояние, а не первоначальный план:

1. Пользовательская H3 + гипотеза Research Agent по прогнозированию волатильности — завершена. H3-A: SURVIVED; H3-B: pooled GARCH не поддержан как универсальная спецификация, HAR-RV убит по прямому сравнению с EWMA, EWMA сохранён как рабочий estimator/benchmark.
2. Claude C1 + гипотеза Research Agent о межрыночной передаче информации — **ЗАКРЫТА 2026-12-14**. Stage A association-first и Stage B own-history vs extended Ridge завершены. Итог: **KILLED under tested linear incremental-prediction specification**. Исторические ассоциации не дали подтверждённого incremental OOS improvement по фиксированной primary family. Это не доказательство отсутствия любой передачи информации; причинность и нелинейные/условные связи не тестировались. Дизайны и отчёт: [C1 Stage A](../stage1_c1_association_design.md), [C1 Stage B](../stage1_c1_stage_b_ridge_design.md), [C1 report](../stage1_c1_stage_b_ridge_report.md). C1 не реанимировать перебором моделей или признаков.
3. Пользовательская H4 — CNY/RUB own-series dynamics — **ЗАКРЫТА 2026-12-14**. H4-A не прошла Momentum-20 и LinReg slope-60 OLS baseline; H4-A2 Ljung–Box full-sample significance не получила подтверждения при conditional sign-randomization sensitivity. Пользователь закрыл CNY/RUB ветку как dead. Не продолжать H4 и не реанимировать перебором.
4. Пользовательская H1 Relative Strength — **ТЕКУЩИЙ ФОКУС; дизайн согласован 2026-12-14**. Отдельные ветви Intra-class и Inter-class; сначала простой RS, затем только для выживших ветвей H2 ML challenger. Дизайн: `stage1_h1_relative_strength_design.md`. Реализация и эксперимент ещё не выполнены.

**C1 закрыта (2026-12-14):** Stage A обнаружила исторические монотонные ассоциации, но временная стабильность неоднородна; Stage B own-history Ridge vs extended Ridge не подтвердил incremental OOS improvement по фиксированной primary family (IMOEX/RGBI × H1/H5; все paired CI пересекают ноль, Holm p незначимы). Закрыть как **KILLED under tested linear incremental-prediction specification**. Не трактовать как доказательство отсутствия любой cross-market transmission; причинность, нелинейные/условные связи и иные механизмы не тестировались. Не реанимировать перебором моделей/предикторов. Артефакты: `stage1_c1_association_design.md`, `stage1_c1_stage_b_ridge_design.md`, `stage1_c1_stage_b_ridge_report.md`. Runtime tests не подтверждены ассистентом; scientific verdict основан на pushed user report, независимая воспроизводимость ограничена отсутствием committed raw outputs/run metadata.

**Историческая запись первоначального плана H1 (до завершения pooled и intra-class RS экспериментов):** этот фокус закрыт. Актуальные вердикты и следующий этап указаны в статусном блоке в начале документа.

**Результат этапа:** OOS-оценки кандидатов на alpha и risk, включая отрицательные результаты.

## Этап 2. Экономические отношения и состояния

Исследовать отдельными постановками:

- Пользовательская H5 — заранее обоснованные экономические межрыночные связи.
- Claude C2 — тип/состав шока.
- Claude C3 — декомпозиция российских активов на валютный и рыночный каналы.
- Claude C6 — пороговая передача информации.
- Research Agent — условная ковариация и зависимость активов.

Не превращать это в перебор всех пар инструментов. Разделять наличие связи, изменение связи по состояниям и возможность извлечь из неё прогнозируемую инвестиционную возможность.

**Результат этапа:** проверенные механизмы передачи информации и кандидаты на state/risk-модули.

## Этап 3. Более сложные представления рынка

После базовых проверок исследовать:

- Пользовательская H6 — единое пространство состояний.
- Пользовательская H2 — Ridge/Boosting для прогноза будущего RS.
- Claude C9 — факторная декомпозиция.
- Claude C4/C5 — скачки и совместные хвосты.
- Claude C7 — криптовалюта как индикатор информации выходных.

H6 не ставится первой, поскольку может поглотить множество других исследовательских вопросов и усложнить интерпретацию результата. H2 проверяется после базовой H1: сначала устанавливается, есть ли устойчивый эффект RS, затем — может ли модель прогнозировать его будущую динамику.

Для редких событий и коротких подвыборок сначала оценивать статистическую мощность. Идеи с ограниченной мощностью сохранять, но не выдавать отсутствие подтверждения за доказательство отсутствия механизма.

**Результат этапа:** оценка того, добавляют ли более сложные представления информацию сверх простых моделей.

## Этап 4. Сборка Global Macro Tool

Только после проверки гипотез:

1. Выжившие H-модули формируют стандартизированные OOS-выходы.
2. Selector ранжирует инвестиционные возможности и отбирает инструменты.
3. Sizing распределяет капитал прозрачным математическим способом с учётом ожидаемой доходности, риска, ковариации и оборота.
4. Виртуальный портфель сохраняет состояние между запусками и формирует рекомендации/отчёт.

Selector и Sizing тестируются отдельно и в составе всей системы. Проверяется, не уничтожает ли портфельный слой преимущество отдельных гипотез. Отбор не должен сводиться к индивидуальному рейтингу доходности: важен также вклад инструмента в совместный портфель.

## Зафиксированные архитектурные ограничения

- Торгуемая вселенная текущей версии: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI, CNY/RUB.
- В виртуальном портфеле одновременно допускается не более пяти инструментов. Пять — заранее заданный верхний лимит концентрации, не оптимизируемый гиперпараметр.
- Нет обязательного минимума позиций: допустимы 0–5 позиций в зависимости от качества возможностей.
- На старте Selector — Ridge/Elastic Net baseline; Random Forest/boosting — challenger при доказуемом OOS улучшении.
- Sizing на старте — прозрачный оптимизационный слой, не PPO/RL и не black-box модель предсказания весов.
- LSTM и Transformer не входят в базовый дизайн.
- Никакого автоматического исполнения через брокера. Tool формирует собственный виртуальный портфель и рекомендации; реальные решения остаются за пользователем.
- Сырьевые ряды Brent/Copper сохраняют ограничение VENDOR_CONTINUOUS_ASSUMPTION: результаты не доказывают исполнимую доходность конкретного фьючерсного контракта.

## Критерии исхода каждой гипотезы

1. **Выжила:** устойчивый OOS-информационный вклад после необходимых проверок; можно рассматривать допуск в Tool.
2. **SURVIVED:** работает только на конкретном инструменте, горизонте или состоянии; сохраняется с явной областью применимости.
3. **Убита:** не проходит заранее установленные критерии; причина фиксируется, бесконечная реанимация перебором запрещена.

## Текущая точка остановки

Stage 0, Stage 4 EDA и Stage 1 по проверенным гипотезам закрыты. Четыре выжившие гипотезы: H3-A Logistic Regression, H3-B EWMA(0.94), H1 pooled inter-class RS20/H20 и H1 rates_fx RS20/H20. Остальные проверенные гипотезы убиты. Следующая работа — Stage 2, начиная с пользовательской H5: экономически обоснованные межрыночные отношения. Не возвращаться к закрытым веткам без выявленной конкретной методологической ошибки и отдельного решения.


## 2026-12-12 — Уточнение реализуемости Claude C1

Исходная формулировка C1 предполагала проверку overnight gap и intraday reaction. При этом исследовательская база уже была известна как дневная; внутридневных датасетов в текущем контуре нет. Эта несовместимость должна была быть выявлена до согласования эксперимента.

**Разбор ответственности:** Claude предложил привлекательную гипотезу без достаточной привязки к доступной частоте данных; Research Agent поддержал её; архитектор не проверил реализуемость относительно известной структуры датасета. Все три уровня допустили одну и ту же методологическую ошибку: привлекательность гипотезы была принята за достаточное основание для включения её в план.

**Решение:** не имитировать проверку гэпа/intraday на дневных данных и не проводить повторный общий аудит. Сохранить C1 на месте №2 Этапа 1, но перевести его в реализуемую дневную лаговую постановку. Конкретный дизайн должен быть отдельным артефактом и согласован до реализации. Это ограниченный тест добавочной предсказательной информации, не замена пользовательской H5 и не перенос Этапа 2 в Этап 1.

**Ограничение на аудит:** общий audit sprint не повторяется. Разрешён только один узкий scientific check, необходимый для конкретной гипотезы, выполненный одним проходом в одном скрипте. Никаких повторных полных аудитов датасета на каждом этапе.


## 2026-12-14 — синхронизация статусов после закрытия C1

Все упоминания C1 выше имеют исторический статус и не означают активную задачу. C1 Stage A и Stage B завершены; дальнейший перебор по C1 не планируется. Следующий кандидат — H4 CNY/RUB, дизайн ожидает явного согласования. Нелинейные/условные характеристики движения (автокорреляция, чистота направленного пути, режим волатильности) обсуждаются как возможное продолжение H4 после простого трендового baseline; это пока не утверждённая спецификация.


## 2026-12-14 — H4-A approved and implemented

Пользователь утвердил первый блок H4. Momentum-20 и LinReg slope-60 реализованы как независимые feature modules; каждый проверяется отдельной однофакторной OLS-моделью. H20 — primary target, H5/H60 — secondary. Baselines: zero и expanding historical mean. Monthly expanding WF, min 756 train rows, purge forward labels, paired MSE block bootstrap 9,999 × block 40, Holm family 4 на H20. Подробный frozen design: docs/research/global_macro_trading/reports/stage1_h4_a_trend_design.md.

Исторический implementation checkpoint; superseded by the H4-A result closure below. User-run report has since been reviewed. Unit-test execution remains unverified; machine-readable outputs were not pushed. H4-B remains unapproved and unimplemented.


## 2026-12-14 — H4-A result closure

H4-A closed as **KILLED under the tested Momentum-20 and LinReg-slope-60 one-feature OLS specifications**. Both models had worse point MSE than zero and expanding-mean baselines at primary H20; all four Holm-adjusted primary comparisons were nonsignificant. Report: `docs/research/global_macro_trading/reports/stage1_h4_a_trend_report.md`, user-run and reviewed. Machine-readable outputs were not pushed; local test execution remains unverified.

Possible next diagnostic, pending approval: indicator-free autocorrelation of CNY/RUB log returns, with a small preregistered lag family and annual stability checks. Do not use price levels. Volatility clustering in absolute/squared returns is a separate hypothesis. This diagnostic is not yet approved for implementation and does not authorize an AR strategy or H4-B.


## 2026-12-14 — H1 Relative Strength design approved

Пользователь согласовал отдельный дизайн H1 RS. Intra-class и Inter-class рассматриваются как самостоятельные ветви. Сначала проходит простой RS gate; H2 Ridge/Elastic Net challenger допускается только для ветви, которая пережила простой OOS-тест. Сырые корреляции между ветвями не являются достаточным правилом выбора: после независимых проверок требуется matched-OOS тест добавочной совместной ценности.

Frozen design: `docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md`. RS-20 — основной lookback, RS-60 — secondary; H5 — primary target horizon, H20 — secondary. Intra-class groups: equities (IMOEX, Nasdaq 100, S&P 500), crypto (BTC, ETH), commodities (Brent, Copper, Gold); RGBI и CNY/RUB — singleton. Inter-class ranking uses the full ten-instrument universe. Crypto's two-member rank is descriptive pairwise ordering only, not comparable to Rank IC for larger groups. No code, tests or local experiment were run in this commit.


## 2026-12-14 — H4 ARIMA recovery and H1 pooled ML feature freeze proposal

- User identified omitted ARIMA candidate in authorial H4 CNY/RUB. Stage-4 EDA reviewed: signed-return ACF is small (CNY/RUB max listed 0.0778 at lag 2), while absolute/squared-return dependence is materially stronger; prior conditional sign-randomization Ljung–Box sensitivity did not reject. ARIMA is a low-prior but legitimate, bounded forecast test, not supported by LB.
- Proposed design: ARIMA(p,0,q), p/q≤1, train-fold AIC selection over four tiny specs, return series (not price), H5 primary/H20 secondary, expanding WF, comparison with zero, expanding mean and previously tested Momentum-20/LinReg-slope-60. Design file `stage1_h4_cnyrub_arima_design.md`; no run.
- H1 pooled ML EDA pass supports restraint: initial feature pack only cross-sectional RS20_rank and RS60_rank from frozen H1 hypothesis/design. Strong |r|/r² ACF is volatility-state evidence, not justification as directional relative-return features; weak signed-return ACF does not justify RS5/raw-lag expansion. Logistic top-half classifier primary; Ridge continuous-rank challenger. Design `stage1_h1_pooled_ml_design.md`; no implementation/run.
- Intra-class ML remains separate and deferred; no class-specific rescue model authorized.


## 2026-12-14 — ARIMA CNY/RUB settings frozen

User confirmed the omitted ARIMA test is restricted to CNY/RUB: expanding WF, monthly refit, five-year pretraining, H5/H20. Inference delegated to assistant and frozen in `stage1_h4_cnyrub_arima_design.md`: paired circular moving-block bootstrap, 20-origin blocks, 9,999 reps, fixed seed, Holm over ten comparisons (five baselines × two horizons). Random forecast baseline included but treated as sanity check; substantive edge must beat zero and expanding mean. Practical error effect reported as ΔMSE and relative reduction with CI, not an arbitrary absolute cutoff. Predictive time-series correlation >.02, adjusted p<.05, annual robustness allows isolated bad years but rejects clear monotonic deterioration. No implementation/run.


## 2026-12-14 — H4 CNY/RUB ARIMA implementation

ARIMA is now implemented as a bounded CNY/RUB-only Stage-1 test. Frozen protocol remains unchanged: expanding WF, five-year pretraining, monthly refit, H5/H20, four train-only AIC candidates. Existing H4-A Momentum-20 and LinReg-slope-60 forecasts are reused as matched OOS comparators. Zero, expanding mean and train-only random expected-loss baselines complete the fixed five-baseline family.

Code/test paths and local run commands are documented in scripts/global_macro_research/README.md. Main entry point: python -m scripts.global_macro_research.h4_arima_cnyrub. Unit tests: python -m unittest scripts.global_macro_research.tests.test_h4_arima_cnyrub -v. Outputs go to data/gm_dataset/h4_arima_cnyrub/ and the generated review report to docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_report.md.

Status: implementation and synthetic tests committed; local tests and SQLite run not executed by assistant. Await user-run report before interpreting results.
