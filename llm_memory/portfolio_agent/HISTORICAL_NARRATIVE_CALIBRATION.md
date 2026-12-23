# Historical Narrative Prior v0.2

Дата фиксации: 2026-12-17  
Статус: qualitative historical prior; не является статистической калибровкой прогнозов.

## 1. Назначение и границы

Документ фиксирует исторические причинно-следственные контексты российского рынка и ключевых групп эмитентов, чтобы улучшить интерпретацию текущего состояния рынка/режима, словесных оценок тикеров и Compilation в Portfolio Agent.

Это самостоятельный desk-research проход по публичным историческим источникам. Владелец не предоставлял исторические CSV, ценовые датасеты или ежедневные PM-отчёты. Не использовались Python, количественное переобучение или изменение весов модели.

Документ:
- корректирует качественную модель причин и ограничений бизнеса;
- формирует проверяемые гипотезы и контрфакторы для будущих ежедневных оценок;
- помогает избегать повторяющихся ошибок интерпретации режимов.

Документ НЕ:
- обучает базовую модель и не меняет её параметры;
- доказывает точность словесных оценок состояния или ожиданий;
- создаёт самостоятельные торговые сигналы;
- заменяет свежие Quant, valuation, отчётность и текущие новости;
- подтверждает, что перечисленные исторические факторы полностью объясняют доходности акций.

Исторические источники часто опубликованы после описываемого периода. Их можно использовать для реконструкции общего режима и корпоративной истории, но нельзя задним числом приписывать инвестору знание, которого на конкретную дату ещё не было. При принятии конкретного решения необходим отдельный point-in-time news check.

## 2. Главные режимные выводы

### 2022: шок, финансовая сегментация и адаптация

Февральский шок изменил не только ожидания прибыли, но и саму инфраструктуру рынка: остановка торгов акциями и срочными инструментами, ограничения расчётов и движения капитала, сегментация onshore/offshore активов, перестройка внешней торговли и логистики. Постепенное возобновление торгов и снижение экстренной ставки были признаками финансовой стабилизации, но не означали восстановления прежней инвестиционной среды.

**Reasoning correction**
- Не приравнивать восстановление котировок после остановки торгов к нормализации фундаментальных рисков.
- Разделять market functioning, операционную адаптацию, восстановление прибыли и инвестиционную привлекательность.
- Для экспортёров анализировать доступность расчётов, покупателей, флота, страхования, логистики и дисконтов, а не только мировую цену товара.
- Для внутренних бизнесов учитывать миграцию спроса, доступность импортных компонентов, кадров и капитала.

### 2023: восстановление спроса с накоплением макродисбалансов

Российский рынок акций сильно восстановился, но рост сопровождался дефицитом труда, ускорением зарплат, восстановлением импорта, ослаблением рубля и усилением инфляционного давления. Повышение ключевой ставки в течение года показывало, что сильный номинальный и корпоративный рост способен одновременно ухудшать будущие финансовые условия.

**Reasoning correction**
- Не переводить оценку рынка в более позитивную категорию только из-за положительной доходности или сильной текущей отчётности.
- Различать восстановление с низкой базы, приток ликвидности, реальный рост производительности и инфляционное расширение номинальных показателей.
- Считать перегрев спроса потенциальным источником последующего ухудшения условий финансирования.
- Для каждого сектора оценивать, кто получает выгоду от роста спроса, а кто несёт рост затрат и ставки.

### 2024: высокая номинальная активность, дорогой капитал и инфраструктурные ограничения

Экономическая активность и прибыль многих компаний оставались высокими, но ограничения предложения, дефицит рабочей силы и инфляция вынудили ЦБ резко ужесточать политику. Дополнительно возникли инфраструктурные и регуляторные изменения, включая прекращение биржевых торгов долларом и евро в прежнем формате после санкций против MOEX, NCC и NSD.

**Reasoning correction**
- Не смешивать качество бизнеса с привлекательностью акции по текущей цене.
- При высокой ставке проверять стоимость капитала, рефинансирование, процентные расходы, чувствительность спроса и нормализованный FCF.
- Для банков учитывать не только рост кредитования и ROE, но и стоимость риска, капитал, ликвидность, регуляторные буферы и лаг ухудшения кредитного качества.
- Инфраструктурный риск оценивать отдельно от обычной волатильности и отдельно по валюте, расчётам, депозитарию, клирингу и доступу к рынку.

### 2025–2026: замедление кредитного цикла и неоднородная адаптация

