# H6 — Shared Market State: техническая и исследовательская спецификация

**Дата:** 2026-12-21  
**Статус:** M0 ЗАКРЫТ / M1 ЗАКРЫТ (M1-A KILLED, M1-B KILLED) / EDA-STATES ЗАКРЫТ (K2 И K3 НЕ ПРОШЛИ BRANCH SURVIVAL GATE; 4 ЛОКАЛЬНЫХ HOLM SURVIVORS) / HMM IMPLEMENTATION COMMITTED / M3 IMPLEMENTATION COMMITTED / SYNTHETIC VALIDATION PENDING / REAL-DATA M3 WF BLOCKED  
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
- Четыре макро-маркера образуют отдельный контекстный слой и не входят ни в восемь рыночных блоков, ни в модельный вектор M1-B. Они используются только для постфактум-интерпретации найденных состояний.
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

**PIT-контракт:** используется ранее согласованная canonical PIT decision panel и ранее утверждённые правила доступности наблюдений. Повторная проверка/переутверждение PIT-панели в рамках этой спеки не проводится и не является блокером. Реализация обязана соблюдать существующий согласованный PIT-контракт без изменения его семантики.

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

Для M1/M2/M3 используется только фиксированный complete input vector. Пропуски не импутируются. Дата, на которой вектор неполон, исключается из fit/inference и отражается в coverage report. Численные пороги покрытия и свежести являются частью фиксированной реализации по заранее согласованным правилам доступности. Они не подбираются по OOS и не создают дополнительную ось модельного перебора.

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
- Единственные допустимые конфигурации числа состояний: S1 = K=2 и S2 = K=3.
- Перебор K, BIC-selection между значениями K, дополнительные значения K и любые альтернативные state counts запрещены.
- OOS выход — posterior probabilities, рассчитанные только по текущему наблюдению и train-fitted параметрам.

### M2 — Hidden Markov Model

- Использует тот же train-fitted PCA coordinate space, что и M1, чтобы сравнение не смешивало изменение координат и изменение временной модели.
- Gaussian HMM с diagonal emission covariance.
- Единственные допустимые конфигурации числа состояний: S1 = K=2 и S2 = K=3; параметры оцениваются только на train sequence.
- Перебор K, BIC-selection между значениями K, дополнительные значения K и любые альтернативные state counts запрещены.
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

### 4.1. Закрытая матрица state-count × horizon

Единственная допустимая матрица конфигураций:

| | S1: K=2 | S2: K=3 |
|---|---:|---:|
| H1: H5 | H5/S1 | H5/S2 |
| H2: H20 | H20/S1 | H20/S2 |

Это ровно четыре конфигурации. State count и horizon — единственные оси этой матрицы. M1 и M2 используют те же четыре зарегистрированные конфигурации как последовательные архитектурные этапы, а не создают собственные дополнительные значения K или отдельные сетки. M3 непрерывен и не добавляет state-count конфигураций. M0 — фиксированный baseline. Запрещены расширение матрицы, дополнительные горизонты, значения K, feature/model variants, post-hoc grid search и адаптивное расширение после просмотра результатов. Любое изменение требует нового отдельного решения владельца до доступа к OOS результатам.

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

Для OOS даты профиль строится только по train observations, у которых соответствующий future target полностью завершился до начала OOS fold. OOS target этой даты не может участвовать в её собственном профиле, выборе scaling, PCA или модели. State count не выбирается по данным: используются только фиксированные S1/S2.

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
5. **Distribution shift:** фиксируются train-to-OOS distance, out-of-domain share и доля наблюдений с низкой posterior confidence по точным определениям раздела 16.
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

Основная confirmatory family: 140 joint tests:
- M1-A (PCA-GMM): 10 instruments × 2 horizons × 2 fixed state counts (S1/S2) = 40;
- M1-B (EDA-State-Features GMM): 10 × 2 horizons × 2 state counts (S1/S2) = 40;
- M2: 10 × 2 horizons × 2 state counts (S1/S2) = 40;
- M3: 10 instruments × 2 horizons = 20.

Для каждой discrete GMM/HMM ветки каждая комбинация instrument × horizon × state count является отдельной гипотезой. Holm применяется ко всей фиксированной семье из 140 тестов. В family verdict каждая ветка считает уникальную пару instrument × horizon не более одного раза, даже если проходят обе state-count конфигурации.

Holm FWER 5% применяется ко всей фиксированной семье из 140. Недоступное сравнение остаётся в семье с p=1; семейство не сокращается после просмотра результатов.

q25/q50/q75 profile quality, occupancy, confidence, transition metrics и period breakdown являются secondary/descriptive и не создают дополнительных confirmatory tests. Любое дополнительное сравнение моделей или state-by-state post-hoc inference маркируется exploratory.

### 8.3. Что считается локальным подтверждением

Локальный профиль может быть признан статистически подтверждённым только если:
- joint test положительно проходит Holm-adjusted p<0.05;
- state/factor representation прошёл заранее определённые stability/support gates; domain diagnostics сохраняются и интерпретируются по разделу 16, без дополнительного OOD share cutoff;
- минимум два временных периода подтверждают однонаправленную структуру эффекта;
- 2024+ не нарушает заранее утверждённый degradation ceiling;
- результат не объясняется одной state с недостаточной поддержкой.

Это подтверждает conditional association, не причинность и не торговую прибыльность.

## 9. Family verdict

Вердикты назначаются отдельно для M1-A, M1-B, M2 и M3.

**SURVIVED** для M1/M2 допускается только если:
- не менее 6 уникальных instrument/horizon пар из 20 проходят local gate хотя бы в одной из двух заранее фиксированных конфигураций S1/S2;
- пары охватывают минимум 3 разных инструмента;
- представлены оба горизонта;
- ни одна пара не учитывается дважды, если проходят обе конфигурации.

