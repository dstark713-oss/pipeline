# H6 / Feature Expansion — EDA-only feature pool (Layer 1)

**Владелец:** Research Architect  
**Подготовил:** ChatGPT Research Agent  
**Дата:** 2026-12-19  
**Статус:** PROPOSED FEATURE REGISTER / ОЖИДАЕТ РЕВЬЮ QWEN ДЛЯ LAYER 2 / НЕ РАЗРЕШЁН К РАСЧЁТУ ИЛИ OOS  
**Область:** только первый слой признаков и сокращённый вход условно-статистического бейзлайна.

## 0. Жёсткая граница происхождения

Единственный источник идей для этого документа — завершённый Stage 4 EDA:
- `docs/research/global_macro_trading/reports/eda/eda_atlas.md`
- `docs/research/global_macro_trading/reports/eda/eda_for_review.md`
- `docs/research/global_macro_trading/EDA_DESIGN.md` — только как спецификация того, что входило в EDA, не как свидетельство эмпирического результата.

**Запрещённые источники:** любые материалы и результаты после EDA, включая Stage 5 hypothesis map, H1/H3/C4/C5/C9, Selector, Sizing, прежние модели, их feature lists, тесты, OOS-отчёты и любые последующие исследования. То, что эти материалы доступны в репозитории, не даёт разрешения их читать для генерации признаков. В рамках данной работы считаем, что их не существует.

В частности, `stage5_hypothesis_map.md`, `claude_independent_hypotheses.md`, `user_authored_architecture.md` и `stage5_research_roadmap.md` не использовались как источники признаков. Это не первичные EDA-результаты.

## 1. Как трактуется «подтверждено EDA»

EDA — описательное исследование. Его корреляции не скорректированы на множественные проверки и временную зависимость; EDA не содержал p-values, OOS-валидации или причинной идентификации.

Поэтому в этом реестре:
- «обнаружено / подтверждено EDA» означает, что соответствующая структура реально присутствует в описательном EDA-выводе;
- это **не означает**, что признак статистически значим, предсказывает будущую доходность или является alpha;
- EDA-наблюдение служит только основанием включить заранее определённый кандидат в пул;
- вся проверка предсказательной ценности и устойчивости выполняется позже с заранее зарегистрированной поправкой на множественные проверки.

Не превращать величину EDA-корреляции в вес признака и не ранжировать признаки по EDA-эффекту.

## 2. Единица моделирования и доступность

- Все модели этой авторской ветки — строго per-ticker: отдельная модель для каждого из десяти целевых инструментов.
- Горизонты будущей доходности: H5 и H20.
- Tradable/research targets: IMOEX, RGBI, CNYRUB_TOM, SP500_INDEX, NASDAQ100_INDEX, BTCUSDT_SPOT, ETHUSDT_SPOT, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, COPPER_FUT_YAHOO.
- Маркеры: DXY, VIX, US10Y, US5Y, US13W. Они могут выступать предикторами, но не отдельными целями этой ветки.
- CNYRUBF и IMOEXF — только объёмные прокси; в этот price-feature pool не входят.
- BTC/ETH weekend return остаётся отдельным интервалом и не смешивается с обычной дневной доходностью.
- Для Brent/Gold/Copper сохраняется `VENDOR_CONTINUOUS_ASSUMPTION`.

Все признаки на дату решения должны быть доступны до decision timestamp. Межрыночные сравнения используют точные интервалы start/end, а не приблизительное совпадение календарных дат. Никакого forward-fill, синтетических баров или нулевой импутации.

## 3. Layer 1 — прямые признаки из наблюдений EDA

Слой 1 включает простые вычислимые преобразования тех характеристик, которые реально описаны в EDA: собственные доходности и их лаговая зависимость, зависимость модулей/квадратов доходности, rolling volatility и её временная изменчивость, межрыночные зависимости, lead/lag-связи, распределения и асимметрия.

### L1-A. Собственная динамика доходности

