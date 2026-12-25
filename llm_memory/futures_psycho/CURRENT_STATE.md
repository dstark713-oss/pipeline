> **Operating correction — 2026-12-22:** The authoritative daily workflow is now `llm_memory/futures_psycho/OPERATING_PROTOCOL.md`, sections 0–10 at the top. Always follow its narrative-led hypothesis formation → owner approval → one local TEST+SIGNAL script → statistical AND economic review → second narrative pass for sizing. Do not start with a news verdict. Futures Psycho must actively seek LONG opportunities; it is not the conservative Portfolio Agent. A killed/insufficient hypothesis cannot signal. A surviving signal is not to be vetoed by generic qualitative caution; narrative scales sizing, while hard execution constraints and Portfolio Agent review remain binding. This note supersedes any conflicting older "Следующие действия" or historical daily-session sequence below.

# Current State — 2026-12-21

## 1. Статус сущности

Первичная роль и operating protocol созданы. Начальная качественная калибровка и компиляция существующей исследовательской базы выполнены на уровне обзора канонических документов и ключевых отчётов. Количественные прогоны Futures Psycho не выполнялись. Новые скрипты не создавались. Датасеты и пути к ним не инспектировались.

## 2. Мандат

- FORTS futures only.
- LONG only; SHORT запрещён.
- Горизонт 1–5 дней.
- Плечо разрешено, фиксированной доли капитала нет.
- Сайзинг динамический, зависит от состояния всего портфеля, спотовых позиций, доступной ликвидности, общей экспозиции, режима и качества идеи.
- Финальная портфельная проверка — Portfolio Agent.
- Исполнение остаётся под контролем владельца.
- Количественный слой запускается только после согласования владельца.

## 3. Последнее известное состояние портфеля

Последний owner-accepted snapshot в памяти Portfolio Agent: 2026-12-16:
- SBER 3.5%;
- TATN 2.5%;
- YDEX 2.0%;
- SBMM 92.0%;
- новые futures positions 0%.

Это не подтверждение текущего состояния на 2026-12-21. В этой сессии свежего подтверждения состава и результатов фьючерсных сделок не было. Не использовать эти веса как фиксированную цель или постоянный anchor. Не считать 0% futures подтверждённым текущим состоянием после 16 декабря без обновления.

## 4. Рынок на дату калибровки

- Банк России 18 декабря сохранил ставку 14% и предупредил о риске более жёсткой политики при сохранении инфляционного давления.
- Инфляция на 14 декабря оценивалась Банком России в 7.8%; underlying inflation — 5–7%; текущий сезонно скорректированный рост цен в октябре–ноябре — 9.2% в годовом выражении.
- Brent 21 декабря получал геополитическую премию из-за атак на танкеры и энергетическую инфраструктуру; структурный риск избытка предложения в 2027 году сохранялся.
- Глобальные акции 21 декабря умеренно росли, но доходности U.S. Treasuries были около 5%, а рынок оценивал риск дальнейшего ужесточения ФРС.
- Предрождественская ликвидность потенциально тонкая; это увеличивает риск гэпов, спредов и ложных движений.

Подробная интерпретация и источники: REASONING_CALIBRATION.md.

## 5. Research status

- H1 pooled RS20: подтверждение только на H20; H5 не прошёл.
- H3-A volatility state и H3-B EWMA volatility — полезные risk/context inputs, не direction signals.
- H4 CNY/RUB trend и ARIMA не получили подтверждения.
- Stage 2 Batches 1–4 killed; P5 сохранил только узкую persistence-связь NASDAQ100–S&P500.
- H6 per-instrument Elastic Net, Decision Tree и HistGradientBoosting killed в проверенных спецификациях.
- H6 shared-state M0 закрыт; M1 в разработке, OOS результата нет.
- C4.4: 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT по формальному challenger protocol; EWMA-Gaussian retained как candidate/reference.
- C5 deferred; C9 conceptual.
- Российские акции RS/Ridge — spot selector research, не подтверждённая 1–5-дневная futures стратегия.
- Подтверждённых LONG-only FORTS торговых гипотез нет.

## 6. Следующие действия

1. Начать первую рабочую сессию по OPERATING_PROTOCOL.
2. Получить от владельца фактический результат вчерашних фьючерсных решений и изменения позиций, если они были.
3. Проверить обновлённый портфельный снимок Portfolio Agent.
4. Сформировать качественные идеи без числовой псевдоточности.
5. Не запускать количественный слой до отдельного согласования гипотезы и скрипта.
6. Не начинать инженерный аудит датасетов до появления первичных reasoning-гипотез.


## Первая автономная сессия — 2026-12-21

### Вход и ограничения
- Отчёт о результатах вчерашних фьючерсных решений в этой сессии не поступал; PnL и качество исполнения не оцениваются.
- Последний подтверждённый Portfolio Agent snapshot по-прежнему датирован 2026-12-16: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92%, новые futures 0%. Это устаревший снимок, а не подтверждение состояния на 21 декабря.
- Текущие цены, спецификации конкретных FORTS-контрактов, маржа и актуальный NAV в этой сессии не проверялись. Точные entry/stop/lot/leverage не формируются.
- Количественные тесты и скрипты не запускались.

