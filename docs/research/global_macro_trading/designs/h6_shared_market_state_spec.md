# H6 — Shared Market State: техническая и исследовательская спецификация

**Дата:** 2026-12-21  
**Статус:** DRAFT / ОЖИДАЕТ СОГЛАСОВАНИЯ ВЛАДЕЛЬЦА / РЕАЛИЗАЦИЯ НЕ РАЗРЕШЕНА  
**Основание:** согласованный план в `h6_shared_market_state_design_chatgpt.md`  
**Область:** общие состояния рынка и индивидуальные условные профили реакции десяти инструментов.

## 0. Решения, уже согласованные владельцем

- Последовательность исследования: M0 → M1 → M2 → M3.
- H6 описывает только общее состояние рынка и условные профили реакции инструментов. Не создаёт отдельный прогноз направления, волатильности, VaR/ES, торговую рекомендацию или портфельный вес.
- Вселенная: десять инструментов IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper; четыре макро-маркера DXY, US10Y, US5Y, US13W.
- Восемь блоков общих рыночных координат:
  1. US Equities: S&P 500 + Nasdaq 100;
  2. IMOEX;
  3. Crypto: BTC + ETH;
  4. CNY/RUB;
  5. RGBI;
  6. Brent;
  7. Gold;
  8. Copper.
- Внутреннее расхождение двух пар сохраняется. Профили реакции строятся отдельно для всех десяти инструментов.
- Четыре макро-маркера образуют отдельный контекстный слой и не входят в восемь рыночных блоков.
- Равный базовый вес восьми блоков используется как заранее фиксированное исходное правило, если владелец не утвердит иное.

## 1. Гипотеза и границы

**Основная гипотеза:** общая конфигурация восьми рыночных блоков и макро-контекста может быть описана компактным состоянием, которое воспроизводится во времени и связано с различиями в последующих распределениях доходности отдельных инструментов.

Проверяются две отдельные вещи:
1. Можно ли устойчиво описать текущую конфигурацию рынка общим состоянием?
2. Различается ли последующее поведение каждого инструмента в зависимости от этого состояния?

H6 не предполагает одинаковой реакции инструментов на одно состояние. Группировка нужна только для построения общих координат и контроля двойного учёта. Она не объединяет цели и не ограничивает индивидуальные профили.

**Не входит:** направление как отдельный классификационный target, прогноз волатильности, VaR/ES, динамическое управление риском, PnL-оптимизация, веса портфеля, торговые правила и автоматическое продвижение в Selector.

## 2. Данные и point-in-time контракт

### 2.1. Источники

Используются только существующие processed SQLite и canonical decision-panel SQLite:
- цены десяти целевых инструментов;
- DXY;
- US10Y, US5Y, US13W;
- continuity segments, статусы качества и исходные временные метки.

VIX исключён. CNYRUBF и IMOEXF не являются ценовыми инструментами и не входят в state vector.

Для Brent, Gold и Copper сохраняется ограничение `VENDOR_CONTINUOUS_ASSUMPTION`: результаты нельзя интерпретировать как подтверждённые доходности одного неизменного фьючерсного контракта.

### 2.2. Момент решения и доступность

Сохраняется действующая точка решения около 00:05 UTC. Для каждого входа используется только наблюдение, фактически доступное не позднее соответствующего decision timestamp.

Обязательные поля происхождения:
- instrument_id;
- source_candle_time / фактический timestamp наблюдения;
- observation_date;
- continuity_segment;
- status;
- возраст последнего наблюдения на decision timestamp.

**Блокирующее условие:** текущий H6 loader читает `observation_date`, но не использует `source_candle_time`. До реализации необходимо проверить семантику временных меток в processed DB и обеспечить timestamp-level as-of фильтр. Если источник не позволяет подтвердить доступность до 00:05 UTC, его нельзя считать PIT-доступным по одному совпадению календарной даты.

Нельзя:
- forward-fill цены или доходности;
- создавать синтетические бары;
- заменять пропуск нулём;
- использовать закрытие, которое произошло после decision timestamp;
- считать последнюю цену разных рынков синхронной только потому, что у них одинаковая observation_date.