**Основание EDA:** EDA рассчитывал автокорреляцию log returns на лагах 1, 2, 3, 5, 10, 20, 40, 60, 120, 240; отдельно исследовал накопленные движения на коротких и длинных окнах и направленную persistence/reversal как предмет descriptive screening. В отчёте линейная ACF доходностей в целом невелика, поэтому эти признаки включаются как широкий кандидатный блок, а не как заранее подтверждённый momentum edge.

Кандидаты:
- лаговая log return: (r_{t-k}), (k in {1,2,3,5,10,20,40,60,120,240});
- накопленная log return: (R_{t-k+1:t}), (k in {1,2,3,5,10,20,40,60,120,240}).

Каждый лаг означает доступное предшествующее наблюдение данного инструмента, а не универсальный календарный день. Для ставок используются изменения в basis points, не log returns.

### L1-B. Кластеризация амплитуды собственных движений

**Основание EDA:** абсолютные и квадратные доходности имеют заметную положительную автокорреляцию у ряда инструментов; особенно выделяются US13W, RGBI, CNY/RUB, IMOEX, S&P 500 и Nasdaq 100. Это наблюдение не переносится в утверждение о направленной предсказуемости.

Кандидаты:
- (|r_{t-k}|), (k in {1,2,3,5,10,20});
- (r^2_{t-k}), (k in {1,2,3,5,10,20}).

### L1-C. Rolling scale и временная изменчивость

**Основание EDA:** EDA содержал segment-aware rolling volatility на окнах 63/126/252; значительное число rolling summaries имело CV выше 0.5; также наблюдалась разница волатильности между половинами истории у ряда инструментов.

Кандидаты:
- rolling standard deviation log returns на окнах 63, 126 и 252 доступных наблюдения;
- rolling mean absolute return на тех же окнах;
- rolling mean squared return на тех же окнах;
- отношения масштабов RV63/RV126 и RV63/RV252 как простые нормированные представления уже обнаруженной временной изменчивости.

Для ставок и доходностей применяются соответствующие изменения в bps. Расчёты не пересекают continuity gaps. Не использовать full-sample quantile thresholds из EDA как live thresholds.

### L1-D. Лаговые внешние доходности и изменения маркеров

**Основание EDA:** EDA исследовал межрыночные зависимости на точных совпадающих интервалах и directional lead/lag на лагах 1, 2, 3, 5, 10 и 20 общих наблюдений. В числе крупнейших описательных связей: CNY/RUB → RGBI; S&P 500/Nasdaq/VIX → IMOEX; BTC ↔ ETH; Nasdaq/S&P ↔ VIX; Brent/Copper; DXY/Gold; ставки US10Y/US5Y/US13W.

Кандидаты:
- лаговые доходности и изменения маркеров на лагах ({1,2,3,5,10,20});
- накопленные внешние доходности/изменения на предшествующих окнах ({1,2,3,5,10,20});
- только заранее зафиксированные target-source пары из EDA-карты ниже.

Маркерные преобразования:
- DXY и VIX: log return;
- US10Y, US5Y, US13W: изменение доходности в basis points.

**EDA-derived pair map для Layer 1:**

| Target | Предварительно разрешённые источники по EDA |
|---|---|
| IMOEX | SP500_INDEX, NASDAQ100_INDEX, VIX, BRENT_FUT_YAHOO, COPPER_FUT_YAHOO, RGBI |
| RGBI | CNYRUB_TOM, IMOEX, SP500_INDEX, NASDAQ100_INDEX, VIX, DXY |
| CNYRUB_TOM | BRENT_FUT_YAHOO, RGBI |
| SP500_INDEX | NASDAQ100_INDEX, VIX, BTCUSDT_SPOT, ETHUSDT_SPOT, COPPER_FUT_YAHOO, US5Y, US10Y |
| NASDAQ100_INDEX | SP500_INDEX, VIX, BTCUSDT_SPOT, ETHUSDT_SPOT, COPPER_FUT_YAHOO |
| BTCUSDT_SPOT | ETHUSDT_SPOT, SP500_INDEX, NASDAQ100_INDEX, VIX |
| ETHUSDT_SPOT | BTCUSDT_SPOT, SP500_INDEX, NASDAQ100_INDEX, VIX |
| BRENT_FUT_YAHOO | COPPER_FUT_YAHOO, IMOEX, US10Y, US5Y, CNYRUB_TOM |
| GOLD_FUT_YAHOO | DXY, COPPER_FUT_YAHOO, US5Y, US10Y |
| COPPER_FUT_YAHOO | BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, SP500_INDEX, IMOEX, DXY, VIX |