### Новостной фон
- Банк России 18 декабря сохранил ставку 14%; инфляционные риски выросли, а регулятор оставил открытой возможность более жёсткой политики в 2027 году.
- Brent 21 декабря получил геополитическую премию на фоне рисков для танкерных перевозок и энергетической инфраструктуры; одновременно сохраняется ожидание потенциального избытка предложения в 2027 году.
- Глобальные акции 21 декабря умеренно росли, но доходности U.S. Treasuries оставались высокими, а рынок ожидал американскую инфляционную статистику.
- Праздничная ликвидность повышает вероятность ложных движений, спредов и гэпов.

### Качественная оценка на 1–5 дней
- Российские акции / IMOEX: повышенная неопределённость с умеренно негативным макрофоном; подтверждения ценовой структуры нет.
- RGBI: умеренно негативный фон из-за риска более длительного периода высоких ставок; фактическое движение фьючерса не проверено.
- Brent: повышенная событийная волатильность с краткосрочным upside-risk, но существенным риском схлопывания геополитической премии; покупать новостной импульс без ценового подтверждения нельзя.
- S&P 500 / NASDAQ 100: смешанный фон; краткосрочный risk appetite сталкивается с давлением доходностей и риском переоценки ожиданий по ставкам.
- CNY/RUB, GOLD, COPPER, BTC, ETH: свежего достаточного набора инструментальных свидетельств для направленного вывода в этой сессии нет.

### Идеи и решение
- Watchlist: Brent после подтверждения устойчивости движения, но не погоня за заголовком; IMOEX/ликвидные акции после появления ценового подтверждения восстановления; NASDAQ 100 только при стабилизации доходностей и более широком участии рынка.
- Ни одна идея не прошла полный reasoning + current-price + contract + portfolio gate.
- Решение сессии: **без новой фьючерсной позиции и без плеча**. Это abstention из-за смешанного режима и отсутствия проверенной цены/контрактной информации, а не утверждение, что рынок обязательно снизится.
- Портфельная совместимость и точный сайзинг отложены до актуального snapshot и проверки контрактных параметров.

## Calibration correction — second attempt standard (2026-12-21)

The section "Первая автономная сессия" above is retained as a historical draft record, but is **not** a completed trading recommendation or a validated session. It did not establish quantitative triggers, did not verify current contract/price data, did not obtain a fresh portfolio snapshot and did not execute a quantitative test. Its abstention must not be interpreted as a fully validated market call.

The next working session must follow the calibrated protocol:
- Review previous decisions and cumulative learning first; ask the owner only for unavailable realized trade outcomes/position changes.
- Refresh the Portfolio Agent snapshot and state its timestamp. The 2026-12-16 weights are historical only.
- Separate news background, qualitative 1–5-day regime and actual quantitative evidence.
- Use only the directional labels негатив / умеренный негатив / умеренный позитив / позитив, or explicitly state no directional regime / insufficient data.
- No watchlist. Each discussed instrument receives a clear regime assessment and decision.
- Every actionable LONG requires a quantitatively grounded entry trigger testable in the single evening Moscow-time window, plus an invalidation/cancellation condition where possible. No generic breakout/touch/close-above trigger and no invented threshold.
- If the trigger is not met before the window closes, no trade; no chasing or continuous monitoring.
- Research starts with RS transfer validation as baseline, then proposed Dual Momentum candidate H-FP-001. No script or quantitative run until the owner approves its complete design.
- Size dynamically from current whole-portfolio exposure, liquidity/margin, contract risk, gap risk and shared factors. No fixed capital sleeve and no fabricated sizing.
- Portfolio Agent reviews any resulting position recommendation.

Current hypothesis status: RS transfer validation PROPOSED; H-FP-001 Dual Momentum PROPOSED; quantitative runs 0; no trading hypothesis SUPPORTED. The initial research queue is not an approval to execute.

## Owner clarification — RS baseline definition (2026-12-21)

The first Futures Psycho hypothesis is now defined as a unified cross-asset RS ranking: all eligible FORTS underlying tickers compete in one pool and the top three are selected, regardless of asset class. This includes the confirmed asset groups named by the owner (oil, copper, gold, crypto, IMOEX, CNY/RUB and RGBI) plus individual stock futures once their actual contract availability and data coverage are verified.

RS is relative strength only. It does not include an absolute LONG gate. The top-three ranking can therefore select relative leaders even if the whole universe is falling. An absolute LONG eligibility layer is a separate later hypothesis. A two-stage architecture (asset basket/index ranking followed by stock selection) is also separate and is not the first baseline.

Primary candidate specification: trailing 20-session roll-adjusted futures total return; top 3; holding horizons H1–H5 registered as one family. Statistical layer: Spearman Rank IC primary, top-three net excess return versus equal-weight full universe as key economic confirmation, Holm FWER 5% across H1–H5, walk-forward/OOS with overlap-aware inference. Portfolio layer: net Sharpe and net Calmar primary; CAGR, MDD, volatility and implementation/risk diagnostics supporting. Primary top-three portfolio weights: equal ex-ante risk contribution using lagged volatility; equal-notional is diagnostic only.

Owner's trading decision window begins when the owner sends "Го" and lasts one hour; no fixed clock time is assumed.

Portfolio snapshot dated 2026-12-16 is explicitly confirmed by the owner as still current on 2026-12-21, with no changes: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92%. No newer portfolio changes were reported. This confirmation does not establish that margin/liquidity data are available.

## Universe inventory source identified — 2026-12-21