Для M3 (без state-count оси) применяется тот же порог: не менее 6 из 20 instrument/horizon профилей, минимум 3 инструмента и оба горизонта;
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

## 12. Статус согласования и границы разрешения

Владелец согласовал данную спецификацию, включая следующие ограничения:
- ранее согласованная PIT-панель принимается без повторной проверки и переутверждения;
- S1 = 2 состояния, S2 = 3 состояния;
- закрытая матрица: H5/S1, H5/S2, H20/S1, H20/S2;
- максимум четыре комбинации state-count × horizon; расширение матрицы запрещено;
- M0 → M1 → M2 → M3; только общее состояние рынка и индивидуальные условные профили реакции.

Инженерные параметры и статистические процедуры, явно записанные в разделах выше, являются частью согласованной спецификации. В частности, фиксированная confirmatory family содержит 140 joint tests (M1-A 40 + M1-B 40 + M2 40 + M3 20). Изменять их, добавлять варианты, менять family или расширять матрицу после просмотра OOS нельзя без нового предварительного решения владельца.

**Разрешение:** спецификация согласована. Это не является отдельным разрешением на реализацию, запуск тестов или OOS. Такие действия требуют отдельной команды владельца.


## 13. Решение владельца от 2026-12-21: две конкурирующие GMM-ветки M1

Владелец согласовал расширение M1 до двух самостоятельных представлений входного пространства. Это не расширение матрицы K × horizon и не перебор сырых координат.

**M1-A — PCA-GMM (оригинальная ветка):**
- Использует согласованный M0 feature space.
- Train-only scaling и PCA по действующим правилам раздела 4.
- GMM с исходными фиксированными параметрами.
- Никакие параметры или признаки M1-A этим решением не меняются.

**M1-B — EDA-State-Features GMM (новая ветка):**
- Получает компактный специально спроектированный feature pack, описывающий текущее состояние инструментов и общую конфигурацию рынка.
- Признаки должны быть выведены непосредственно из завершённого Stage 4 EDA и иметь понятную экономическую/статистическую интуицию.
- Запрещено копировать feature lists или готовые наборы из предыдущих модельных этапов, Selector, H1/H3/C4/C5/C9, Layer 1/Layer 2 feature pools и других post-EDA разработок.
- Запрещено подавать в эту ветку весь сырой 71-мерный или иной полный M0-вектор. Нужен отдельный компактный набор state descriptors, утверждённый владельцем до реализации.
- Никакой PCA в M1-B. Признаки масштабируются только по train-fold параметрам.
- Состав, формулы, PIT-доступность и размер feature pack пока НЕ согласованы. До отдельного утверждения feature pack M1-B не кодируется.

Обе ветки используют одинаковые outer folds, K=2/K=3, GMM family/параметры, train-only discipline, OOS posterior, профили H5/H20, support/stability gates и критерии оценки. Различается только входное представление. Это позволяет ответить на вопрос, какая спецификация GMM лучше описывает воспроизводимые состояния, а не измерять полезность сжатия PCA.

Четырёхъячеечная матрица H5/S1, H5/S2, H20/S1, H20/S2 сохраняется отдельно для каждой ветки. Новых горизонтов и значений K не добавляется.

Для confirmatory inference M1 теперь содержит 80 гипотез: 40 для M1-A и 40 для M1-B. Общая зарегистрированная family становится 140 гипотез: M1-A 40 + M1-B 40 + M2 40 + M3 20. Holm FWER 5% применяется ко всей family. Порог family-level survival и правило подсчёта уникальных instrument × horizon пар применяются отдельно к каждой GMM-ветке; одна пара не может засчитываться дважды внутри одной ветки из-за K=2 и K=3.

Прямое сравнение M1-A и M1-B не создаёт дополнительных горизонтов, K или model fits. Сравнение выполняется по заранее зарегистрированным OOS-результатам, воспроизводимости состояний, поддержке и устойчивости профилей. Нельзя объявлять победителя по train likelihood или по одной агрегированной метрике без учёта различия входных пространств.

Это решение является более поздним и точечным дополнением к запрету model/feature variants в разделе 4.1: единственное разрешённое расширение M1 — M1-A и M1-B в точности в описанном виде. Любые другие варианты по-прежнему запрещены.


## 14. Решение владельца от 2026-12-21: утверждён feature pack M1-B и разрешена реализация

Владелец утвердил 22 признака M1-B. DXY, US10Y, US5Y и US13W не входят в feature vector и не влияют на scaling или GMM-кластеризацию. Они сохраняются только как отдельный описательный слой для постфактум-интерпретации уже найденных состояний там, где есть экономическое основание. Совместное движение не трактуется как причинность.

**Состав 22 признаков:**
1. **16 block-level:** для каждого из восьми блоков — `risk_adjusted_drift_20` и `volatility_level_63`.
   - `risk_adjusted_drift_20`: сумма последних 20 segment-contiguous log returns / realized volatility за 63 наблюдения (`sqrt(sum(r^2))`). Для парных блоков индивидуальные значения участников усредняются.
   - `volatility_level_63`: log realized volatility за 63 наблюдения относительно train-only median. Для парных блоков усредняются индивидуально центрированные значения участников.
2. **4 pair-divergence:** signed difference участников US Equities и Crypto отдельно для drift и volatility.
3. **2 systemic:** `common_vol_expansion` — медиана восьми block-level annualization-free volatility ratios `sqrt((sum(r²_20)/20) / (sum(r²_63)/63))`, где значение около 1 соответствует стабильной волатильности, выше 1 — краткосрочному расширению; `system_downside_share` — медиана восьми долей downside squared returns в total squared returns за 63 наблюдения.

