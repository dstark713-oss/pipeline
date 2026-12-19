> **Current superseding status — 2026-12-19:** C4.4 OOS has completed and the report is reviewed. The C4.4 formal challenger family produced 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT under its frozen two-baseline gates. The owner decision is: EWMA-Gaussian SURVIVED as the sole retained C4 VaR candidate; POT-GPD is KILLED for admission because matched positive cells have paired intervals crossing zero and no Holm significance; Gaussian GARCH, Student-t GARCH and current QR are KILLED. No model is promoted to Selector. C5 remains deferred without a scientific verdict. **Next active workstream: H6 design compilation → C9.** Independent ChatGPT design and Qwen design prompt are committed; the user's design is pending. No tests or implementation are authorized until the three designs are compiled and approved. See [C4.4 OOS report](stage3_c4_4_oos_report.md) and [Research Agent current state](../../../../llm_memory/research_agent/CURRENT_STATE.md). The decision history below is preserved as historical context and is superseded wherever it conflicts with this update.

# Stage 3 — инженерная очередность и практическая ценность

## Superseding decision — 2026-12-16: C4 Marginal Tail Risk / C5 deferred

This decision supersedes the earlier C4/C5-first plan in this document.

- Active C4 scope: **Marginal Tail Risk**, all ten tradable instruments, H5/H20 cumulative future returns, conditional 5% left VaR primary and ES secondary.
- C4 is now a predictive risk-model experiment, not the original descriptive drift/jump decomposition. Own-asset history only; no VIX/DXY/S&P500/Brent trigger set.
- Owner approved the complete C4 model set on 2026-12-16: EWMA-Gaussian, existing Gaussian GARCH(1,1), pooled Student-t GARCH(1,1) with shared nu>2, per-asset/horizon Quantile Regression with three fixed own-history features, and per-asset/horizon POT-GPD.
- POT uses a fixed 90th-percentile threshold calculated separately inside each admissible training fold; exceedance probability, GPD shape xi and scale beta are also estimated on train only. Target-end purge and origin-specific causal EWMA scaling prevent look-ahead.
- Staged implementation is authorized: C4.0 audit/feasibility → baseline adapters → Student-t GARCH → QR/POT → pre-frozen OOS experiment. OOS remains gated until comparison family, practical-effect criterion, Monte Carlo settings and dependence-aware bootstrap settings are frozen.
- C5 is deferred without a scientific KILLED verdict. No pair map, joint-tail model or compute is authorized. The Tail Risk Layer remains an architectural concept; only Marginal Tail Risk is active.
- Rationale: descriptive tail summaries do not provide a forecast target; Stage 2 weakened generic cross-market transmission priors; C5 lacks a sufficiently precise economic mechanism and incremental forecast target beyond marginal tail risk.
- Detailed design and model proposals: [C4 Marginal Tail Risk design](../designs/stage3_c4_marginal_tail_risk_design.md).


**Дата исходного решения:** 2026-12-15; superseding C4 approval: 2026-12-16.  
**Статус:** Stage 3 order remains C4 → H6 → C9. C4 design and all five model specifications are frozen / owner-approved; staged implementation is authorized. At this update, code, tests, Data Gate and experiments have not yet been run.

## Финальный порядок

1. **C4/C5 — сначала.**
2. **H6 — после C4/C5.**
3. **C9 — последней.**

Это инженерное решение Research Agent, а не ранжирование по интересу. C4/C5 ведутся как два самостоятельных пакета. Внутри пакета сначала выполнить узкий feasibility/power gate C4, затем C5. Если C4 не имеет достаточной событийной мощности, закрыть или отложить только его, не блокируя C5.

## Практическая ценность C4

Исходная гипотеза: отдельно описать обычный дрейф и редкие крупные скачки для RGBI, CNY/RUB и IMOEX. Это не momentum и не обычный прогноз волатильности.

**Ожидаемый выход для системы:**
- ex-ante вероятность / интенсивность крупного события на H5/H20;
- отдельная оценка обычного движения при отсутствии события;
- качество и неопределённость event-risk оценки.

**Как это может изменить решение:** сигнализировать о переходе от обычного режима к повышенному jump-risk; снижать доверие к направленному прогнозу или инициировать abstention; давать будущему Risk/Sizing layer основание ограничить экспозицию до реализации скачка.

Это прежде всего risk/state-модуль, не самостоятельный alpha-сигнал. Практическая ценность существует только если событие распознаётся заранее и вне выборки, а не если модель просто описывает уже случившийся скачок.

**Главный инженерный риск:** редкость событий. Для RGBI около 1.3% наблюдений превышали 3σ, значительная часть приходится на один эпизод 2022 года. Первым действием должен быть ограниченный power/independent-event feasibility gate. Если независимых эпизодов недостаточно, полноценную модель не строить. Триггеры VIX/DXY/S&P500/Brent не добавлять автоматически: любые внешние триггеры должны быть отдельно обоснованы и согласованы.

## Практическая ценность C5

Исходная гипотеза: проверить, превышает ли частота совместных экстремальных движений то, что объясняется постоянной зависимостью с учётом гетероскедастичности, и несут ли недавние совместные события информацию о следующих совместных событиях.

**Ожидаемый выход для системы:**
- вероятность совместного хвостового события для заранее зафиксированной пары/группы;
- оценка хвостовой зависимости сверх постоянной elliptical/t-copula baseline;
- риск одновременного экстремального движения нескольких инструментов.