MOEX's current public page reports 71 futures on Russian issuers' shares. The authoritative machine-readable source for the live contract list is MOEX ISS `/iss/engines/futures/markets/forts/securities`; the legacy FORTS_LIST.TXT feed was discontinued. The 71 headline count is not yet our eligible universe. Next task is to cross-match actual ISS single-stock futures against the user's Russian-stock datasets, then verify futures-history coverage, liquidity and contract/roll metadata. Foreign-stock perpetual contracts are excluded unless the relevant underlying data are present and explicitly included.



## Owner decision — spot proxy instead of paid MOEX Algo history (2026-12-21)

The owner declined the paid MOEX Algo subscription and approved a spot/underlying-proxy research path for the first RS experiment. This is a deliberate speed-versus-fidelity trade-off, not a claim that spot returns equal futures PnL.

Committed builder:
- `scripts/futures_psycho/dataset/01_build_spot_proxy_dataset.py`
- Documentation: `scripts/futures_psycho/dataset/README.md`
- Output: `data/futures_psycho/spot_proxy_panel.parquet`
- Metadata sidecar: `data/futures_psycho/spot_proxy_panel_metadata.json`

Builder reads existing `data/processed/moex_daily_adjusted.sqlite` and `data/gm_dataset/global_macro_processed.sqlite` in read-only mode. It creates no SQL database, performs no separate data-audit phase, and does not refresh source data. It applies the established stock-panel board/suspension/exclusion rules and Global Macro processed observation/continuity rules. It includes all observed adjusted MOEX SECIDs plus the ten tradable Global Macro series; context-only and volume-only series are excluded. It performs no forward-fill or price synthesis.

Important limitations:
- Brent, Gold and Copper inputs are vendor continuous-futures proxies, not verified spot series.
- MOEX adjusted stock prices do not reinvest cash dividends.
- The output is not futures history, not roll-adjusted futures PnL and not executable strategy performance.
- The full stock panel is not itself a verified FORTS single-stock contract universe. The RS experiment must intersect stock tickers with a verified FORTS underlying list before inference.
- Stricter slippage/cost assumptions are required; exact numerical assumptions must be frozen before viewing RS results.

Next sequence: owner pulls main and builds the Parquet locally; after the actual Parquet is produced, implement/finalize the RS hypothesis script against its real schema and eligible universe. No RS quantitative run has occurred. No signal is supported. If RS fails or is insufficient, close the session rather than inventing a replacement.


## Dataset refresh implementation — 2026-12-21

- A separate working refresh entrypoint now exists: `scripts/futures_psycho/dataset/refresh_working_dataset.py`.
- It refreshes all registered Global Macro instruments in `data/gm_dataset/global_macro.sqlite`; the Russian-equity SQL database is read-only and is not refreshed.
- Raw SQL updates are timestamp-keyed UPSERTs. No historical rows are deleted. The refresh starts seven calendar days before the oldest instrument's latest stored candle date; if any registered instrument has no candle history, it starts from 1990-01-01 to backfill the full universe.
- Yahoo daily requests use an exclusive end date of tomorrow. In current-range yfinance requests this bypasses the completed-range cache and asks Yahoo for the current daily bar; Yahoo may still not publish an unfinished bar. Current-date rows are marked partial in raw SQL.
- IMOEX, RGBI and CNYRUB_TOM use MOEX ISS daily candles (`interval=24`). Existing MOEX routes are retained for the other registered MOEX series.
- The working processor writes `global_macro_working_processed.sqlite`; the working builder writes `spot_proxy_panel_working.parquet` and its own metadata.
- The existing research outputs `spot_proxy_panel.parquet` and `spot_proxy_panel_metadata.json` are not written by the working refresh. Partial bars remain in raw SQL but are excluded from processed return features until complete.
- Launch: `python scripts/futures_psycho/dataset/refresh_working_dataset.py`.
- A regression test was added for non-destructive incremental crypto refresh. The full unit suite and end-to-end refresh have not yet been executed against the owner's local databases. No RS hypothesis was run.


## Owner instruction — local RS20 test workflow (2026-12-22)

- Do not execute research scripts in the assistant sandbox. All experiment code is committed to the repository; the owner pulls, runs locally and pushes machine-readable results.
- Human-readable experiment reports belong under docs/futures_psycho/; machine-readable configs, frozen universes and outputs belong under data/futures_psycho/.
- H-FP-001 economic output must include Sharpe, Calmar, CAGR, MDD and realized volatility for every cost scenario.
- Cost robustness is a full grid: commission 5/10/15/20 bps per side and slippage 5/10/15/20/25 bps per side, plus a zero-cost gross reference. Round trip = 2 x (commission + slippage), stressed range 20-90 bps.
- Before any statistical run, freeze the current MOEX ISS FORTS stock-underlying list intersected with observed stock tickers in the local Parquet. Collapse multiple contract series to one underlying ticker. Owner explicitly allows current listing membership without historical point-in-time reconstruction.
- Runner: scripts/futures_psycho/experiments/02_run_rs20_spot_proxy.py. First --prepare-universe, inspect/push data/futures_psycho/rs20_stock_universe_frozen.json, then --run.
- No experiment has been run by the assistant. The result remains spot-proxy research, not futures PnL or a live signal.


## H-FP-001 baseline review and runner corrections (2026-12-22)

Owner-run H-FP-001 results were fetched and reviewed. Initial interpretation: H2-H5 Rank IC passed Holm FWER 5%; economic TOP3-vs-equal-weight excess passed only at gross H1/H2, and all horizons lost the excess edge under the minimum 20 bps round-trip stress. No trading signal is approved. The initial result is retained as the original uncorrected baseline snapshot.