Все rolling calculations используют только доступные до decision timestamp наблюдения и не пересекают continuity segments. Недостаточная история, разрыв сегмента или неполные данные дают недоступный признак, а не импутацию. Train reference medians/scalers оцениваются только на train portion соответствующего outer fold. M1-B использует complete 22-feature vector; неполные строки исключаются.

Макро-контекст может использоваться только в описательных отчётах после получения posterior/state labels. Он не участвует в подборе признаков, выборе K, fit GMM, state alignment, support gates или inference.

**Разрешение владельца:** M1 implementation разрешена. Разрешение включает инженерный код и synthetic unit tests. Локальные тесты и OOS запуск выполняет владелец; machine outputs не коммитятся. Реализация выполняется поэтапно.


## 15. M1 fold-to-fold state alignment protocol (2026-12-21)

Владелец утвердил инженерную конкретизацию temporal alignment из раздела 7. Сопоставление выполняется отдельно для M1-A и M1-B, отдельно для K=2 и K=3, только между соседними monthly expanding folds.

**Общее правило:** оба набора центроидов переводятся в координатное пространство более позднего fold, масштабированное параметрами train этого более позднего fold. Центроиды из PCA/scaled-пространств разных fold напрямую не сравниваются.

**M1-A:**
1. Центроид GMM в retained PCA space восстанавливается в M0 coordinate space через inverse PCA. Неиспользованные PCA-компоненты при обратном преобразовании равны нулю в PCA score space, то есть восстановление идёт в пределах retained PCA-проекции.
2. Из восстановленного вектора берутся базовые train-scaled M0 входы (instrument × window и macro coordinates). Fold-derived block/pair/cross-block coordinates повторно не инвертируются: они заново вычисляются из базовых входов.
3. Базовые входы переводятся обратно в исходные значения через median/IQR предыдущего fold.
4. К обоим наборам центроидов применяется scaling и построение производных M0 координат по scaler более позднего fold.

**M1-B:**
1. Центроид переводится из fold-scaled 22-feature space в unscaled feature space предыдущего fold.
2. Для volatility-level координат восстанавливаются индивидуальные centered log-RV значения участников блока; разности old/new train-only instrument log-RV medians переносят их в reference frame более позднего fold. Для парных блоков, если `m` — среднее двух centered log-RV значений, а `d = first - second` — signed divergence, восстановление выполняется как `first = m + d / 2`, `second = m - d / 2`. Это преобразование должно быть тождественным при переносе между одинаковыми reference frames.
3. К полученному 22-feature вектору применяется feature scaling более позднего fold.

**Matching и diagnostics:**
- Строится полная матрица RMS coordinate distances: Euclidean distance / sqrt(number of coordinates).
- Однозначное соответствие находится глобальной минимизацией суммарной стоимости (Hungarian assignment), а не жадным nearest-neighbour matching.
- Сохраняются previous-to-current mapping, полная cost matrix, matched distances, total cost, mean/RMS cost и размерность пространства.
- Posterior agreement рассчитывается только на одном и том же явно переданном упорядоченном наборе decision dates после перестановки колонок posterior по найденному mapping. Сохраняются mean absolute probability difference и hard-state agreement.
- Cost values между M1-A и M1-B не сравниваются: различаются координатные пространства и их смысл.
- Этот alignment protocol является диагностикой воспроизводимости состояний; он не меняет primary estimand, local gates, Holm family или family-level SURVIVED/KILLED thresholds.

Реализация primitives находится в `m1_alignment.py`; она не запускает real-data folds/OOS и пока не подключена к end-to-end runner.


## 16. M1 support, confidence, domain diagnostics and period availability (2026-12-21)

Владелец утвердил точные определения диагностик поддержки, confidence, distribution shift и non-OOS period availability.

### 16.1. Train state support

Для каждого GMM state отдельно и только на train posterior:

- posterior_mass = sum_i(p_i,k);
- posterior_mass_share = posterior_mass / N_train;
- hard_occupancy_count — число train observations, для которых state является argmax(p_i);
- hard_occupancy_share = hard_occupancy_count / N_train;
- Kish effective sample size:

\[
ESS_k = \frac{(\sum_i p_{i,k})^2}{\sum_i p_{i,k}^2}
\]

State получает UNSUPPORTED_STATE, если posterior_mass_share < 0.05 **или** ESS_k < 60. Границы строгие: ровно 5% и ровно 60 проходят соответствующий порог. Никакая нормализация некорректного posterior не выполняется: каждая строка должна быть конечной, лежать в [0,1] и суммироваться в 1 с численной точностью 1e-8.

Эти значения вычисляются отдельно для каждого fold, M1-ветки и K. OOS posterior не участвует в train support gate.

### 16.2. OOS posterior confidence

Confidence observation определяется как max_k(p_i,k). Observation считается low-confidence при строгом неравенстве max_k(p_i,k) < threshold.

Фиксированные пороги:
- K=2: 0.60;
- K=3: 0.50.

Отчёт сохраняет threshold, число и долю low-confidence OOS observations, median и q10 максимального posterior. Это отдельная OOS-диагностика, не замена train UNSUPPORTED_STATE и не самостоятельный критерий SURVIVED/KILLED.

### 16.3. Train-to-OOS distance и out-of-domain

Расстояние рассчитывается отдельно внутри каждой ветки и каждого fold в том пространстве, где соответствующая GMM получила вход:
- M1-A: train-fitted retained PCA score space;
- M1-B: train-scaled 22-feature space.

Для каждого OOS observation берётся ближайшее train observation. Расстояние:

\[
d(x, Train) = \min_{z \in Train}\frac{\lVert x-z\rVert_2}{\sqrt{D}}
\]

где D — размерность соответствующего пространства. Между M1-A и M1-B absolute distance values не сравниваются.