Публичные материалы Банка России описывают заметное замедление кредитования после периода ускоренного роста 2022–2024 годов под влиянием жёсткой денежной и макропруденциальной политики. Одновременно санкционные ограничения продолжили менять нефтяную логистику, расчёты и доступ к технологиям. Внутренние компании столкнулись с неодинаковыми последствиями охлаждения спроса: платформы найма увидели снижение вакансий, рынок жилья зависел от перестройки льготной ипотеки и проектного финансирования, а кибербезопасность продолжала структурно расти, но с неровной динамикой заказов и денежных поступлений.

**Reasoning correction**
- Не использовать «высокая ставка» как универсальное объяснение. Важно, через какой канал она действует: стоимость фондирования, ипотечный спрос, CAPEX, кредитное качество, дисконтирование будущей прибыли или спрос клиентов.
- Замедление экономики может одновременно улучшать инфляционные перспективы и ухудшать прибыль циклических компаний.
- Структурный рост рынка не гарантирует ровного роста конкретного эмитента, конверсии отгрузок в выручку или прибыли в денежный поток.
- В санкционно чувствительных отраслях различать наличие спроса, способность исполнить контракт, логистику, страхование, расчёты и фактическую монетизацию.

## 3. Отраслевые и корпоративные нарративы

### Нефть и нефтепереработка: TATN, SIBN, LKOH, ROSN

Общий фактор — мировая цена нефти — недостаточен для оценки российских нефтяников. На денежный поток одновременно влияют Urals/Brent differential, география покупателей, транспортное плечо, фрахт и страхование, валютный курс, налоговый режим, объёмы добычи, переработка, внутренние цены топлива, ремонты НПЗ и санкции.

- **TATN:** сочетание добычи и переработки создаёт более сложную экспозицию, чем простая ставка на нефть. Внутренний топливный рынок, налоговая нагрузка, эффективность переработки и капитальная дисциплина могут смягчать или усиливать эффект экспортной конъюнктуры. Не считать сильный FCF одного периода доказательством его устойчивой нормализованной величины.
- **SIBN:** крупная вертикально интегрированная нефтяная компания с существенной нефтепереработкой. Нельзя автоматически считать её эквивалентом TATN: отличаются масштаб, структура активов, капиталоёмкость, долг и корпоративные риски. Санкционное включение Gazprom Neft в январе 2025 года усиливает необходимость отдельно оценивать экспортную логистику, контрагентов, сервисы и расчёты.
- **LKOH:** исторически важны денежная генерация, капитальная дисциплина и зарубежные активы. Однако зарубежная география, санкционные ограничения, доступность денежных средств и управляемость международных активов могут создавать риск, не отражённый в простом сравнении операционной маржи.
- **ROSN:** масштаб добычи и вертикальная интеграция не устраняют крупные проектные, долговые, капитальные и санкционные риски. Восточные и арктические проекты нельзя оценивать только по заявленной будущей мощности: критичны сроки, инфраструктура, флот, технологии, финансирование и возможность фактического экспорта.

**Portfolio interaction:** TATN, SIBN и ROSN имеют общий нефтяной фактор. Несколько позиций в секторе не являются полноценной диверсификацией. Внутри сектора вес должен учитывать не только качество компании, но и общую чувствительность к Urals, рублю, налогам, логистике и санкциям.

**Контрфакторы:** рост Brent может не улучшить FCF при расширении скидки, росте фрахта или налогов; ослабление рубля может поддержать рублёвую выручку, но сопровождаться инфляцией затрат и изменением налоговой нагрузки; высокая добыча не гарантирует рост распределяемого денежного потока.

### Банки и финансовая инфраструктура: SBER, DOMRF, MOEX

- **SBER:** устойчивость франшизы, масштаб депозитной базы, комиссионные доходы и технологическая инфраструктура важны, но не отменяют кредитного цикла. При ускоренном росте кредитов нельзя экстраполировать текущую прибыль без проверки стоимости риска, реструктуризаций, капитала, концентрации и качества корпоративных заёмщиков. При дорогом фондировании и замедлении экономики лаг между ростом портфеля и ухудшением качества активов особенно важен.
- **DOMRF:** оценка должна учитывать двойную связь с банковским циклом и жилищным рынком. Проектное финансирование, ипотека, льготные программы, стоимость фондирования и качество застройщиков образуют связанные, а не независимые факторы. Сокращение льготной ипотеки может влиять на объёмы сделок и новых проектов с лагом.
- **MOEX:** выручка зависит от торговой активности, волатильности, ставок, состава доступных инструментов, комиссий и инфраструктурных ограничений. После 2022 года локализация рынка и развитие срочных/валютных/денежных инструментов могли поддерживать внутреннюю активность, одновременно снижая международную связанность и меняя структуру доходов. Рост оборотов не равен автоматически устойчивому росту прибыли: нужно смотреть микс комиссий, процентные доходы, расходы и регулирование.