Post-review runner corrections committed:
- Random TOP3 receives the same cost as selected TOP3; TOP3-minus-random excess is invariant to common costs. Removed the erroneous cost subtraction from this relative comparison.
- Replaced row-stride sampling with greedy cross-sectional forward-window purging: next cohort entry cannot occur before the latest forward endpoint of the preceding selected cohort.
- Annualization uses observed mean spacing between selected cohort starts in panel sessions.
- Renamed bootstrap 5th/95th percentile fields as one-sided 95% lower/upper confidence limits; they are not a two-sided 95% interval.

Corrected runner is committed, but no corrected quantitative run has been executed by the assistant. Await owner local rerun and pushed outputs. Until then, baseline interpretation remains provisional and H-FP-001 is not eligible for a trading signal.


## H-FP-001 corrected owner-run rerun and final decision (2026-12-22)

Corrected outputs were pushed by the owner and fetched from main:
- Results: data/futures_psycho/rs20_spot_proxy_results.json (generated 2026-12-21 19:33:54 UTC).
- Cost grid: data/futures_psycho/rs20_spot_proxy_cost_grid.csv.
- Human report: docs/futures_psycho/RS20_SPOT_PROXY_REPORT.md.
- Corrected runner SHA: 0e5e93714f234cebe51a69428f0ddbf49c349e32.
- OOS begins 2018-01-17; frozen universe has 57 eligible stock underlyings.

Corrected statistical results:
| H | Rank IC | Holm p | Rank gate | Gross TOP3 excess vs EW | One-sided 95% lower bound | Economic gate |
|---:|---:|---:|---|---:|---:|---|
| H1 | 0.0062 | 0.1119 | FAIL | +0.0613% | -0.0058% | FAIL |
| H2 | 0.0133 | 0.0420 | PASS | +0.1206% | -0.0200% | FAIL |
| H3 | 0.0176 | 0.0375 | PASS | +0.1416% | -0.0842% | FAIL |
| H4 | 0.0193 | 0.0375 | PASS | +0.2003% | -0.0666% | FAIL |
| H5 | 0.0199 | 0.0375 | PASS | +0.1285% | -0.1924% | FAIL |

H2-H5 retain a statistically significant but small positive cross-sectional ranking association after Holm correction. However, the TOP3-vs-EW economic confirmation fails at every horizon even before costs: every one-sided 95% bootstrap lower bound is below zero. This is the decisive gate failure; statistical ranking evidence alone does not authorize a LONG strategy.

At the minimum stressed cost (commission 5 bp/side + slippage 5 bp/side = 20 bp round trip), TOP3 excess vs EW is negative for H1-H3 and H5, and effectively zero for H4 (+0.0003% per cohort); all lower confidence bounds remain negative. At higher costs, results deteriorate. The random TOP3 relative comparison is cost-invariant as expected because both TOP3 and random TOP3 incur the same assumed cost.

Corrected portfolio metrics at gross reference (H1-H5 respectively):
- Sharpe: 0.483, 0.539, 0.393, 0.445, 0.375.
- Calmar: 0.235, 0.225, 0.137, 0.161, 0.150.
- CAGR: 10.22%, 11.88%, 7.39%, 8.99%, 6.84%.
- MDD: -43.49%, -52.70%, -53.95%, -55.66%, -45.71%.
- Volatility: 28.50%, 28.08%, 27.95%, 27.85%, 27.18%.
These are gross spot-proxy diagnostics, not futures performance. They are not a basis for selecting a horizon after seeing the results.

Corrected cohort counts H1-H5: 2164, 1085, 722, 543, 435. Mean cohort spacing in panel sessions: 1.507, 3.006, 4.516, 6.006, 7.5. Annualization factors are based on observed mean spacing. Bootstrap fields are explicitly one-sided 95% limits.

**Final owner/agent decision: NO TRADES.** H-FP-001 remains a completed baseline / rejected as a trading signal. Do not tune windows, costs, thresholds or portfolio construction to rescue this result. Do not substitute another hypothesis in the same session. Session closed for today. Any future hypothesis must be separately registered and independently specified; this RS20 result remains in the evidence ledger as a negative economic result with a limited statistical-ranking survivor.

Important scope limitation: this is spot-proxy research, not a FORTS futures backtest, executable PnL or live signal. It omits futures basis, roll, margin, multipliers and actual execution; current listing membership was used without historical point-in-time reconstruction.


## H-FP-004 Dual Momentum — owner approval and implementation (2026-12-22)

The owner approved implementation after two design changes:
- Round-trip cost scenarios reduced to 10/20/30/40/50 bps; no cost test above 50 bps.
- Holding horizons reduced to H1 and H5 only. No H2/H3/H4 grid and no >5-day horizon.

Frozen rule: 20-observation relative momentum; absolute momentum uses the same 20-observation log return and must be strictly positive; rank eligible instruments and hold up to TOP3 LONG. If fewer than three pass, hold only those and leave unused weight in cash. Comparators are pure RS TOP3, equal-weight full universe and cash.