### 2.3. Свежесть и состав панели

Для каждого источника рассчитываются возраст данных и статус свежести. Допустимый возраст определяется по фактическому календарю/частоте источника, а не единым календарным порогом для всех рынков. Плановые выходные и закрытия рынка не считаются пропуском сами по себе.

Если надёжный календарь/порог свежести источника нельзя установить, вход получает статус `FRESHNESS_UNVERIFIED` и не участвует в модельном векторе. Никакая цена не переносится вперёд для заполнения отсутствующего наблюдения.

На каждой дате сохраняются:
- число доступных из восьми блоков;
- состав доступных инструментов;
- доступность каждого макро-маркера;
- возраст данных по каждому источнику;
- причины исключения входов.

Для M1/M2/M3 используется только фиксированный complete input vector. Пропуски не импутируются. Дата, на которой вектор неполон, исключается из fit/inference и отражается в coverage report. Численные пороги покрытия должны быть утверждены до OOS; они не подбираются по результатам.

## 3. M0 — наблюдаемое пространство общих координат

M0 — детерминированное, интерпретируемое пространство координат без кластеризации и скрытых состояний. Оно является базовым представлением рынка, а не прогнозной моделью.

### 3.1. Доходности блоков

Для каждого из десяти инструментов вычисляются накопленные log returns на окнах 1, 5, 20 и 60 доступных наблюдений. Для US10Y, US5Y и US13W используются изменения уровня в basis points, не log returns.

Все rolling/cumulative вычисления:
- используют только прошлые наблюдения;
- не пересекают continuity gaps;
- соблюдают отдельную обработку BTC/ETH weekend intervals;
- не используют будущие данные или full-sample параметры.

### 3.2. Внутреннее представление восьми блоков

Перед агрегацией каждое инструментальное значение стандартизируется по train-only median и IQR соответствующего outer fold. Нулевой/невалидный IQR делает координату недоступной, а не заменяется произвольной константой.

Для одиночных блоков стандартизированное значение инструмента является координатой блока.

Для пар US Equities и Crypto отдельно сохраняются:
- агрегат пары: среднее двух стандартизированных значений;
- signed spread: первое значение минус второе;
- absolute spread: абсолютное значение signed spread.

Агрегат пары не заменяет участников пары в данных и не используется для профилей реакции. Spread предотвращает сокрытие дивергенции. Восемь блоков имеют равный базовый вес при расчёте общих поперечных координат; S&P 500/Nasdaq 100 и BTC/ETH не получают по два независимых голоса.

### 3.3. Общие cross-block координаты

Для окон 1, 5, 20 и 60 по восьми блокам рассчитываются:
- медиана block-level стандартизированных доходностей;
- доля блоков с положительным значением;
- межблочный IQR как мера расхождения.

Эти агрегаты описывают ширину и согласованность движения. Они не являются прогнозом доходности.

**Rolling pairwise correlations не входят в первую спецификацию.** Канонический EDA feature pool прямо отмечает, что point-in-time rolling correlations не были утверждены как Layer 1 признаки. Их нельзя добавлять без отдельного EDA-обоснования и согласования владельца.

### 3.4. Макро-контекст

Отдельный вектор содержит:
- DXY cumulative log return на окнах 5 и 20;
- изменения US10Y, US5Y и US13W на окнах 5 и 20 в basis points;
- slope US10Y − US5Y и изменение slope на окнах 5 и 20.

Макро-маркеры не входят в восемь блоков и не получают веса рыночного блока. Это контекстные координаты, не причинные факторы.

### 3.5. Scaling

Все median/IQR параметры оцениваются только на train portion текущего outer fold. Масштабирование фиксируется для OOS периода этого fold. Никакого full-sample scaling, clipping по будущим квантилям или выбора признаков по OOS.

## 4. Модельная последовательность

### M0 — Observable baseline

- Фиксированный вектор из раздела 3.
- Без PCA, кластеризации или HMM.
- Служит интерпретируемой базой и unconditional reference для профилей реакции.
- Не получает искусственных regime labels.

### M1 — PCA + Gaussian Mixture Model