**Portfolio interaction:** SBER и DOMRF могут иметь общую чувствительность к кредитному и ставочному циклу, хотя бизнес-модели различаются. MOEX может получать выгоду от волатильности и активности рынка, но сам зависит от инфраструктуры и санкционных ограничений. Не считать финансовый сектор единым однородным фактором.

### Технологии и цифровые платформы: YDEX, POSI, HEAD, CNRU

- **YDEX:** корпоративная реструктуризация 2024 года и переход российского бизнеса под новую структуру владения — не косметическое событие, а изменение корпоративного периметра и структуры прав акционеров. Для оценки важны самостоятельная экономика сегментов, конкуренция, CAPEX на инфраструктуру, монетизация, регулирование и конверсия EBITDA в FCF. Исторические результаты прежней группы нельзя механически переносить на текущую структуру.
- **POSI:** спрос на кибербезопасность имеет структурный драйвер, включая импортозамещение и повышение требований к защите инфраструктуры. Но рост отгрузок не всегда равен признанной выручке и денежным поступлениям. История 2024 года показывает риск внутреннего исполнения плана и резкого расхождения фактических отгрузок с прежними ожиданиями; восстановление 2025 года не отменяет необходимости следить за оплатами, дебиторской задолженностью, капитализацией расходов, сезонностью и качеством прибыли.
- **HEAD:** рекрутинговая платформа имеет сильный сетевой эффект и высокую операционную масштабируемость, но выручка зависит от активности работодателей и состояния рынка труда. Дефицит работников в 2023–2024 годах поддерживал спрос на найм; охлаждение рынка в 2025 году сопровождалось снижением вакансий и платящих клиентов. Низкая безработица сама по себе не означает высокий спрос на сервис: при замедлении найма вакансий может становиться меньше, даже если рынок труда остаётся напряжённым.
- **CNRU:** классифайд недвижимости зависит от числа сделок, активности продавцов и покупателей, ипотечных условий, первичного/вторичного рынка и рекламной монетизации. Высокая ставка и изменение льготной ипотеки могут сначала ударить по первичному рынку, но вторичный и коммерческий сегменты могут иметь иную динамику. После корпоративной реструктуризации и перехода к локальному тикеру необходимо учитывать историю листинга и ликвидности отдельно от истории операционного бизнеса.

**Portfolio interaction:** YDEX, POSI, HEAD и CNRU — не единый «технологический» фактор. У них разные драйверы: цифровая экосистема и CAPEX, корпоративные бюджеты на безопасность, найм и рынок труда, сделки с недвижимостью и ипотека соответственно.

### Транспорт и логистика: FESH, FLOT

- **FESH / FESCO:** перестройка внешней торговли после 2022 года создала возможности для новых маршрутов между Россией и азиатскими/дружественными рынками. Рост TEU и расширение флота/географии подтверждают операционную адаптацию, но не гарантируют пропорционального роста маржи и прибыли. В 2025 году опубликованные компанией результаты показали существенное снижение EBITDA и убыток при росте части физических объёмов: сильный пример того, почему throughput нельзя считать достаточным proxy доходности.
- **FLOT / Sovcomflot:** экономика зависит от ставок фрахта, доступности судов, страхования, портов, санкционных ограничений, возраста/состава флота и возможности обслуживать контракты. Санкции могут одновременно менять ставки и ограничивать фактическую эксплуатацию судов. Высокие фрахтовые ставки не обязательно превращаются в свободный денежный поток, если часть флота простаивает или возникают ограничения по страхованию и портам.

**Portfolio interaction:** FESH и FLOT имеют общий транспортно-логистический контекст, но разные бизнес-модели: контейнерная и интермодальная логистика против танкерного флота и перевозки углеводородов. Их нельзя объединять в один механический фактор.

### Газ и LNG: NVTK