Confirmatory cost is 10 bps round trip; 20–50 bps are pre-registered stress scenarios. The primary statistical gate is Spearman Rank IC among absolute-momentum passers, Holm-corrected across H1/H5. Economic paired comparisons versus pure RS, equal-weight universe and cash form a separate six-test family with Holm FWER 5%; moving-block bootstrap uses 4,000 reps and block length 5. A horizon survives only if Rank IC is positive with a positive one-sided 95% lower bound and adjusted p below 0.05; all three economic excess lower bounds are positive with adjusted p below 0.05; and net mean return, Sharpe and Calmar are positive. H1 and H5 are evaluated separately.

Implementation committed on branch feature_psycho:
- scripts/futures_psycho/experiments/03_run_hfp004_dual_momentum.py
- data/futures_psycho/hfp004_dual_momentum_config.json
- docs/futures_psycho/HFP004_DUAL_MOMENTUM_SPEC.md

The runner performs TEST + current proxy SIGNAL in one local invocation and uses grouped shifts, NumPy matrix ranking, vectorized portfolio calculations and block bootstrap. Economic diagnostics include Sharpe, Calmar, CAGR, MDD, volatility, 5% VaR/CVaR, worst cohort loss, average positions and estimated round-trip turnover. The assistant has not executed the script. Owner-run outputs are not yet present.

**Important boundary:** this experiment uses spot/underlying proxy data, not actual FORTS futures history. Current ISS stock contract IDs are context only; no live futures price, spread, margin or executable entry is verified, and macro proxy-to-FORTS mappings remain unverified. A surviving proxy result cannot directly authorize a futures trade; it would justify a separate actual-futures validation step.


Signal mechanics are frozen: enter only when 20-observation log momentum is strictly positive and the instrument ranks within TOP3 among eligible passers at the latest completed panel observation. If fewer than three pass, each receives one-third weight and unused weight remains cash. Exit at the close after H1 or H5 observations; no discretionary extension or unregistered stop. Proxy candidates remain non-executable until actual FORTS quote, spread, liquidity and margin are verified.


## H-FP-004 result review and session close — 2026-12-22

Owner-run outputs were pushed and reviewed:
- Human report: `docs/futures_psycho/HFP004_DUAL_MOMENTUM_REPORT.md`
- Machine results: `data/futures_psycho/hfp004_dual_momentum_results.json`
- Cost grid: `data/futures_psycho/hfp004_dual_momentum_cost_grid.csv`
- Run timestamp: 2026-12-22 18:32:08 UTC; OOS from 2018-01-17; 67 spot-proxy instruments; panel through 2026-12-22.

**Final decision: H-FP-004 KILLED at H1 and H5. NO SIGNAL / NO TRADES.** Current signal status is `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`; candidate list is empty. No narrative-based entry is permitted.

Key interpretation:
- H1 Rank IC = -0.00971 (one-sided 95% upper bound -0.00016; Holm p=1.000); net mean = -0.000157, Sharpe = -0.092, Calmar = -0.085.
- H5 Rank IC = -0.00551 (one-sided 95% lower bound -0.01932; upper +0.00800; Holm p=1.000). Net mean is +0.002019, Sharpe = 0.250 and Calmar = 0.063, but paired excess versus pure RS, equal-weight universe and cash does not pass: all lower bounds are below zero and adjusted p-values fail. A positive H5 average is not survival.
- Average holdings = 2.98 of 3; invested fraction about 99.3%. The absolute filter barely filtered and Dual Momentum was economically indistinguishable from pure RS.

Cumulative interpretation with H-FP-001:
- H-FP-001: 57-stock spot-proxy RS20; H2-H5 Rank IC significant, but TOP3 excess over equal-weight failed economically even gross.
- H-FP-004: 67-instrument spot-proxy pool (57 stocks + 10 macro proxies), same 20-observation raw momentum/TOP3 family; H1/H5 both killed.
- These are related tests, not independent proof that every momentum family fails. The supported conclusion is narrower: this short-horizon raw-return TOP3 family on spot proxies has not demonstrated robust net economic value; a simple positive absolute-return gate did not add value.
- H-FP-004's mixed universe introduces unresolved comparability issues (asset-class heterogeneity, calendars, proxy quality and unnormalized raw-return scales). Do not attribute the result to one component without a separately designed mechanism test.
- Both tests are spot-proxy research, not actual FORTS futures PnL.

**Next-session research direction:** return to narrative-led mechanism generation, not momentum parameter variants. Refresh the current narrative, map a specific causal channel to a 1–5-day LONG repricing mechanism, define an observable trigger and invalidation, and only then propose a new hypothesis for owner approval. Candidate mechanism classes to investigate include rate repricing/duration sensitivity, physical supply/logistics shocks and commodity curve response, event-driven sector cash-flow repricing, and measurable cross-market lead-lag transmission. These are research directions only, not approved hypotheses. Keep heterogeneous assets separate unless pooling is justified and normalized. Prefer actual FORTS contract data where feasible; proxy-only results remain transfer research.

Session closed. No new hypothesis is approved or script authorized.


## H-FP-005 implementation — 2026-12-23

Owner approved the Breadth-confirmed recovery hypothesis. The frozen specification and single TEST + SIGNAL runner are committed on main. The runner consumes only existing local pipeline outputs: PIT TOP50 panel and raw Global Macro IMOEX daily source. It writes the full decision-critical result, OOS event rows, cost sensitivity, data coverage and current proxy signal to `docs/futures_psycho/HFP005_BREADTH_RECOVERY_REPORT.md`. Machine-readable JSON stays under ignored `data/futures_psycho/`.