Это allowlist, а не утверждение о причинности и не выбор «лучших» предикторов. Он составлен из пар, явно представленных в EDA cross-asset/conditional/lead-lag таблицах. Для каждой пары в будущем разрешаются только лаговые/накопленные значения, доступные на момент решения и рассчитанные на корректно сопоставленных интервалах.

### L1-E. Изменение межрыночной зависимости

**Основание EDA:** EDA показал расхождение Pearson и Spearman для некоторых пар, а также различия conditional Spearman между высокими и низкими значениями (|A|). Это мотивирует проверку меняющейся зависимости, но не доказывает нелинейную предсказуемость.

Кандидаты только для заранее разрешённых пар из L1-D:
- trailing Pearson correlation на 63 и 126 совпадающих интервалах;
- trailing Spearman correlation на 63 и 126 совпадающих интервалах.

Окна формируются только из точных совпадающих start/end интервалов. Если эффективной поддержки недостаточно, значение отсутствует; нельзя расширять окно постфактум или подменять отсутствие нулём. Параметры корреляции и минимальная поддержка должны быть зафиксированы в итоговом протоколе до тестов.

### L1-F. Отдельный crypto weekend input

**Основание EDA:** EDA specification отдельно фиксирует Friday-to-Sunday BTC/ETH weekend return и запрещает смешивать его с обычными дневными интервалами.

Кандидаты:
- отдельная BTC weekend log return;
- отдельная ETH weekend log return;
- доступная предшествующая weekend return второго crypto-актива как cross-asset input, если точные интервалы сопоставимы.

### L1-G. Распределительные характеристики: ограничение

EDA описал тяжёлые хвосты, асимметрию, эксцесс и квантильные характеристики распределений. Однако опубликованные таблицы в основном являются full-sample описанием. Поэтому **full-sample skewness, kurtosis, quantiles и tail cutoffs не могут непосредственно становиться признаками на каждой дате**.

В Layer 1 не включаются ретроспективные full-sample статистики как будто они были известны в прошлом. Rolling skewness/kurtosis, empirical ranks, tail-frequency counters и downside-sequence features не включаются автоматически в Layer 1: это кандидаты Layer 2, если Qwen сможет вывести их как простые PIT-признаки из конкретных EDA-наблюдений без обращения к любым post-EDA источникам.

## 4. Сокращённый пул для условно-статистического бейзлайна

Задача бейзлайна — найти исторические ситуации, похожие на текущую, и получить эмпирическое условное распределение будущих доходностей H5/H20. Это не отдельный обучаемый сложный предиктор и не набор торговых индикаторов.

**Минимальный общий локальный вектор для каждого target ticker:**
1. собственная накопленная log return за 5 наблюдений;
2. собственная накопленная log return за 20 наблюдений;
3. собственная rolling volatility за 63 наблюдения.

**Один внешний координатный канал на target**, выбранный заранее из EDA pair map. Предварительные кандидаты:
- IMOEX: lagged SP500_INDEX return;
- RGBI: lagged CNYRUB_TOM change;
- CNYRUB_TOM: lagged BRENT_FUT_YAHOO return;
- SP500_INDEX: lagged VIX return;
- NASDAQ100_INDEX: lagged SP500_INDEX return;
- BTCUSDT_SPOT: lagged ETHUSDT_SPOT return;
- ETHUSDT_SPOT: lagged BTCUSDT_SPOT return;
- BRENT_FUT_YAHOO: lagged COPPER_FUT_YAHOO return;
- GOLD_FUT_YAHOO: lagged DXY return;
- COPPER_FUT_YAHOO: lagged BRENT_FUT_YAHOO return.