- **NVTK:** долгосрочный тезис LNG и ресурсной базы должен быть отделён от способности реализовать конкретные проекты. Arctic LNG 2 показал, что санкции, доступ к специализированным танкерам, судостроению, оборудованию, сервисам и покупателям способны задерживать запуск и экспорт даже при наличии ресурсов и построенных мощностей.
- Проектные планы и целевая мощность не равны коммерческому денежному потоку. Для оценки нужны подтверждённые отгрузки, доступность флота, загрузка линий, контракты, платежи, CAPEX и сроки ввода.
- NVTK имеет иной факторный профиль, чем нефтяные компании: LNG-инфраструктура и капиталоёмкие долгосрочные проекты сильнее зависят от специализированной технологии и логистики.

## 4. Обязательные поправки к ежедневному reasoning

1. **Режим условен.** Любой макрофактор интерпретировать через причину, канал передачи, лаг и секторную чувствительность. Не использовать универсальные правила «ставка вверх = SHORT» или «рубль вниз = LONG экспортёрам».
2. **Номинальный рост не равен реальному улучшению.** Проверять объём, цену, микс, маржу, затраты, оборотный капитал и денежную конверсию.
3. **Операционный рост не равен акционерной доходности.** Проверять CAPEX, финансирование, долг, дивиденды, корпоративные права, ликвидность и valuation.
4. **Санкционный риск конкретен.** Разделять прямое включение эмитента/дочки/судна, ограничения на оборудование и сервисы, вторичные риски контрагентов, расчётную инфраструктуру и фактическую исполнимость экспорта.
5. **Ставочный лаг обязателен.** Не считать текущую прибыль банков, девелоперов, классифайдов и потребительских платформ устойчивой без оценки последующего влияния стоимости кредита и спроса.
6. **Общий фактор важнее формального числа тикеров.** Нефтяные бумаги, банковские/ипотечные экспозиции и транспортные компании могут иметь значимые общие драйверы. Маржинальный вклад в портфельный риск важнее количества позиций.
7. **Сильный бизнес не отменяет плохую точку входа.** Fundamentals помогают оценить качество и устойчивость, но не обходят quant eligibility и не заменяют valuation.
8. **Неопределённость не является медвежьим сигналом.** При недостатке доказательств прямо указывать «неопределённое»/«недостаточно данных», а не автоматически превращать нейтральное состояние в негативное.
9. **Исторические нарративы — prior, а не текущие факты.** Каждый текущий тезис перепроверять по свежей отчётности и новостям; историческая аналогия не является основанием для действия без актуального подтверждения.
10. **Фальсифицируемость.** Для существенного тезиса указывать, какое наблюдение подтвердит его, какое опровергнет и какой лаг ожидается.

## 5. Как использовать исторический prior в словесных оценках

- Не выводить текущее состояние или ожидание из одного исторического шаблона.
- Для каждого значимого фактора указывать причинный канал, лаг и его применимость к текущему режиму.
- Для рынка и каждого релевантного тикера использовать только три поля: текущее состояние; ожидание состояния на коротком горизонте; ожидание состояния на длинном горизонте.
- Использовать словарь и фиксированные горизонты из PORTFOLIO_AGENT_GOVERNANCE.md: короткий 1–4 недели, длинный 3–6 месяцев.
- Краткосрочный негатив не обязан отменять долгосрочное качество бизнеса; сильный долгосрочный тезис не обязан оправдывать ADD при плохом краткосрочном режиме.
- При недостатке point-in-time информации писать «неопределённое» или «недостаточно данных», не добавлять отдельную шкалу уверенности.
- Не повышать риск только потому, что нарратив стал убедительнее. Решение проходит Quant gate, Compilation, risk budget и portfolio interaction.

## 6. Ограничения текущего прохода и дальнейшее накопление

Этот документ — широкая качественная карта, а не полный разбор каждого эмитента и каждого исторического события. Для ряда компаний источники в основном корпоративные; корпоративные публикации полезны для фактов об операциях, но требуют независимой проверки интерпретации. Исторические сведения о 2026 году могут быть неполными или пересматриваться.

Следующий live-процесс:
- сохранять ex ante словесные оценки текущего состояния и ожиданий для рынка/тикеров, ключевые тезисы, контраргументы и условия опровержения;
- после созревания соответствующего горизонта отдельно оценивать ожидаемое и фактическое состояние, прогнозный тезис и решение;
- отмечать, какой именно механизм сработал/не сработал;
- не переписывать исходную словесную оценку;
- обновлять этот документ только при повторяемом свидетельстве или существенном новом структурном изменении;
- не превращать единичный эпизод в универсальное правило.