Status: **IMPLEMENTED / AWAITING_OWNER_RUN**. No test result, surviving hypothesis or trade signal is claimed. The target is IMOEX proxy, not actual MIX futures PnL; a positive proxy result cannot authorize a trade.


## H-FP-005 — final owner-run review (2026-12-23)

- Report: `docs/futures_psycho/HFP005_BREADTH_RECOVERY_REPORT.md`, owner-run output generated 17:45:25 UTC.
- Verdict: **KILLED**. No signal, no trade.
- OOS: 50 events per horizon; at 20 bps round-trip cost, net means H1–H5 = -0.1595%, -0.1733%, -0.2815%, -0.0491%, -0.0015%; all one-sided 95% lower bounds negative and all Holm p-values 1.000.
- Excess versus unconditional IMOEX is negative at all five horizons; its lower bounds are also negative and Holm p-values 1.000.
- Current proxy state as of 2026-12-22: breadth 0.86, trailing threshold 0.6891, 50 valid constituents, 43 advancers / 7 decliners; two-session trigger false.
- Target is IMOEX index proxy, not actual MIX futures PnL. Execution remains blocked: no verified current MIX quote, spread, liquidity or margin.
- Do not retune or rerun this frozen family to rescue the result. Session closed. Next research cycle must return to narrative-first, causal mechanism generation plus cumulative learning and scientific literature; no hypothesis or script is approved by this result.

Current H-FP-005 status: **KILLED / REVIEWED / CLOSED**. Futures Psycho still has no supported trading hypothesis and no trade signal.


## H-FP-006 — Inventory Shock Continuation (2026-12-24)

- Owner approved a simplified implementation: one local weekly inventory CSV plus the existing Yahoo Brent series. The earlier EIA API/WPSR archive preflight is superseded and not required.
- Status: `OWNER_APPROVED / IMPLEMENTED / AWAITING_OWNER_RUN`.
- Inventory input: `data/futures_psycho/us-crude-oil-stocks.csv`; owner inspected 2,308 rows, columns `date` and `crude_stocks_excl_spr`, dates 1982-08-20 through 2026-12-18.
- Brent input: `data/gm_dataset/global_macro.sqlite`, table `candles`, `BRENT_FUT_YAHOO` / Yahoo symbol `BZ=F`, daily bars. Read-only, completed valid OHLC rows only.
- Runner: `scripts/futures_psycho/experiments/06_run_hfp006_inventory_shock.py`.
- Frozen specification: `docs/futures_psycho/HFP006_INVENTORY_SHOCK_SPEC.md`.
- Owner-run report destination: `docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md`.
- Machine output: `data/futures_psycho/hfp006_inventory_shock_results.json` (local/gitignored; do not commit).
- Frozen feature: weekly stock change; five-year seasonal median within ±14 day-of-year; at least 15 seasonal observations; residual normalized by 1.4826 × MAD of prior 260 weekly residuals; LONG trigger Z ≤ -1.
- Calendar rule: assumed Wednesday publication = inventory Friday +5 days; conservative entry = following Friday close (+7 days). Initial reaction control spans the last Yahoo close before assumed Wednesday through entry close.
- Test: H1–H5, five-session cooldown, final 30% weekly observations OOS, 20 bps primary round-trip cost, 10/20/30/50 bps sensitivity, unconditional Yahoo LONG benchmark, incremental regression controlling initial reaction; 10,000 block-bootstrap reps, block length five, Holm family 15, minimum 30 OOS events.
- Limitations: current revised inventory history is not PIT; publication calendar is approximate; Yahoo BZ=F is a continuous futures proxy with unverified rolls and UTC date labels; no actual FORTS BR PnL. Any survivor still needs actual contract validation and Portfolio Agent review.
- Exact owner command after pulling main:

  ```powershell
  git pull origin main
  python scripts/futures_psycho/experiments/06_run_hfp006_inventory_shock.py
  ```

- Do not commit the inventory CSV or machine JSON. After running, commit only the human-readable report:
  ```powershell
  git add docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md
  git commit -m "Add H-FP-006 owner-run results"
  git push origin main
  ```

No quantitative run or signal has been performed by the assistant.


## H-FP-006 — final owner-run review and session close (2026-12-24)

Owner-run report: `docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md`, generated 2026-12-24 18:19:54 UTC and pushed in commit `a6ff400ccbef7f52641747cc3e7072914e8dc030`.

**Final decision: H-FP-006 KILLED. NO SIGNAL / NO TRADES.** OOS contains 93 non-overlapping events per horizon. Gross mean, net mean and excess versus unconditional Yahoo Brent LONG are negative at every H1–H5 horizon. At 20 bps round-trip cost, net means are -0.231%, -0.630%, -0.629%, -0.864%, -0.648%; all one-sided 95% lower bounds are negative and all Holm-adjusted p-values are 1.000. The controlled shock slope is negative H1–H3 and positive but statistically unsupported H4–H5. The unconditional Yahoo LONG benchmark is positive at every horizon.

Coverage: 2,308 inventory rows, 4,762 valid Yahoo daily rows, 286 trigger observations, 141 complete non-overlapping events and 93 OOS events per horizon. Latest inventory Z=+0.482, no current trigger. Signal state: `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`. Execution remains blocked because Yahoo BZ=F is a continuous-futures proxy, not verified FORTS BR PnL.

