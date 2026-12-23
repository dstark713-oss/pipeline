# C9.2 Feature Exploration — Научно-исследовательская версия

**Статус:** самостоятельная версия кандидатов, не feature freeze. Это один из четырёх входов для итогового синтеза.

## 1. Релевантные эмпирические результаты

### 1.1. Многомасштабная реализованная волатильность

**Corsi (2009), “A Simple Approximate Long-Memory Model of Realized Volatility”, Journal of Financial Econometrics.** HAR-RV раскладывает динамику realized volatility на дневной, недельный и месячный масштабы. Автор показывает, что такая простая структура воспроизводит эмпирические свойства волатильности и даёт хорошие прогнозы. Ограничение: это задача прогноза волатильности, а не направления доходности; оригинальные RV часто строятся из intraday данных. Применение: обосновывает несколько временных масштабов и коротко/длинное отношение волатильности, но не конкретно окно 20/60. https://academic.oup.com/jfec/article/7/2/174/856522

### 1.2. Volatility-of-volatility

**Grassi & Santucci de Magistris (2015), “It's all about volatility of volatility”, Journal of Empirical Finance.** Двухфакторная стохастическая модель с time-varying HAR показывает, что vol-of-vol медленного фактора увеличивается в кризис и связано с большей persistence и variability. Ограничение: это конкретная модель и equity-данные; rolling std от ряда volatility не доказан как лучший proxy и не является направленным предиктором. Применение: vol-of-vol оправдан как кандидат для BTC RESIDUAL, где EDA обнаружила особенно тяжёлые хвосты и высокий масштаб. https://www.sciencedirect.com/science/article/abs/pii/S0927539814001157

**Tsakou et al. (2021), “Forecasting realized volatility: The role of implied volatility, leverage effect, overnight returns, and volatility of realized volatility”.** HAR-расширения на 10 международных фондовых индексах показывают, что vol-of-realized-vol улучшает прогноз для США, но не является универсальной добавкой для всех рынков. Ограничение: volatility forecast, а не direction; неоднородность между рынками. Применение: включать vol-of-vol в кандидатный набор, но не считать его обязательным для каждого потока. https://onlinelibrary.wiley.com/doi/10.1002/fut.22241

### 1.3. Time-series momentum: сильная общая литература, противоречивые crypto-результаты

**Moskowitz, Ooi & Pedersen (2012), “Time Series Momentum”, Journal of Financial Economics.** На 58 ликвидных futures/forward инструментах за более чем 25 лет обнаружена persistence собственных доходностей на горизонтах примерно 1–12 месяцев и частичный reversal на более длинных горизонтах. Ограничение: месячная частота и futures/forwards; это не подтверждает конкретно 20- или 60-дневный momentum компонентных рядов C9. Применение: own-component momentum заслуживает теста, но окна должны быть гипотезами, а не догмой. https://www.sciencedirect.com/science/article/pii/S0304405X11002613

**Grobys & Sapkota (2019), “Cryptocurrencies and momentum”, Economics Letters.** Исследование 143 криптовалют в 2014–2018 не обнаружило статистически значимой отдачи momentum-стратегии. Это важный отрицательный результат. Ограничение: иной период, cross-section и конкретная portfolio strategy; не опровергает все формы BTC time-series momentum. Применение: не предполагать, что momentum в BTC работает по аналогии с futures. https://www.sciencedirect.com/science/article/pii/S0165176519301077

**Cheah, Luo, Zhang & Sung (2022), “Predictability of bitcoin returns”, The European Journal of Finance.** Широкое сравнение переменных показало, что time-series momentum, economic policy uncertainty и financial uncertainty превосходили другие предикторы в их in-sample, out-of-sample и allocation tests. Это противоречит предыдущему crypto-null результату, что подчёркивает зависимость вывода от выборки, спецификации и реализации. Ограничение: не компонентные daily labels C9. Применение: momentum для BTC — открытая гипотеза с неоднозначным prior evidence. https://www.tandfonline.com/doi/abs/10.1080/1351847X.2020.1835685

### 1.4. Residual momentum: концептуально близко, но перенос ограничен

**Blitz, Huij & Martens (2011), “Residual Momentum”, Journal of Empirical Finance.** Cross-sectional stock ranking по residual returns вместо total returns показал более высокие risk-adjusted результаты и более стабильное поведение в их выборке. Ключевое ограничение: это cross-sectional stock-selection, а не time-series прогноз остатка одного индекса или BTC. Применение: концептуально поддерживает вопрос, несёт ли residual самостоятельную directional information, но не доказывает, что собственный residual momentum 60 интервалов работает в C9. https://www.sciencedirect.com/science/article/pii/S0927539811000041

### 1.5. Bitcoin volatility: короткий горизонт, jumps и смена режимов

**Bergsli, Lind, Molnár & Polasik (2022), “Forecasting volatility of Bitcoin”, Research in International Business and Finance.** Сравнение GARCH и HAR на realized variance из high-frequency данных показывает, что HAR на realized variance превосходит GARCH на daily data, особенно для короткого горизонта. Ограничение: прогноз volatility, не направления; другая частота измерения. Применение: BTC-компоненты требуют явного volatility-state описания. https://ideas.repec.org/a/eee/riibaf/v59y2022ics0275531921001616.html