- PCA обучается только на train данных M0.
- Число компонент: минимальное число, объясняющее не менее 90% train variance, но не более 8. Если порог 90% не достигается при 8 компонентах, используется 8 и это фиксируется в metadata.
- GMM: diagonal covariance, `reg_covar=1e-5`, `random_state=29`, `n_init=5`.
- Кандидаты числа состояний: K ∈ {2, 3, 4, 5, 6}.
- K выбирается по минимальному train BIC. При равенстве в пределах 1 BIC point выбирается меньшее K.
- OOS выход — posterior probabilities, рассчитанные только по текущему наблюдению и train-fitted параметрам.

### M2 — Hidden Markov Model

- Использует тот же train-fitted PCA coordinate space, что и M1, чтобы сравнение не смешивало изменение координат и изменение временной модели.
- Gaussian HMM с diagonal emission covariance.
- K ∈ {2, 3, 4, 5, 6}; параметры оцениваются только на train sequence.
- Для выбора K используется train BIC с явным числом свободных параметров; при равенстве в пределах 1 выбирается меньшее K.
- Фиксированные инженерные параметры-кандидаты: seed 29, 5 deterministic initializations, максимум 500 EM iterations, convergence tolerance 1e-3. Не сошедшаяся модель считается невалидной; параметры не расширяются по результатам OOS.
- OOS state probabilities — **filtered probabilities** P(S_t | x_1…x_t), не smoothed probabilities P(S_t | x_1…x_T). Будущие наблюдения запрещены даже при offline report generation.
- Переходная матрица и state duration summaries сохраняются как описательные выходы.

### M3 — Continuous factor state

- Использует тот же train-only PCA procedure и непрерывные factor scores.
- Не дискретизирует пространство на режимы.
- Для профилей реакции оценивает регуляризованные условные quantile response surfaces для будущей cumulative log return: q25, q50, q75 отдельно для каждого инструмента и горизонта.
- Ridge quantile regression с фиксированным alpha=1.0; масштабирование факторов train-only. Никакого перебора alpha.
- M3 является challenger дискретным состояниям: проверяет, не объясняется ли условная реакция непрерывными факторами без искусственных классов.

Порядок M0 → M1 → M2 → M3 фиксирован. Нельзя пропускать неудачный этап и незаметно менять его параметры после просмотра OOS.

## 5. Условные профили реакции десяти инструментов

Профили строятся отдельно для каждого из 10 инструментов и H5/H20. Они не агрегируются по восьми блокам.

### 5.1. M1/M2 discrete profiles

Для каждого OOS decision date сохраняются posterior probabilities состояний. Исторический профиль для инструмента/горизонта/состояния рассчитывается с весами posterior probability, а не только по hard argmax label.

Профиль содержит:
- weighted mean cumulative log return;
- weighted median;
- q25 и q75;
- total support, effective sample size и долю наблюдений каждого периода;
- оценку неопределённости и статус достаточности поддержки.

q05/q95, VaR, ES, прогноз волатильности и вероятности положительной доходности не входят в контракт.

### 5.2. M3 continuous profiles

Для каждого инструмента/горизонта возвращаются условные q25/q50/q75 как функция текущего continuous factor vector. Профиль сопровождается support/domain-distance diagnostic. Экстраполяция за обученную область помечается как out-of-domain, а не выдаётся как надёжный профиль.

### 5.3. Защита от утечки профиля

Для OOS даты профиль строится только по train observations, у которых соответствующий future target полностью завершился до начала OOS fold. OOS target этой даты не может участвовать в её собственном профиле, выборе state count, scaling, PCA или модели.

## 6. Walk-forward и target construction

- Monthly expanding walk-forward.
- Один общий state model fit на дату/fold, не отдельная state model на каждый инструмент.
- H5/H20 cumulative future log returns используются только как outcomes для M4/profile evaluation.
- Для обучения профилей train target end date должен быть строго раньше первой OOS decision date.
- H5/H20 labels рассчитываются по существующим continuity-safe правилам; continuity break/invalid interval остаётся missing.
- Повторные decision dates, относящиеся к одному source close конкретного инструмента, не должны многократно увеличивать support этого инструмента. Для общей state panel повторение разрешается только если новый decision timestamp добавил реально новую доступную информацию; иначе duplicate state snapshots дедуплицируются.
- BTC/ETH weekend intervals остаются отдельными и не смешиваются с обычной дневной доходностью.
- Никакого случайного shuffle split, random train/test split или OOS-driven retraining.