The committed runner was reviewed against the frozen specification; no blocking implementation defect was identified that would reverse the verdict. Limitations remain: revised non-PIT inventory history, approximate fixed publication calendar, unaudited Yahoo continuous-contract stitching/rolls and UTC date alignment.

Cumulative conclusion is restricted to this exact inventory-shock specification and Yahoo Brent proxy. Do not tune parameters or calendar assumptions to rescue it; do not infer that all inventory mechanisms fail. No replacement hypothesis or script is approved. **Futures Psycho session closed; no supported hypothesis, no signal, no trade.**


## H-FP-007 — Oil-FX Transmission (2026-12-25)

- Owner approved the hypothesis and the frozen specification on 2026-12-25.
- Claim: simultaneous positive five-observation Brent BZ=F proxy and CNY/RUB spot returns, each above its own causal rolling baseline, may contain incremental information about subsequent IMOEX proxy returns beyond separate oil, FX and recent IMOEX effects.
- Mechanism: nominal RUB export-revenue translation / oil-FX interaction. This is a new cross-market transmission hypothesis, not a momentum-family rescue.
- Inputs: existing `data/gm_dataset/global_macro.sqlite`, read-only; `BRENT_FUT_YAHOO` (Yahoo BZ=F), `CNYRUB_TOM` (MOEX spot FX), `IMOEX` (MOEX index). No FORTS futures history is claimed or reconstructed.
- Frozen features: five-observation log returns; each series standardized against preceding 252 valid returns (minimum 126), excluding current observation; interaction = positive Brent z × positive CNY/RUB z, only when both raw returns are positive.
- Frozen event trigger: both raw returns >0 and both causal z-scores >0. Target horizons H1–H5; next usable IMOEX close entry; five-session cooldown; final 30% synchronized sample OOS; 20 bps primary round-trip cost; 10/20/30/50 bps sensitivity.
- Statistical/economic gates: OLS full-vs-reduced model with interaction as sole added term; paired OOS forecast-loss improvement; event net return vs cash; net excess vs cost-matched unconditional LONG; 10,000 circular moving-block bootstrap reps, block length 5; Holm FWER 5% over 15 comparisons; minimum 30 training/OOS/event observations as specified. Every horizon must pass all frozen gates to survive.
- Runner: `scripts/futures_psycho/experiments/07_run_hfp007_oil_fx_transmission.py`.
- Spec: `docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_SPEC.md`.
- Owner report destination: `docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_REPORT.md`. It is not present yet; owner run has not been reported.
- Machine JSON remains local/ignored under `data/futures_psycho/`; never commit it.
- Code review found and fixed three implementation issues before owner run: event and benchmark IMOEX returns could cross a continuity break; training purge used the synchronized-feature row count rather than the actual IMOEX target calendar; benchmark-excess inference treated the unconditional benchmark mean as fixed and omitted its sampling uncertainty. These were corrected in commit `391b027eef01bbb17243ff56d6dda42b0b86c721`.
- Current status: **OWNER_APPROVED / IMPLEMENTED / AWAITING_OWNER_RUN**. Assistant has not run the research script or accessed owner-local data.
- Hard transfer boundary: Yahoo continuous BZ=F is not verified BR futures; CNYRUB_TOM is spot FX, not FORTS futures; IMOEX is not MIX futures PnL. Even a surviving proxy result is not an executable signal. Actual FORTS contract mapping/history, current quote, spread, liquidity, margin, multiplier, roll treatment and Portfolio Agent compatibility remain mandatory.


## H-FP-008 — Left-Tail Exit Probability (2026-12-25)

- Owner accepted the revised hypothesis: test whether a joint set of same-date conditions is associated with a higher probability of positive five-session IMOEX returns after a deep negative 240-observation regime. This is not a sequential cascade, bottom call, or classical mean-reversion hypothesis.
- Trigger conditions are simultaneous; no order among A/B/C/D is required:
  - A: IMOEX trailing 240-observation simple return <= -15% (not drawdown from peak).
  - B: two adjacent non-overlapping five-observation IMOEX returns are both negative, with the recent five-observation decline less negative than the preceding one.
  - C: IMOEX five-observation return < 0 while RGBI price-index five-observation return > 0, aligned on exact common dates.
  - D: five-observation realized volatility RV5 = sqrt(sum of five daily squared log returns) <= Q30 of the preceding 240 valid RV5 observations. Current RV5 excluded; NumPy linear quantile convention. Q30 replaces the overly restrictive proposed Q10 and is frozen, not optimized.
- Entry at next usable IMOEX close T+1; exit at close T+6; exactly one H5 horizon. The five stocks SBER, GAZP, LKOH, ROSN and NVTK are diagnostics only, not a basket or trigger.
- Frozen spec: `docs/futures_psycho/HFP008_LEFT_TAIL_EXIT_PROBABILITY_SPEC.md`.
- First implementation stage only: local read-only access smoke test `scripts/futures_psycho/experiments/08_check_hfp008_data_access.py`; report destination `docs/futures_psycho/HFP008_DATA_ACCESS_CHECK.md`.
- The smoke test checks existing processed Global Macro IMOEX/RGBI data and adjusted MOEX stock histories. It does not calculate research outcomes, download full histories, or generate a signal.
- Full TEST + SIGNAL runner is intentionally not implemented until the owner runs and reviews the smoke-test report. If exact series, schemas or coverage are inadequate, revise the data design or mark INSUFFICIENT/BLOCKED before full implementation.
- Proposed confirmatory family after preflight: net event return vs cash, excess vs cost-matched unconditional LONG IMOEX, and excess vs cost-matched left-tail-only baseline; one H5 horizon, 20 bps primary round-trip cost, 10/20/30/50 bps sensitivity, five-session cooldown, 10,000 circular moving-block bootstrap reps, block length 5, Holm FWER 5%, minimum 30 OOS trigger events and 30 observations per comparison sample.
- Status: **OWNER_APPROVED / SPEC_REGISTERED / PREFLIGHT_IMPLEMENTED / AWAITING_OWNER_RUN**. No full experiment has run; no result, signal or trade is supported.