## 7. Источники и опорные материалы

### Режим и инфраструктура
- Bank of Russia, Annual Report 2022: остановка и поэтапное возобновление торгов, ограничения и меры стабилизации: https://www.cbr.ru/Collection/Collection/File/46299/ar_2022_e.pdf
- Bank of Russia, Monetary Policy Guidelines 2026–2028: нормализация банковского регулирования и макропруденциальные ограничения в 2023–2025: https://www.cbr.ru/Content/Document/File/180951/on_eng_2026%282027-2028%29.pdf
- Bank of Russia, Financial Market Development Programme 2026–2028: рост банковского кредитования в 2022–2024 и замедление с конца 2024/2025: https://www.cbr.ru/content/document/file/188053/fm_development_programe_2026-2028.pdf
- Moscow Exchange, Annual Report 2022: влияние санкций, сегментация рынка и инфраструктурные изменения: https://www.moex.com/files/4vpf5phsgc2kbrz7gf7jkzb4xj

### Нефть, газ и LNG
- U.S. Treasury, 10 January 2025: санкционные меры против Gazprom Neft, Surgutneftegas, судов и нефтесервисного сектора: https://home.treasury.gov/news/press-releases/jy2777
- U.S. EIA, Russia country analysis: структура добычи и экспортно-производственные данные: https://www.eia.gov/international/content/analysis/countries_long/russia/
- Reuters, 23 October 2025: санкции против Rosneft и Lukoil и их международные операционные экспозиции: https://www.reuters.com/business/energy/us-sanctioned-russian-oil-majors-rosneft-lukoil-2025-10-23/
- European Commission study on Arctic LNG 2: задержки, санкционные ограничения и специализированная инфраструктура: https://ec.europa.eu/info/law/better-regulation/api/download/090166e52a9a5a66
- U.S. State Department, February 2024: санкционные ограничения на инфраструктуру Arctic LNG 2: https://2021-2025.state.gov/imposing-measures-in-response-to-navalnys-death-and-two-years-of-russias-full-scale-war-against-ukraine/

### Транспорт и логистика
- FESCO Annual Report 2024: рост международных контейнерных перевозок и расширение маршрутов: https://ar2024.fesco.com/strategic-report/key-areas-activity-operational-overview
- FESCO, 2025 financial and operating results: рост части объёмов при снижении выручки/EBITDA и чистом убытке: https://www.fesco.ru/ru/press-center/news/finansovye-i-operatsionnye-rezultaty-deyatelnosti-transportnoy-gruppy-fesco-za-2025-god/
- Reuters, 7 March 2025: снижение результатов Sovcomflot и влияние санкций: https://www.reuters.com/business/autos-transportation/russian-tanker-group-sovcomflot-says-2024-net-profit-down-by-55-2025-03-07/

### Технологии и платформы
- Yandex N.V., 5 February 2024: соглашение о продаже российских бизнесов и корпоративной реструктуризации: https://ir.yandex/press-releases?id=05-02-2024&year=2024
- Yandex N.V., 17 May 2024: первоначальное закрытие сделки: https://ir.yandex/press-releases?id=01-17-05-2024&year=2024
- Positive Technologies Annual Report 2024: снижение оплаченных отгрузок относительно 2023 и причины внутреннего исполнения: https://ar2024.ptsecurity.com/financial-performance
- Positive Technologies Annual Report 2025: восстановление отгрузок, выручки и EBITDA: https://ar2025.ptsecurity.com/financial-results
- ACRA, HeadHunter rating analysis: сокращение платящих клиентов и вакансий в 2025 на фоне охлаждения рынка труда: https://www.acra-ratings.ru/press-releases/7125/?lang=ru
- HeadHunter, 2023 financial results: рост клиентской базы и выручки на фоне дефицита рабочей силы: https://investor.hh.ru/upload/iblock/b78/guahydvpbem6l8rll7crxic1pxu820w3/20240306_fin_result_2023.pdf
- Cian, FY2024 financial results: зависимость сегментов недвижимости от условий рынка: https://ir.ciangroup.ru/en/press-center/press-releases/ipjsc-cian-announces-fourth-quarter-and-full-year-2024-financial-results/
- Cian, Q1 2025 financial results: замедление первичного рынка после завершения части льготной ипотеки и листинг локального тикера CNRU: https://ir.ciangroup.ru/en/press-center/press-releases/cian-announces-q1-2025-financial-results/