## 7. Стабильность и качество состояния

Состояния не получают названия risk-on/risk-off заранее. Экономическая интерпретация делается после fit и фиксируется по train-only характеристикам.

Проверки:
1. **State occupancy:** доля каждой state posterior mass, hard occupancy и effective support.
2. **Degenerate state:** состояние с менее чем 5% train posterior mass или менее чем 60 effective train observations помечается unsupported и не может получить надёжный индивидуальный профиль.
3. **Temporal alignment:** state identities между соседними outer folds сопоставляются по расстоянию train centroids в общем train-scaled coordinate space; сохраняются match cost и доля совпадения. Нельзя сопоставлять labels только по их integer ID.
4. **Persistence:** для M2 отдельно показываются transition matrix и duration distribution; высокая persistence сама по себе не считается доказательством содержательности.
5. **Distribution shift:** фиксируются train-to-OOS distance, out-of-domain share и доля наблюдений с низкой posterior confidence.
6. **Period stability:** периоды pre-2020, 2020–2021, 2022–2023, 2024 onward. Отчёт показывает occupancy, centroid/profile drift и поддержку. Нельзя требовать, чтобы каждый fold был идеальным; нельзя позволять одному короткому периоду определять весь результат.

Предлагаемый критерий стабильности для локального профиля:
- не менее трёх периодов имеют достаточную поддержку;
- профиль имеет достаточную поддержку минимум в двух периодах;
- ни один период не даёт более 60% суммарного положительного вклада;
- 2024+ оценивается отдельно и не должен демонстрировать материальную деградацию более 5% относительно unconditional reference по primary loss.
Точные минимумы поддержки по периодам должны быть зафиксированы до OOS после non-OOS проверки доступного числа наблюдений.

## 8. Инференс и множественные проверки

### 8.1. Primary estimand

Основной вопрос: есть ли out-of-sample связь между общим state representation и будущей **средней cumulative log return** отдельного инструмента на H5/H20 относительно unconditional train-fold mean.

- Для M1/M2: joint test нулевой гипотезы, что коэффициенты state posterior probabilities (K−1 независимых координат) в OOS regression равны нулю.
- Для M3: joint test нулевой гипотезы, что коэффициенты continuous factor scores равны нулю.
- Regression включает только заранее зарегистрированные state/factor terms и intercept; не добавляет инструментальные ковариаты после просмотра результата.
- HAC/Newey-West с Bartlett kernel и lag H−1: 4 для H5, 19 для H20.
- Двусторонний тест: состояние может быть связано с положительной или отрицательной реакцией. Направление не задаётся заранее.

### 8.2. Fixed family

Основная confirmatory family: 60 joint tests:
- M1: 10 instruments × 2 horizons = 20;
- M2: 10 × 2 = 20;
- M3: 10 × 2 = 20.

Holm FWER 5% на всей фиксированной семье из 60. Недоступное сравнение остаётся в семье с p=1; семейство не сокращается после просмотра результатов.

q25/q50/q75 profile quality, occupancy, confidence, transition metrics и period breakdown являются secondary/descriptive и не создают дополнительных confirmatory tests. Любое дополнительное сравнение моделей или state-by-state post-hoc inference маркируется exploratory.

### 8.3. Что считается локальным подтверждением

Локальный профиль может быть признан статистически подтверждённым только если:
- joint test положительно проходит Holm-adjusted p<0.05;
- state/factor representation прошёл stability/domain/support gates;
- минимум два временных периода подтверждают однонаправленную структуру эффекта;
- 2024+ не нарушает заранее утверждённый degradation ceiling;
- результат не объясняется одной state с недостаточной поддержкой.

Это подтверждает conditional association, не причинность и не торговую прибыльность.

## 9. Family verdict

Вердикты назначаются отдельно для M1, M2 и M3.