## H-FP-008 — Left-Tail Exit Probability: preflight PASS and full runner implemented (2026-12-25)

- Owner pushed `docs/futures_psycho/HFP008_DATA_ACCESS_CHECK.md`; reviewed report SHA `0e355610bf096862aca40cc5602c29ed9e8ea42d`.
- Preflight PASS. Global Macro processed version is `2026-12-14-mox-working-saturday-v5`; IMOEX 7,262 usable rows (1997-09-22 to 2026-12-01), RGBI 5,916 (2002-12-30 to 2026-12-01), exact-date overlap 5,898. Stock adjusted histories: SBER 3,920; GAZP 3,167; LKOH 5,874; ROSN 3,167; NVTK 3,920 rows before board/date dedup; stock history through 2026-12-25.
- Full runner implemented: `scripts/futures_psycho/experiments/09_run_hfp008_left_tail_exit_probability.py`.
- The runner reads the two existing SQLite sources read-only, checks the processed-data version and schema, computes causal A/B/C/D features, runs the single H5 OOS test and three frozen comparisons, reports stock diagnostics, writes human Markdown and local ignored JSON only. No downloads or database writes.
- Feature definitions: trailing 240-observation simple IMOEX return <= -15%; adjacent non-overlapping negative 5-observation IMOEX returns with recent decline less negative; IMOEX 5-observation return <0 and RGBI price-index 5-observation return >0; RV5 <= Q30 of prior 240 valid RV5 observations, current excluded.
- Signal at T close; entry T+1 IMOEX close; exit T+6 close. OOS final 30% of synchronized feature-ready dates. Trigger and both baselines use independent five-session cooldown and identical entry/exit/continuity rules.
- Primary round-trip cost 20 bps; sensitivities 10/20/30/50. Inference: 10,000 circular moving-block bootstrap reps, block length 5; Holm FWER 5% over three primary comparisons. Minimum 30 OOS events and 30 observations in each benchmark. Failure of sample minimum => INSUFFICIENT.
- Comparisons: net trigger vs cash; net trigger excess vs cost-matched unconditional LONG IMOEX; net trigger excess vs cost-matched left-tail-only IMOEX (A true).
- Five stocks are diagnostics only; no equal-weight basket or index contribution attribution. Stock continuity uses approved TQBR/EQBR market calendar, TQBR priority, EQBR fallback, no forward-fill.
- Current proxy state is blocked when IMOEX/RGBI latest dates are unsynchronized or >7 calendar days stale. No result can be represented as executable MIX futures PnL or a trade signal.
- Report: `docs/futures_psycho/HFP008_LEFT_TAIL_EXIT_PROBABILITY_REPORT.md`.
- Local ignored machine output: `data/futures_psycho/hfp008_left_tail_exit_probability_results.json`; never commit.
- Owner-run command:
  ```powershell
  git pull origin main
  python scripts/futures_psycho/experiments/09_run_hfp008_left_tail_exit_probability.py
  ```
  Push only the Markdown report after review; never add the machine JSON.
- Status: **OWNER_APPROVED / PREFLIGHT_PASS / FULL_RUNNER_IMPLEMENTED / AWAITING_OWNER_RUN**. No experiment result, surviving hypothesis, proxy signal or trade exists yet.


## H-FP-008 refreshed macro source path correction — 2026-12-25

Post-run audit found that `refresh_working_dataset.py` writes `data/gm_dataset/global_macro_working_processed.sqlite`, while the H-FP-008 smoke test and full runner were pointed at the frozen `global_macro_processed.sqlite` (cutoff 2026-12-01). The owner had refreshed data correctly, but H-FP-008 did not consume it.

Corrected on `main`:
- H-FP-008 smoke test now reads `global_macro_working_processed.sqlite`.
- H-FP-008 full runner now reads that same working snapshot and requires fresh processor metadata: generation timestamp, sample cutoff, source fingerprint.
- Runner blocks when snapshot metadata is missing or cutoff/generation age exceeds seven calendar days. There is no fallback to the frozen snapshot.
- The frozen historical database and processor default cutoff are intentionally untouched.

The previous H-FP-008 report's two-event INSUFFICIENT result belongs to the old frozen snapshot through 2026-12-01. It is not the final rerun on refreshed data. After pulling, owner must run `python scripts/futures_psycho/dataset/refresh_working_dataset.py`, then rerun the H-FP-008 TEST + SIGNAL runner and push only its Markdown report. Machine JSON remains local/ignored.


Additional hardening: the runner also blocks if either actual latest usable IMOEX/RGBI observation is more than seven calendar days old. The generated human report now prints the working database path, processor generation timestamp, sample cutoff, and latest usable date for each index series. This distinguishes a fresh processing run from genuinely fresh source observations.