Train-only reference distribution строится leave-one-out: для каждого train observation находится ближайший **другой** train observation. OOD threshold равен 95-му перцентилю этого train-only LOO distance distribution. OOS observation получает OUT_OF_DOMAIN, если его nearest-train RMS distance строго выше этого порога.

Сохраняются train LOO q95 threshold, число train/OOS observations, размерность, median/q75/q90/q95/maximum OOS distance, OOD count/share и индивидуальные OOS distances. OOD share и low-confidence share остаются отдельными диагностическими показателями. Не вводится произвольный OOD share cutoff и не добавляется автоматический KILLED gate; OOD status сам по себе не меняет posterior или модельный fit.

### 16.4. Non-OOS period availability audit

До фиксации численных period-support minima выполняется отдельный availability audit по периодам:
- pre-2020;
- 2020–2021;
- 2022–2023;
- 2024 onward.

Для каждой monthly expanding fold входная пригодность оценивается с train-only scaler соответствующей ветки, без PCA/GMM fit:
- M1-A: train должен содержать не менее 8 полных строк для зарегистрированного PCA; test observation должен иметь полный M0-derived vector после train-only scaling;
- M1-B K=2: train должен содержать более 2 полных строк; test observation должен иметь полный 22-feature vector после train-only scaling;
- M1-B K=3: train должен содержать более 3 полных строк; test observation должен иметь полный 22-feature vector после train-only scaling.

Доступность target для каждого инструмента и H5/H20 определяется отдельно. Для decision timestamp 00:05 UTC берутся следующие H source observations со временем строго позже decision timestamp. Все H соответствующих изменений должны быть конечными и находиться внутри одного continuity segment. Проверка использует только boolean availability и target end date; фактические будущие return values не вычисляются и не анализируются.

Audit сохраняет:
1. число decision dates и долю пригодных model-input dates по периоду/ветке;
2. число target-available dates по инструменту/горизонту;
3. пересечение пригодных model-input dates и target-available dates по периоду/ветке/инструменту/горизонту.

Полученные potential_profile_observations — верхняя граница до posterior weighting, state-specific ESS, profile uncertainty и локальных support gates. Это не фактический профильный support и не OOS результат. Численные minima по периодам фиксируются только после просмотра этого non-OOS availability report и до просмотра OOS profile results. Ранее утверждённые period stability rules не меняются.

Реализация находится в m1_diagnostics.py, m1_period_availability.py и tests/test_m1_diagnostics.py. Availability audit запускается командой:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_period_availability
~~~

Команда не обучает PCA/GMM, не строит OOS posterior и не вычисляет фактические будущие доходности. Машиночитаемые результаты остаются локальными и не коммитятся.


## 17. Решение владельца от 2026-12-21: численный period-support gate для M1

После non-OOS availability audit владелец утвердил единый численный минимум эффективной поддержки профиля внутри временного периода:

- **Period-support проходит при Kish ESS ≥ 60.**
- Kish ESS рассчитывается по posterior weights соответствующего состояния на наблюдениях данного периода:
  `ESS_period = (sum(w_i) ** 2) / sum(w_i ** 2)`.
- Порог применяется отдельно для каждой GMM-ветки, K, instrument, horizon, state и периода.
- Ровно 60 проходит; значение ниже 60 означает недостаточную поддержку этого state/instrument/horizon profile в данном периоде.
- Это period-level gate, отдельный от train-state gate (posterior mass share ≥ 5% и train Kish ESS ≥ 60). Сырой размер выборки и число потенциально доступных наблюдений не заменяют Kish ESS.
- Существующие period-stability требования сохраняются: минимум три периода с достаточной поддержкой; минимум два периода подтверждают однонаправленную структуру эффекта; ни один период не даёт более 60% суммарного положительного вклада; 2024 onward оценивается отдельно на деградацию более 5% относительно unconditional reference по primary loss.
- Availability audit не меняет ни primary estimand, ни фиксированную 140-hypothesis family, ни Holm FWER 5%, ни family-level SURVIVED/KILLED thresholds.

Решение принято до любого M1 real-data/OOS model fit и до просмотра OOS profile results.

## 18. Решение владельца от 2026-12-21: операционализация M1 local profile stability gates

Владелец утвердил следующие точные определения до real-data/OOS запуска.

### 18.1. Period excess и направление эффекта

Для каждого OOS observation используется соответствующий fold-specific unconditional train-fold baseline, построенный на purged и source-anchor-deduplicated train targets. Для состояния (s), инструмента, горизонта и периода (t):

\[
\Delta_{s,t} =
\frac{\sum_{i \in t} p_{i,s}(y_i - \mu_{train,fold(i)})}
{\sum_{i \in t} p_{i,s}}
\]

где (p_{i,s}) — OOS posterior weight, (y_i) — реализованный OOS cumulative target, а (mu_{train,fold(i)}) — unconditional mean соответствующего train fold. В расчёт входят только observations с доступным realized target и валидным posterior.

Period ESS рассчитывается по тем же OOS posterior weights. Period поддержан при Kish ESS ≥ 60. Не менее трёх из четырёх зарегистрированных периодов должны пройти этот support gate.

Направление определяется знаком (Delta_{s,t}). Нулевой эффект не считается подтверждением направления. Не менее двух поддержанных периодов должны иметь одинаковый ненулевой знак; одинаковым может быть как положительное, так и отрицательное направление.

### 18.2. Концентрация положительного вклада

Для каждого периода:

\[
C_{s,t} = ESS_{s,t} \cdot \max(\Delta_{s,t}, 0)
\]

Максимальная доля одного периода:

\[
Share_{s,max} =
\frac{\max_t C_{s,t}}{\sum_t C_{s,t}}
\]

Gate проходит при (Share_{s,max} \le 0.60). Если суммарный положительный вклад равен нулю, концентрация считается нулевой и этот gate проходит; направление эффекта всё равно проверяется отдельным критерием.