**SURVIVED** для модельного представления допускается только если:
- не менее 6 из 20 локальных instrument/horizon профилей проходят local gate;
- они охватывают минимум 3 разных инструмента;
- представлены оба горизонта;
- state/factor stability gates пройдены;
- нет критической деградации после 2024 года;
- coverage и PIT integrity подтверждены.

В противном случае — **KILLED** для зарегистрированной спецификации. Это не доказывает бесполезность всех моделей соответствующего класса.

M0 остаётся baseline representation и не получает SURVIVED/KILLED как обучаемая модель. Ни один результат автоматически не продвигается в Selector.

## 10. Выходной контракт

На каждую decision date:
- decision timestamp и model version;
- M0 observable coordinates;
- market block values, pair spreads, cross-block summaries;
- macro context vector;
- freshness/age/coverage/missingness по каждому source;
- M1/M2 posterior probabilities, selected K, confidence и state ID, если модель валидна;
- M2 filtered state probabilities и transition diagnostics;
- M3 continuous factor scores и out-of-domain score;
- для каждого из 10 инструментов и H5/H20 — conditional q25/q50/q75 profile, mean/median, support/effective support, period reliability и status;
- train cutoff, maximum train target end date, data fingerprint, feature registry version и model version.

Статусы включают как минимум `OK`, `INSUFFICIENT_HISTORY`, `INCOMPLETE_STATE_VECTOR`, `FRESHNESS_UNVERIFIED`, `UNSUPPORTED_STATE`, `OUT_OF_DOMAIN`, `MODEL_FIT_FAILED`, `PROFILE_INSUFFICIENT_SUPPORT`.

H6 не выпускает buy/sell, expected probability of positive return, volatility forecast, VaR/ES, portfolio weight или standalone alpha score.

## 11. Вычислительная и инженерная архитектура

- NumPy-first precomputation; no Python loops over individual rows where vectorization is practical.
- Общий state panel рассчитывается один раз на decision date, не десять раз по инструментам.
- Один outer-fold fit на каждую state model; M4 профили используют общий state output и инструментальные targets.
- PCA/standardization/cluster/HMM/quantile parameters fit только на train.
- Никакого grid search по OOS, multiprocessing или nested parallelism в первой реализации.
- Детерминированный seed 29; сохранять convergence diagnostics и model metadata.
- Stage/fold progress, elapsed time и rough ETA обязательны.
- До первого OOS: synthetic unit tests на PIT timestamps, continuity gaps, pair aggregation/spread, block equal weighting, PCA train-only, filtered-vs-smoothed HMM leakage, profile purge, state alignment, missingness, support и Holm family size.

Пути:
- code: `scripts/global_macro_research/h6/shared_state/`;
- machine outputs: `data/gm_dataset/h6_shared_state/`;
- human report: `docs/research/global_macro_trading/reports/h6_shared_market_state_report.md`;
- canonical journal: `docs/research/global_macro_trading/JOURNAL.md`.

Машиночитаемые результаты остаются локальными и не коммитятся в Git.

## 12. Открытые пункты перед утверждением

Следующие пункты намеренно выделены как решения, которые нельзя молча считать согласованными:

1. **PIT timestamps:** подтвердить, что `source_candle_time` позволяет проверить доступность каждого источника к 00:05 UTC. Это технический блокер, если timestamp semantics не подтверждаются.
2. **Coverage thresholds:** численные пороги доступности state vector и freshness должны быть рассчитаны на исторической структуре данных без использования будущих target outcomes, затем утверждены до OOS.
3. **M1/M2 state selection:** BIC и K=2…6 зафиксированы как предлагаемый вариант; владелец должен утвердить или изменить до реализации.
4. **M2 dependency:** подтвердить допустимость отдельной HMM dependency (например, hmmlearn) либо выбрать реализацию без новой зависимости.
5. **M3 quantile regression:** подтвердить ridge quantile regression с alpha=1.0 как фиксированный continuous challenger.
6. **Support/degradation:** утвердить минимальные effective support и period thresholds после non-OOS data audit.
7. **Statistical family:** утвердить primary family 60 joint tests и HAC specification.

До закрытия этих пунктов документ остаётся draft. Ни код, ни unit tests, ни OOS execution этой спецификацией не разрешены.