**“Bitcoin at High Frequency” (2019).** На intraday Bitcoin данных отмечены long memory и leverage effects в realized volatility; предсказуемость волатильности менялась после 2017 года, а leverage-компонента улучшала прогнозы. Ограничение: high-frequency setup; нельзя механически перенести метрики на daily component returns. Применение: возможная будущая проверка downside/asymmetric volatility, но не обязательный признак текущего минимального набора. https://www.mdpi.com/1911-8074/12/1/36

### 1.6. Не следует заранее считать нелинейную модель лучшей

**Branco, Rubesam & Zevallos (2024), “Forecasting realized volatility: Does anything beat linear models?”, Journal of Empirical Finance.** На десяти мировых фондовых индексах за 2000–2021 дополнительные predictors помогали на daily/weekly volatility forecast, но авторы не нашли общего статистического превосходства nonlinear ML над простыми линейными моделями. Ограничение: это volatility forecasting, не directional classification C9; нелинейность в наших компонентах не исключена. Применение: тяжёлые хвосты не являются достаточным поводом сразу строить сложный нелинейный feature set. https://www.sciencedirect.com/science/article/pii/S0927539824000598

## 2. Сводка evidence → candidate family

| Семейство | Основание | Что может измерять |
|---|---|---|
| Реализованная волатильность | HAR-RV | Текущий масштаб/риск |
| Короткая/длинная волатильность | Multi-horizon HAR | Относительное сжатие/расширение |
| Vol-of-vol | Stochastic volatility / HAR extensions | Нестабильность самой волатильности |
| Momentum компонента | Time-series momentum; смешанные BTC результаты | Направленная persistence |
| Residual momentum | Cross-sectional residual momentum, с оговоркой переноса | Самостоятельная directional information остатка |
| Downside volatility | Bitcoin leverage/high-frequency evidence | Асимметричный стресс |

## 3. Научно-исследовательская версия признаков

Это самостоятельный кандидатный набор, а не итоговый список.

### NASDAQ FACTOR
- realized volatility 60;
- realized volatility ratio 20/60;
- volatility-of-volatility 60;
- slope тренда компоненты за 60 интервалов.

Логика: факторная компонента объясняет большую долю дисперсии NASDAQ и показывает magnitude dependence. Многомасштабная волатильность описывает scale state, vol-of-vol — нестабильность этого состояния, slope — отдельную directional гипотезу.

### NASDAQ RESIDUAL
- realized volatility 20;
- slope компоненты за 20 интервалов;
- own-component momentum 60.

Логика: остаток тише FACTOR, но сохраняет тяжёлые хвосты и magnitude dependence. Короткая волатильность реагирует на локальные остаточные шоки; slope и momentum проверяют направленную память за пределами общей факторной части. Residual Momentum — только аналогия, не прямое доказательство.

### BTC FACTOR
- own-component momentum 60;
- own-component momentum 20;
- realized volatility 60.

Логика: факторная часть меньше по дисперсии, но её масштаб менялся во времени, а коэффициенты нестабильнее NASDAQ. Два горизонта momentum проверяют направление, RV60 задаёт медленный масштабный контекст. Из-за противоречивых BTC momentum результатов эти признаки являются гипотезой, не ожиданием успеха.

### BTC RESIDUAL
- volatility-of-volatility 20;
- realized volatility 20;
- realized volatility ratio 20/60;
- slope компоненты за 20 интервалов.

Логика: это доминирующий высоковолатильный, тяжёлохвостый компонент. Приоритет — уровень, нестабильность и ускорение волатильности; slope остаётся отдельной направленной гипотезой.

## 4. Операциональные риски и определения

1. **Realized volatility:** зафиксировать, используем ли rolling std доходностей или sqrt(sum of squared returns). Это разные статистики при ненулевом среднем.
2. **Vol-of-vol:** определить входной ряд и оператор. Один вариант — rolling std от prior-only RV ряда. Не смешивать variance и volatility.
3. **Ratio:** определить denominator floor/защиту от почти нулевого знаменателя; решить ratio или log-ratio до OOS.
4. **Slope:** raw price-level slope зависит от масштаба цены. Предпочтительнее slope log-price или cumulative component log-return; рассмотреть volatility-normalized slope.
5. **Redundancy:** momentum 20 и slope 20 могут почти дублировать друг друга. Не оставлять оба автоматически.
6. **PIT:** каждый feature на D использует только завершённые компонентные наблюдения строго до D.
7. **Interpretation:** высокая дисперсия и heavy tails мотивируют исследование, но не доказывают directional prediction.
8. **Transferability:** HAR литература в основном про volatility; residual momentum cross-sectional; broad futures momentum месячный; crypto momentum результаты конфликтуют.

## 5. Вывод научного слоя

Литература поддерживает двухосевую архитектуру: **directional memory** и **volatility-state description**. Многомасштабная волатильность и vol-of-vol имеют основания в эмпирических работах. Momentum для BTC остаётся неоднозначным. Residual momentum из фондовой cross-section не переносится автоматически на временной ряд компоненты. Тяжёлые хвосты не оправдывают усложнение модели без сравнительного OOS теста.

Научная версия должна быть сопоставлена с Research Agent proposal, независимой версией Qwen и предложением владельца. Она не является финальным C9 feature freeze.