### 18.3. Деградация 2024 onward по относительному OOS MSE

Для каждого OOS observation периода 2024 onward state-profile forecast строится как posterior-weighted mixture fold-specific purged train state means:

\[
\hat y^{state}_i = \sum_{s=1}^{K} p_{i,s}\,\hat\mu_{s,train,fold(i)}
\]

Unconditional baseline forecast равен (hat y^{base}_i = \mu_{train,fold(i)}). Сравнение проводится на одном и том же наборе OOS observations с доступным target и валидными всеми K posterior/state-profile inputs:

\[
MSE_{state} = mean((y_i-\hat y^{state}_i)^2), \quad
MSE_{base} = mean((y_i-\hat y^{base}_i)^2)
\]

\[
Degradation_{2024+} = \frac{MSE_{state}}{MSE_{base}} - 1
\]

Gate проходит, если относительное ухудшение не превышает 5%: (Degradation_{2024+} \le 0.05). Улучшение относительно baseline (отрицательная величина) проходит. Если observations отсутствуют, прогноз state profile неполон или baseline MSE не положителен/не определён, gate считается не пройденным (результат unavailable не подменяется нулём).

### 18.4. Область применения и итог

Локальные gates рассчитываются отдельно для каждой ветки M1-A/M1-B, K, instrument, horizon и state. Значение 2024+ MSE относится к соответствующей branch/K/instrument/horizon posterior-mixture forecast и повторяется в строках состояний этой конфигурации; это один общий degradation check, а не K независимых прогнозов.

Все четыре условия — минимум три поддержанных периода, минимум два однонаправленных поддержанных периода, положительный вклад не сконцентрирован более чем на 60% в одном периоде и 2024+ relative MSE degradation ≤5% — должны пройти для local_stability_pass.

Этот слой не заменяет Holm joint test и не присваивает branch-level SURVIVED/KILLED verdict. Он не меняет fixed 140-hypothesis family, primary estimand или family-level survival thresholds. Определения зафиксированы до real-data/OOS запуска.


## 19. M1 final outcome and bounded implementation audit (2026-12-22)

The owner-run real-data M1 reports record 13,484 decision dates, 443 monthly folds, 80/80 available M1 confirmatory tests and **zero Holm rejections** within the fixed 140-hypothesis family. Local profile stability passed for 70/200 state-profile cells (M1-A 26/100; M1-B 44/100). Period ESS support and OOD diagnostics are documented in the corresponding reports.

Applying the already registered confirmation rule, which requires a Holm-significant joint posterior test in addition to local profile gates:
- M1-A is **KILLED** for its registered PCA-GMM specification.
- M1-B is **KILLED** for its registered compact-feature GMM specification.

A bounded read-only implementation audit reviewed target timing and continuity handling, train/OOS separation, profile purging and source-anchor deduplication, posterior/target alignment, original decision-grid preservation for HAC, fixed-family Holm handling and M1-B OOD coordinate transformation. No concrete implementation defect capable of explaining the zero Holm rejections was identified. The M1-B median OOD share of 96.154% remains a material domain-shift diagnostic, but the reviewed implementation applies the same fold-fitted scaler to train and OOS inputs; no scaler mismatch was established.

Audit limitation: the machine-readable OOS and confirmatory CSV artifacts were not present in the repository tree. The audit was static and did not independently recalculate the 80 p-values, rerun tests, or execute real-data WF/OOS. No new test PASS or numerical reproduction is claimed. Full audit and result summary: `reports/h6_shared_market_state_m1_final_audit.md`.

M1 is closed. No M1 code change, feature substitution, threshold adjustment or rerun is authorized by the audit. M2 remains the next registered stage. Its separate design proposal is submitted for owner approval; no M2 implementation or real-data/OOS run is authorized yet.


## 20. Owner decision — EDA-States first, then two HMM representations (2026-12-22)

The owner approved the revised research direction before M2 implementation:

- EDA-States is designed, built and synthetically validated first as an interpretable baseline derived only from the completed Stage 4 EDA evidence.
- EDA-States creates local condition labels for the eight H6 market blocks. The baseline must preserve the paired-member divergence already required for US Equities and Crypto.
- After EDA-States passes its design, implementation and synthetic-test gates, two HMM representations are evaluated: HMM-A on the M0-derived PCA space and HMM-B on the continuous EDA-derived descriptor space.
- PCA is not tested as a standalone representation. No separate PCA significance, reconstruction or explained-variance hypothesis family is added.
- Both HMM branches must demonstrate incremental statistical information conditional on the EDA-States baseline. HMM is not promoted merely because it produces persistent or visually interpretable states.
- The previous PCA-only M2 proposal is superseded as an implementation plan and retained only as historical design context.
- No HMM implementation or real-data/OOS run is authorized before EDA-States is approved, implemented, synthetically tested and owner-reported PASS.

The detailed EDA-States design proposal is in designs/h6_eda_states_design_proposal.md. Its descriptor dictionary, label construction, hard-label support adaptation and prospective hypothesis accounting remain proposals requiring owner approval; this section records only the approved direction.

The completed historical M1 family remains unchanged: 80 M1 hypotheses were evaluated with zero Holm rejections, and both M1 branches remain KILLED. The proposed prospective family contains 140 hypotheses: EDA-States 40, HMM-A 40, HMM-B 40 and M3 20. This is a new prospective family, not a retroactive rewrite of the historical 140-family report. No program-wide FWER claim across historical and prospective families is made without a separate alpha-allocation decision.

Owner governance note: the owner explicitly disclosed a personal preference for preserving HMM and asked that the research process guard against favoritism. This is recorded as a potential confirmation-bias risk, not as evidence for HMM, a reason to relax any gate, or an instruction to promote it. The model must earn survival under the same pre-registered statistical and stability criteria as every other branch.