## 8. Версионирование

- v0.1 — 2026-12-16: первый самостоятельный историко-нарративный проход по режимам 2022/2023/2024/2025–2026 и отраслевым контекстам текущего RS/Ridge universe.
- Следующие версии должны добавлять только подтверждённые причинные поправки, контрпримеры и существенные изменения режима. Старые выводы не удалять; отмечать superseded/invalidated с датой и основанием.


## Owner-directed five-year narrative calibration — 2026-12-24

The next historical reasoning pass is a broad-brush review of approximately five years of market, macro, corporate, regulatory and news narratives. It is **not** a quote-driven strategy backtest, historical trading simulation or quantitative validation of portfolio returns.

Purpose: calibrate the PM's causal reasoning about regimes, shocks, transmission channels, lags, policy responses, market structure and issuer-level consequences. Use dated news and contemporaneous evidence. For each episode, distinguish:
1. information available to a market participant at the time;
2. prevailing narrative / consensus and what it missed;
3. plausible alternative interpretations at that date;
4. subsequent developments and realized outcome, shown separately;
5. the causal mechanism, lag, surprise and counterexample;
6. what reasoning rule, if any, should be updated for future live decisions.

**Hindsight-bias controls:** do not write as though the PM knew the eventual event outcome in advance. Do not use labels such as “COVID crash” or “war onset” as ex-ante signals. The user's reference to COVID 2020 and the 2022 war illustrates the risk of hindsight leakage; known historical labels must not be mistaken for predictive skill. Keep the review focused on the requested five-year window (approximately 2021-12-24 through 2026-12-24); earlier events may be mentioned only as background, not treated as in-window calibration observations.

The output updates qualitative reasoning priors only. It must not create fabricated historical portfolio returns, Sharpe, MDD, CAGR, trade records or a claim that the current PM strategy would have achieved a particular result. The actual quantitative targets are assessed in live operation from the real portfolio return/NAV history.


## Five-year narrative reasoning pass — completed 2026-12-24 (v0.3)

**Window:** approximately 2021-12-24 to 2026-12-24.  
**Method:** broad-stroke review of contemporaneous public news, central-bank material, macro reports and corporate/market-structure developments. No historical quote replay, trade reconstruction, portfolio simulation or hypothetical PnL. This is a qualitative calibration of reasoning, not an estimate of historical strategy performance.

### A. Regime sequence

#### Late 2021 to February 2022 — inflation tightening, then an abrupt regime break
The pre-shock environment already contained rising global inflation, supply-chain disruption and monetary tightening. The Bank of Russia had raised its key rate to 8.5% by December 2021. By February 2022, the invasion and ensuing sanctions transformed the problem from a familiar inflation/valuation cycle into a market-access, settlement, capital-control, logistics and geopolitical shock. The exchange halted stock and derivatives trading after the initial shock and resumed it gradually from March. The emergency key rate reached 20% in February/March.

**What a contemporaneous PM could know:** escalating geopolitical risk and rising inflation were visible; the exact scope, speed and financial-infrastructure consequences of the sanctions and trading restrictions were not knowable with confidence.

**Narrative trap:** treating the shock as a normal valuation drawdown, or assuming that a market closure simply pauses price discovery and that reopening restores a continuous investable market.

**Reasoning update:** distinguish economic value, quoted price, ability to trade, settlement access, custody, currency convertibility and repatriation. In a structural shock, market functioning itself becomes a risk factor.

#### 2022 H2 — stabilization and adaptation mistaken easily for normalization
High commodity prices, export rerouting, capital controls and import compression helped stabilize the external balance and the ruble. Inflation fell from its post-shock peak, and the key rate was cut from emergency levels to 7.5% by year-end. Domestic market trading resumed, but sanctions, asset segregation, technology restrictions and changed export routes persisted.

**Dominant narrative:** the economy and market had adapted faster than expected; high energy receipts and domestic substitution could cushion the shock.

**Counter-narrative:** adaptation was not restoration of the pre-2022 operating model. Some companies retained access to customers and cash generation; others faced longer routes, discounts, insurance, payment and equipment constraints.

**Reasoning update:** stabilization of currency, inflation or index prices is not proof that issuer-level cash flows, ownership rights, settlement or export economics have normalized. Separate short-run stabilization from long-run productivity and capital access.