Таким образом, базовый matching vector содержит четыре координаты на тикер. Источник внешнего канала не выбирается по будущим результатам и не меняется между H5/H20. Сдвиг и способ точного interval matching фиксируются до тестов.

Это намеренно очень короткий вектор: nearest-neighbour matching в высокой размерности теряет смысл из-за разреженности пространства. Более широкий Layer 1 принадлежит регуляризованной линейной модели и нелинейным моделям, но не условно-статистическому matching baseline.

**Ранжирование:** медиана эмпирического будущего cumulative log return по найденным историческим аналогам — основной ranking statistic. Mean не заменяет median постфактум. Отдельный случайный TOP-5 — ориентир/benchmark, не статистический тест.

## 5. Что сознательно не включено

- RSI, MACD, stochastic, ADX, Bollinger bands, moving-average crossovers и любые аналоги под переименованными названиями.
- Candlestick/price-action patterns, chart patterns, breakout rules, support/resistance, «трендовые» или «перекупленность» эвристики.
- Ручные market regimes и labels типа risk-on/risk-off.
- Фундаментальные и информационные признаки.
- Любые признаки, подсказанные Stage 5+ или последующими моделями/тестами.
- Сложные feature interactions, learned embeddings, PCA/autoencoders и субмодели.
- Full-sample retrospective statistics, future labels, target leakage.
- Полный попарный cross-asset feature grid: он не обоснован конкретными EDA-результатами и резко увеличил бы число гипотез.

## 6. Контроль размера пространства и происхождения

До расчёта признаков создаётся machine-readable feature registry с полями:
- feature_id;
- формула;
- target ticker / source ticker;
- окно/лаг;
- EDA source path + heading/table;
- тип основания: direct EDA finding / deterministic transformation;
- PIT availability rule;
- continuity/calendar rule;
- layer (L1 / L1 conditional baseline);
- status (proposed / accepted / excluded);
- причина исключения, если применимо.

Каждый признак должен иметь конкретную EDA-ссылку. Если точного источника нет, признак исключается, а не «обосновывается» общими знаниями.

Не выполнять автоматическую генерацию всех возможных комбинаций. Feature pool фиксируется до моделирования. Никакие признаки не добавляются после просмотра OOS результатов в рамках этого зарегистрированного семейства.

## 7. Важные ограничения интерпретации

- EDA correlations unadjusted for multiplicity and serial dependence. Их наличие не равно значимости.
- Lead/lag — successive common observations, а не единая длительность в календарных днях.
- Conditional dependence tables — full-sample retrospective summaries; в live feature construction применяются только trailing, point-in-time оценки.
- Overlapping rolling windows зависимы.
- Для Brent/Gold/Copper остаётся vendor-continuous assumption.
- EDA описывал 15 priced/market series; объёмные прокси исключены.
- Все будущие тесты должны учитывать временную зависимость, перекрытие H5/H20 и всю зарегистрированную семью признаков/моделей/горизонтов. Feature selection не может проводиться по OOS.

## 8. Открытые вопросы, которые не решаются этим документом

- Точная модель регуляризации и её гиперпараметры.
- Конкретный дизайн linear / shallow tree / minimal boosting.
- Точная процедура поиска исторических аналогов и минимальный объём соседей.
- Полный протокол multiplicity correction и иерархия confirmatory/secondary claims.
- Walk-forward/OOS split и правила support.
- Точный бинарный target и квинтильная конструкция, включая universe of labels и tie handling.

Эти решения должны быть зафиксированы до тестирования. Данный документ фиксирует только допустимое пространство признаков и сокращённый matching input.