## 2026-12-22 — EDA-States design approved by owner

The owner approved the concrete EDA-States design in `designs/h6_eda_states_design_proposal.md`, Section 12.

Frozen design:
- Ten instrument-local memberships grouped into the eight reporting blocks; paired instruments remain separate.
- Exactly two descriptors per instrument: Q90 of absolute returns over 63 eligible contiguous observations and mean ACF of absolute returns over lags 1–5 using 126 eligible contiguous observations.
- Descriptor definitions/windows are fixed; no horizon/window sweep or feature substitution.
- Train-only ECDF transforms and fixed equal-weight composite score.
- K2 low/high pressure and K3 low/intermediate/high pressure only.
- Soft memberships are primary; hard argmax labels are display-only.
- EDA-States baseline uses all ten source-instrument membership vectors in an additive design and has exactly 40 joint hypotheses.
- HMM-B uses the same 20 continuous EDA descriptors; both HMM branches must establish incremental information conditional on EDA-States.

Support/stability aggregation is frozen as a complete-input gate: every source-instrument membership state included in a target × horizon × K design must meet ESS ≥60 in at least three of the four registered historical periods. If any required source-state support condition fails, the aggregate target-cell support gate fails; no source state is silently dropped. Remaining local stability criteria apply at target-cell level as specified in the approved proposal.

**Authorization/status update (2026-12-22):** EDA-States design and code architecture are owner-approved. All implementation modules and synthetic tests have been committed in one batch. Owner-run synthetic PASS is pending. No real-data fit, WF or OOS execution has been run or authorized. HMM remains blocked until EDA-States synthetic PASS and explicit subsequent authorization for real-data execution.

**Selector status clarification:** no completed ML Selector is assumed or recorded in H6. Selector integration is a future downstream use case. Existing LogReg/EWMA model outputs are not treated as an already integrated Selector interface; their actual interfaces/status must be verified before any future integration design.


## 21. EDA-States — итог real-data WF, промежуточный Holm и закрытие фазы (2026-12-22)

Owner-run EDA-States real-data walk-forward завершён: 13,484 canonical decision rows, 443 monthly expanding folds, 40/40 joint EDA hypotheses, 4,000 source-state-period diagnostics и 40 target-cell stability rows. Полный результат: reports/h6_eda_states_report.md.

Из 40 target cells восемь прошли все четыре локальных stability gates:
- K2: 6/20;
- K3: 2/20.

Отдельный survivor-only report применил Holm step-down с FWER 5% ко всей EDA family из 40 гипотез, а не только к предварительно выбранным восьми. Отчёт: reports/h6_eda_states_survivors_holm.md.

Четыре из восьми stability survivors прошли промежуточный Holm(40):
- Nasdaq 100, H20, K2: adjusted p = 6.608675807e-06;
- Nasdaq 100, H5, K3: adjusted p = 8.278706266e-06;
- Gold, H20, K2: adjusted p = 8.698516964e-05;
- S&P 500, H20, K2: adjusted p = 0.002119998955.

Оставшиеся stability survivors не прошли Holm(40):
- Brent, H5, K2;
- Gold, H5, K3;
- Gold, H5, K2;
- Copper, H5, K2.

Stability и статистическая значимость остаются отдельными результатами. Все восемь stability survivors сохраняются в исследовательском реестре как потенциальные локальные кандидаты; только четыре одновременно проходят локальные stability gates и промежуточный Holm(40). Holm-отказ не удаляет наблюдение о локальной стабильности, но не позволяет считать соответствующую конфигурацию статистически подтверждённой.

### Branch-level verdict

Зарегистрированный branch-level survival threshold для каждой K-конфигурации требует не менее шести из двадцати уникальных target instrument × horizon pairs, spanning at least three instruments and both horizons, причём pair должен пройти полный statistical + stability gate.

- K2: 3/20 target pairs проходят одновременно stability и Holm(40). Все три относятся к H20. Требование шести пар и обоих горизонтов не выполнено.
- K3: 1/20 target pair проходит одновременно stability и Holm(40). Он относится только к Nasdaq 100 H5. Ни порог шести пар, ни минимум трёх инструментов, ни оба горизонта не выполнены.

**Итог:** ни K2, ни K3 не достигают зарегистрированного branch-level SURVIVED threshold. Обе EDA-States K-конфигурации закрываются как **KILLED для заявленной branch-level baseline гипотезы**. Это не отменяет четыре локальных статистически поддержанных конфигурации и четыре дополнительных stability-only кандидата; они сохраняются с раздельными статусами и без объявления торговой полезности.

### Multiplicity и downstream handoff

Holm(40) является промежуточной EDA-only оценкой и не заменяет финальную prospective Holm family из 140 гипотез. Для финальной процедуры должны использоваться исходные raw p-values всех 40 EDA hypotheses вместе с 40 HMM-A, 40 HMM-B и 20 M3 hypotheses. Нельзя подставлять уже Holm-adjusted EDA p-values в общую family.

Несмотря на отсутствие branch-level EDA-States survivor, утверждённый EDA-States design остаётся обязательным **frozen conditional baseline** для incremental HMM tests. Для HMM K2 используется соответствующий EDA K2 membership baseline; для HMM K3 — EDA K3 baseline. Ни одна source membership координата не удаляется из baseline из-за локального или branch-level результата. HMM должен доказать дополнительную информацию сверх этого baseline, а не просто повторить его.

**Статус фазы:** EDA-States design, implementation, synthetic validation (owner-run), real-data WF, automated gate report и intermediate Holm report завершены; исследовательская фаза закрыта с branch-level KILLED verdict для K2/K3. Machine-readable run artifacts остаются локальными и не коммитятся. HMM переходит к отдельному code-architecture approval; HMM implementation и real-data/OOS run пока не разрешены.