#### 2023 — recovery driven by domestic demand and fiscal impulse, with delayed inflation costs
The economy rebounded from the 2022 contraction. Government demand, defense-related production, transfers, investment and recovering consumption supported activity. At the same time, labor shortages, high capacity utilization, ruble weakness, import recovery and reduced external surpluses contributed to inflation pressure. The key rate rose from 7.5% in mid-2023 to 16% by December.

**Dominant narrative:** the economy had proved resilient; domestic demand and corporate earnings were recovering.

**Counter-narrative:** headline growth mixed genuine adaptation with a powerful fiscal impulse and a low comparison base. Demand could outrun productive capacity, while a weak ruble and tight labor market raised costs. Strong current earnings could coexist with deteriorating future financing conditions.

**Reasoning update:** do not extrapolate nominal growth as sustainable real growth. Map fiscal stimulus to beneficiaries, cost pressures and future monetary tightening. A positive equity tape and strong reported earnings can be late-cycle evidence, not proof of improving forward risk/reward.

#### 2024 — overheating, expensive capital and infrastructure fragmentation
Demand remained strong while supply and labor capacity constrained output. Inflation accelerated and the key rate moved from 16% to 21% by October, remaining there at year-end. Sanctions against Moscow Exchange infrastructure changed the way USD/EUR trading and settlement operated. Corporate earnings and nominal activity remained robust in parts of the market, but high discount rates and funding costs pressured valuations, debt-heavy issuers, housing and long-duration growth assets.

**Dominant narrative:** nominal growth and high profits supported equities; some expected that the rate cycle would soon turn.

**Counter-narrative:** the economy was running above capacity and the policy response had long lags. A pause in rate hikes did not equal easing; high rates could persist and transmit into refinancing, demand, credit quality and valuation.

**Reasoning update:** separate business quality from share valuation. Treat rate sensitivity as a transmission mechanism, not a universal label: interest expense, discount rate, mortgage affordability, working capital and customer demand affect issuers differently. Infrastructure and settlement risk remain distinct from ordinary volatility.

#### 2025 — disinflation begins, but growth and equity narratives diverge
Tight policy helped cool demand and inflation. The key rate began falling from 21% in June to 16% by December; annual inflation declined from 9.5% in 2024 to 5.6% in 2025. GDP growth slowed to about 1% after the rapid 2024 expansion, with staff shortages and limited productive capacity remaining constraints. Credit growth moderated. New sanctions against major oil companies in October showed that sanctions risk could reprice individual issuers and the whole export chain, not just create a generic sector discount.

**Dominant narrative:** lower inflation and rate cuts would support bonds and then equities; sanctions might be priced in or bypassed.

**Counter-narrative:** easing can be gradual and conditional; a slowing economy can weaken cyclicals before lower rates help valuations. Sanctions can alter counterparties, shipping, insurance, settlement and the ability to monetize assets. Market-wide indices can conceal sharp divergence between state-linked, export-sensitive and domestic-demand issuers.

**Reasoning update:** never equate the first rate cut with a broad bull regime. Ask whether easing is driven by successful disinflation or collapsing demand; check whether the issuer benefits from lower rates before assuming the equity does. Assess sanctions issuer-by-issuer and through cash realization.

#### 2026 — modest growth, uneven corporate resilience and a fragile disinflation path
The key rate eased from 16% at the start of 2026 to 14% by December, but inflation remained above target and re-accelerated late in the year. The CBR described moderate growth, slower consumption, gradual labor-market easing and persistent supply constraints. Corporate outcomes diverged: aggregate non-financial company results weakened modestly, while some large oil/gas and non-ferrous groups improved; coal, ferrous metals, construction and other rate-sensitive areas faced pressure. Oil export earnings remained exposed to realized export prices, discounts, freight, sanctions and infrastructure interruptions. December's CBR decision held the rate at 14% and explicitly retained the possibility of further tightening if inflation pressure persisted.

**Dominant narrative:** rate cuts, easing labor pressure and improving selected commodity prices could support a broad recovery.

**Counter-narrative:** a 14% policy rate is still restrictive; easing can stall or reverse. Supply shocks can lift inflation even as demand slows. Sector dispersion is large, so index-level or macro averages are weak substitutes for issuer-level analysis.

**Reasoning update:** avoid linear extrapolation from rate cuts or commodity prices. Track realized netbacks, volumes, operating capacity, financing cost, working capital and cash conversion. Distinguish temporary supply disruption from persistent loss of capacity, and do not assume monetary tightening can directly repair supply-side inflation.