**Как это может изменить решение:** обнаруживать, когда обычная диверсификация перестаёт защищать; выявлять концентрацию общего downside-risk, которую не отражает обычная корреляция; предоставлять Selector контекст риска/конфликта, а будущему Sizing/Risk layer — основание ограничить совокупную экспозицию или риск-бюджет.

Это risk/dependence-модуль, не направленный прогноз доходности и не доказательство alpha. Его ценность — потенциально изменить совместный риск портфеля, а не выбрать «победителя» среди активов.

**Почему P5 не убивает C5:** P5 тестировал persistence обычной rolling correlation (past 60 → future H20). C5 тестирует совместные экстремальные события и хвостовую зависимость после учёта гетероскедастичности. Это разные estimands. Результаты Stage 2 снижают априорное доверие к широким межрыночным историям, но не являются прямой фальсификацией C5.

**Главные инженерные риски:** мало независимых совместных событий, концентрация по эпизодам (например, 2008/2020/2022), асинхронность закрытий, множественность пар и групп, сложность калибровки хвостового нуля. До моделирования нужен event-count/power gate и жёсткая фиксация небольшой пары/группы. Если эффективного числа независимых событий нет, не запускать тяжёлую copula/point-process разработку.

## Почему C4/C5 раньше H6

C4 и C5 имеют конкретные объекты риска и понятные решения:
- C4 — риск скачка в отдельном инструменте;
- C5 — совместный хвостовой риск и отказ диверсификации.

Они дают потенциально применимые risk/state outputs. Их можно ограничить отдельными feasibility gates и быстро остановить при недостаточной мощности.

H6 — более широкая архитектурная задача: общая система координат состояния для всех инструментов при сохранении инструмент-специфичных условных распределений и реакций. Её практическая ценность — контекст состояния для H-модулей и Selector, сопоставимость состояний и корректный abstention в плохо представленных областях. Но H6 несёт больший риск разрастания пространства признаков, размерности и расплывчатого определения полезности. Сначала имеет смысл получить конкретные event-risk требования от C4/C5, затем проектировать общую state architecture, не подменяя ею исходные гипотезы C4/C5.

H6 не должна автоматически поглощать или переписывать C4/C5. Её состояние может стать контекстом только в отдельной, заранее согласованной проверке.

## Почему C9 последней

C9 концептуально сохранена и желательна, но это отдельный глубокий цикл для NASDAQ100 и BTC.

Зафиксировано концептуально:
- нет универсального факторного набора для всех десяти активов;
- кандидаты факторов: S&P500, DXY, US10Y, US13W;
- S&P500 — контекстный фактор/маркер, не торгуемый инструмент в этом слое;
- NASDAQ100 и BTC — первые два объекта декомпозиции;
- каждый инструмент разлагается на FACTOR и RESIDUAL;
- нужны отдельные модели для факторной и остаточной компонент каждого инструмента: всего четыре модельных направления;
- каждая компонента требует собственной EDA до разработки модели;
- выход моделей предполагается бинарным;
- RS не использовать: ни как готовый механизм для компонент, ни для выбора между BTC и NASDAQ100;
- задача — получить новые рабочие гипотезы/выходы для Selector, а не просто описать компоненты.

Практическая ценность C9 — если она выживет, Selector получит отдельные сигналы общей и специфической динамики, способные менять оценку конкретного актива. Например, специфическая компонента может показывать относительную силу/слабость актива относительно объясняющего его общего фактора. Но это пока мотивация, не доказанный эффект.

Почему последней: необходимы внешние факторные данные и PIT-инфраструктура, причинная декомпозиция двух инструментов, EDA четырёх компонентных рядов и четыре самостоятельных цикла разработки бинарных моделей с OOS-проверкой. Нельзя заранее назначить моментум или одну и ту же модель всем компонентам. Это наибольшая суммарная инженерная нагрузка из трёх направлений.

Техническая реализация C9 не согласована и не frozen. Не утверждены точные факторные преобразования, модельные цели/labels, бинарные thresholds, EDA protocol, model search budget, OOS comparison и Selector acceptance gate. Ничего из этого не реализовывать без отдельного design review.

## Связь с уже закрытыми исследованиями

- H2 / прогноз будущего RS: пользователь уточнил, что Ridge и Logistic Regression на RS уже проверялись и убиты. Не возвращать H2 и не запускать Boosting как простую замену без отдельного механизма.
- C7 / crypto weekend information: исключена из активной очереди по приоритету практической полезности. Это не научный KILLED.
- Stage 2 / P5 survivor NASDAQ100–S&P500 сохраняется как историческая зависимость, но не превращается автоматически в C9 факторную модель или Selector signal.
- Stage 2 отрицательные результаты ограничивают априорные ожидания от межрыночных механизмов, но не дают права объявлять C4/C5/C9 убитыми, если они проверяют другие объекты.

## Границы решения

Это финальное решение очередности: **C4/C5 → H6 → C9**.

Оно не утверждает, что гипотезы выжили, не утверждает frozen designs и не разрешает реализацию моделей до согласования конкретного дизайна каждого направления. На первом шаге C4/C5 выполняются только узкие проверки реализуемости и мощности; тяжёлая разработка начинается лишь при достаточном количестве независимых событий и заранее определённой практической точке применения.