## 22. HMM-A/HMM-B implementation batch (2026-12-22)

Owner approved the HMM architecture and explicitly retained the five initialization seeds 29–33. The implementation and synthetic test suite are committed under `scripts/global_macro_research/h6/shared_state/`.

Frozen implementation settings:
- Gaussian HMM with diagonal emissions; K2 and K3 only.
- Exactly five starts: seeds 29, 30, 31, 32, 33.
- Train-only KMeans initialization, one KMeans start per registered seed.
- Maximum 200 EM iterations; convergence tolerance 1e-4.
- Diagonal covariance floor 1e-6 in transformed coordinates.
- Only converged finite fits are eligible; highest training log-likelihood wins. If all five starts fail, fold/K is explicitly invalid.
- Train-state diagnostics: posterior mass at least 5% and Kish ESS at least 60 per state.
- OOS probabilities are filtered only; sequence gaps reset the filter. No smoothing or gap bridging.
- State identity is aligned month-to-month within branch/K using Hungarian assignment in reconstructed common coordinates.
- Incremental HAC restriction tests only K−1 HMM posterior coordinates, conditional on all matching EDA-States membership controls.

Code modules:
- `hmm_inputs.py`, `hmm_sequences.py`, `hmm_model.py`, `hmm_alignment.py`;
- `hmm_profiles.py`, `hmm_inference.py`, `hmm_walk_forward.py`, `hmm_report.py`, `run_hmm.py`.

Synthetic tests:
- `tests/test_hmm_core.py`
- `tests/test_hmm_profiles.py`
- `tests/test_hmm_inference.py`
- `tests/test_hmm_report.py`

Default runtime output: `data/gm_dataset/h6_shared_state/hmm/`.
Default generated report: `docs/research/global_macro_trading/reports/h6_hmm_report.md`.

**Current gate:** implementation and synthetic tests are committed; owner-run synthetic validation is pending. No real-data HMM fit, monthly WF or OOS execution has been performed or authorized. The prospective 140-test Holm family remains incomplete and must use raw EDA p-values plus HMM-A 40, HMM-B 40 and M3 20.


## 23. Mandatory HMM fold checkpoint/resume

All H6 HMM monthly expanding walk-forward executions MUST checkpoint each completed outer fold atomically and resume from the first missing fold after interruption. Re-running already completed folds solely because a later fold, aggregation or report stage failed is prohibited.

The checkpoint set is bound to exact input fingerprints, ordered fold boundaries, frozen HMM configuration, library versions and production-source fingerprint. Any mismatch or corrupt checkpoint is a hard stop; artifacts from different runs must never be mixed. Each fold checkpoint preserves OOS panels, fit/transform/alignment diagnostics, fold-local target-model records and prior model/transform state needed for the next fold's state alignment. Final inference and reports are rebuilt from restored plus newly completed fold outputs.

Checkpoints are local runtime artifacts and are not committed. A changed input, production-source fingerprint, dependency version or model configuration requires a fresh output directory. This is an execution-durability requirement only; it does not change any scientific or statistical specification.


## 17. M3 implementation status (2026-12-23)

The registered M3 implementation is committed under `scripts/global_macro_research/h6/shared_state/`:

- `m3_quantile.py`: deterministic L2-regularized linear quantile regression. The objective is sum of pinball loss plus alpha/2 times the squared L2 norm of factor coefficients; the intercept is unpenalized. Fixed alpha=1.0.
- `m3_walk_forward.py`: train-only M0/PCA transforms, train-only factor standardization, target-end purge and source-close deduplication, q25/q50/q75 fits, OOS domain diagnostics, 20-hypothesis inference, stability diagnostics, report generation and mandatory monthly fold checkpoint/resume.
- `m3_inference.py`: fixed 20-test continuous-factor joint HAC inference.
- `run_m3.py`: command-line runner.
- Synthetic tests: `test_m3_quantile.py` and `test_m3_inference.py`.

M3 factor scores are standardized with training-only means and standard deviations after the fold-local PCA transform. OOS scores use those frozen parameters. The q25/q50/q75 fits use the same fold-local factor coordinates and fixed L2 alpha. OOD is diagnosed against the coordinate-wise training min/max; the diagnostic is not used as an unregistered family-level cutoff.

A dimensionality guard refuses pooled confirmatory inference if the train-only PCA rule selects different factor counts across outer folds. The implementation does not pad, truncate or silently align incompatible factor spaces. If this guard triggers on the canonical data, the owner must review a pre-OOS resolution before any confirmatory results are emitted.

Each completed M3 monthly fold is atomically checkpointed. The manifest binds checkpoints to source/input fingerprints, fold boundaries, model settings and dependency versions. Resume is automatic; mismatch, corruption or non-contiguous history is a hard error. Checkpoints remain local and are not committed.

**Validation gate:** implementation and synthetic test code are committed, but the synthetic suite has not been executed by the implementation author. No PASS is claimed. Real-data M3 execution remains blocked until the owner runs the synthetic tests, reviews their results and explicitly authorizes the real-data walk-forward. The final Holm(140) remains blocked pending all 20 raw M3 p-values.


M3 factor-coordinate continuity: each monthly fold's PCA basis is orthogonally Procrustes-aligned to the immediately preceding fold's basis in the common M0 feature-coordinate space, using train-fitted PCA loadings only. The same rotation is applied to that fold's train and OOS factor scores before train-only factor standardization. The aligned basis is stored in each fold checkpoint and restored on resume. Adjacent-fold mean loading cosine and minimum principal cosine are reported descriptively; no unregistered numerical cutoff is imposed. If the selected factor dimension changes, execution hard-fails rather than padding, truncating or pooling incompatible coordinates.