### B. Cross-period lessons for live reasoning

1. **Narratives have different half-lives.** A crisis narrative can dominate immediately, but the second-order consequences often appear with a lag: sanctions → logistics/payment/discounts → cash flow → capex/debt → valuation.
2. **Policy lags matter.** Rate changes transmit over several quarters. Do not price the full effect on the announcement date or assume the first cut reverses the prior tightening.
3. **Fiscal stimulus is not free alpha.** It can support revenue, demand and earnings while increasing inflation, labor scarcity, rates and future fiscal pressure.
4. **Commodity beta is not cash-flow beta.** Brent/benchmark prices must be translated into realized price, discount, freight, insurance, tax, FX, volume and exportability.
5. **Currency is a two-sided factor.** Ruble weakness may support exporters' nominal ruble revenue while raising imported input costs, inflation and policy rates.
6. **High nominal earnings are not automatically high equity returns.** Valuation, debt, capital intensity, cash conversion, dividends and ownership/settlement access matter.
7. **Market structure can break historical relationships.** Trading halts, capital controls, sanctions, settlement restrictions and changes in index composition can invalidate simple pre-event analogies.
8. **A broad index can hide dispersion.** State support, export exposure, domestic demand, rate sensitivity and sector-specific regulation create very different issuer paths.
9. **One event is not a law.** 2022's financial shock and 2020's pandemic are known historical outcomes, not ex-ante signals. Use them to understand mechanisms and stress vulnerabilities, not to claim that the model could have predicted them.
10. **Narrative is a prior, not a trade signal.** It may change what evidence matters and how a signal is interpreted; it cannot bypass Quant gates, valuation, portfolio risk review or owner execution authority.

### C. How this changes the PM's reasoning protocol

For every material macro/news narrative, the PM should ask in plain language:
- What changed: demand, supply, price, cost, financing, regulation, market access or cash realization?
- Who benefits directly, who pays, and who is only indirectly exposed?
- What is the transmission lag?
- What part of the current narrative is already reflected in price or consensus?
- What evidence would falsify the narrative?
- Is the event temporary, cyclical or structural?
- Does the fact change the business, the valuation, the risk, or only the market mood?

Use this as a compact causal checklist, not a mandatory research essay for every daily update. If no material narrative changed, keep the daily review short.

### D. Source anchors

- Bank of Russia, key rate and inflation historical series (includes 2021–2026): https://www.cbr.ru/eng/hd_base/infl/
- Bank of Russia, Annual Report 2022, market halt/reopening and crisis measures: https://www.cbr.ru/Collection/Collection/File/46299/ar_2022_e.pdf
- EBRD, Russia 2023 transition report, sanctions, external balance, labor and fiscal overheating: https://2023.tr-ebrd.com/country/russia/index.html
- Bank of Russia, Annual Report 2023, activity and fiscal/market adaptation: https://cbr.ru/collection/collection/file/49164/ar_2023_e.pdf
- IMF, November 2023 Regional Economic Outlook, Russia recovery and fiscal impulse: https://www.elibrary.imf.org/downloadpdf/display/book/9798400254116/CH001.pdf
- Bank of Russia, Annual Report 2024, overheating and inflation: https://cbr.ru/collection/collection/file/55580/ar_2024_e.pdf
- Bank of Russia, Annual Report 2025, growth deceleration and disinflation: https://www.cbr.ru/Collection/Collection/File/59814/ar_2025_e.pdf
- Bank of Russia, Financial Stability Review 2026 Q2–Q3: https://www.cbr.ru/eng/analytics/finstab/ofs/2q_3q_2026/
- Bank of Russia, 18 December 2026 policy statement: https://www.cbr.ru/press/event/?id=33084
- KSE Institute, December 2026 Russia Chartbook, oil export earnings, budget and inflation: https://institute.kse.ua/news/russia-chartbook-by-kse-institute-lower-crude-prices-cut-oil-earnings-accelerating-inflation-pressures-the-cbr/
- Reuters, 23 October 2025, US sanctions on Rosneft and Lukoil: https://www.reuters.com/business/energy/us-sanctioned-russian-oil-majors-rosneft-lukoil-2025-10-23/

**Calibration conclusion:** the strongest reusable improvement is not a forecast that a particular year or crisis will repeat. It is the habit of tracing each narrative through its economic channel, lag, beneficiaries, cost-bearers and falsifiers, while separating contemporaneous information from hindsight.