M3 support threshold gate: before real-data walk-forward, run `diagnose_m3_support.py`. The command writes the preflight results directly to `reports/h6_m3_preflight_report.md`; machine-readable CSV intermediates are not part of the repository output. This pre-OOS diagnostic fits train-only PCA transforms and counts unique, target-end-purged training outcomes with complete M0/PCA input availability by instrument, horizon and historical period across expanding folds; it does not fit target quantile models or inspect OOS performance. The owner must review the period-count distribution and freeze one positive minimum number of complete observations per period before opening M3 OOS results. The chosen value is an explicit run argument and is bound into the checkpoint manifest. M3 local support passes only when the latest fully matured fold's train profile contains at least that minimum in at least three of the four registered historical periods. No threshold is guessed or selected from OOS performance.


M3 factor-stability threshold gate: the same pre-OOS diagnostic also fits only the fold-local PCA transforms (no target quantile models and no OOS inference) and reports adjacent-fold minimum principal cosine after Procrustes alignment. The owner must review this distribution and freeze a minimum acceptable adjacent-fold principal cosine in [0, 1] before M3 OOS results are opened. The threshold is an explicit run argument, included in the checkpoint manifest and local stability gate. It is not tuned against OOS outcomes.


### M3 owner decision — fixed PCA dimension and pre-OOS gates (2026-12-23)

The owner approved the following pre-OOS resolution after reviewing `h6_m3_preflight_report.md`:

- M3 uses exactly eight PCA components in every valid outer fold. This replaces only M3's prior minimum-components-for-90%-variance selection rule. HMM-A retains its original 90%-variance/max-eight rule and is not changed.
- A fold with fewer than eight complete train-only M0 rows, or effective centered coordinate rank below eight, is marked `INVALID_TRANSFORM`; its canonical OOS dates remain in the output with unavailable factor/profile values. No padding or reduced-dimensional substitute is allowed.
- Minimum purged training support is fixed at 400 observations in at least three of the four registered historical periods.
- Minimum adjacent-fold PCA subspace principal cosine is fixed at 0.5. The gate is diagnostic/stability-only: failure does not suppress the 20 raw M3 hypothesis tests, but it prevents the affected profiles from passing the local stability gate. No threshold relaxation is allowed after OOS.
- The eight-component setting and both thresholds are included in the checkpoint manifest and run metadata. Any earlier partial M3 output/checkpoint set must not be mixed with this configuration; use a fresh output directory.

The fixed-eight transform must be rerun through the non-OOS preflight before M3 execution. Confirm that the 400-observation support requirement remains feasible and report the new adjacent-fold cosine distribution. Only then run the 443-fold M3 walk-forward with the frozen settings. The final prospective family remains 140 raw p-values: EDA 40 + HMM-A 40 + HMM-B 40 + M3 20.


## 24. M3 real-data outcome and closure (2026-12-23)

The owner-reviewed M3 run completed 443 monthly folds and emitted 20/20 confirmatory tests. No instrument × horizon profile passed the complete registered local stability gate (0/20). The minimum adjacent-fold principal cosine was 0.03634 versus the frozen minimum 0.5. OOS out-of-domain shares were approximately 82.9%–83.7%. The run produced 8,860 fit records and 2,114 successful quantile fits; unavailable fixed-eight PCA transforms in early folds materially limit fit coverage.

**Verdict: M3 KILLED for the registered specification.** No individual instrument/horizon profile is a stability survivor. Raw nominal p-values do not override the local stability gate. No post-outcome tuning or threshold relaxation is permitted.

The 20 original raw M3 p-values remain in the prospective 140-hypothesis family. Final Holm(140) must use full-precision raw p-values for EDA 40 + HMM-A 40 + HMM-B 40 + M3 20. Rounded Markdown p-values and intermediate Holm-adjusted EDA values are not valid substitutes. The machine-readable inference artifacts remain local and must be retrieved from the corresponding run directories. The next and final registered H6 action is exact Holm(140), verification of all 140 family members/statuses, and a consolidated H6 closure record.



### Owner decision — final Holm(140) omitted; four EDA local survivors retained (2026-12-23)

The owner elected not to execute the final prospective Holm(140). This supersedes the earlier next-action statement in the M3 closure section.

The decision is based on the status and decision relevance of the registered branches, not runtime cost:
- EDA K2 and K3 are both KILLED at branch level.
- HMM-A, HMM-B and M3 are KILLED; none has any instrument × horizon profile passing its mandatory local stability gate.
- Therefore, the final global adjustment cannot change the closure of those branches, repair failed stability or create a valid profile for promotion.
- Four individual EDA cells already passed both their local stability gates and the intermediate Holm(40). They are retained as LOCAL_SURVIVORS for further research.

Retained cells and exact EDA-family adjusted p-values:
1. NASDAQ100_INDEX, H20, K2: raw p 1.83574328e-07; Holm(40) p 6.608675807e-06.
2. NASDAQ100_INDEX, H5, K3: raw p 2.365344647e-07; Holm(40) p 8.278706266e-06.
3. GOLD_FUT_YAHOO, H20, K2: raw p 2.635914232e-06; Holm(40) p 8.698516964e-05.
4. SP500_INDEX, H20, K2: raw p 8.153842133e-05; Holm(40) p 0.002119998955.

The four cells are research candidates only. They are not causal findings, validated trading signals, Selector inputs or evidence that either EDA branch survived.

The omitted Holm(140) would test the additional claim of family-wide FWER 5% across the full prospective family. That claim is not evaluated and must not be made. The omission does not invalidate the already completed EDA Holm(40), but neither does Holm(40) establish global significance across all 140 hypotheses.

Next direction: C9 Factor / Residual Decomposition, starting with design review. No C9 implementation, model search or OOS execution is authorized by this status note.
