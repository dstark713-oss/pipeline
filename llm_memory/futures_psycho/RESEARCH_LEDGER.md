# Initial Research Ledger

Дата компиляции: 2026-12-21. Этот документ переносит результаты из существующих исследований только с их исходными ограничениями. Никакой результат ниже сам по себе не является разрешением на фьючерсную сделку.

## 1. Рыночная структура и EDA

### Российские акции: PIT TOP50 EDA2
**Статус:** descriptive only.

- Исследование охватывает point-in-time TOP50 российских акций, а не весь рынок.
- Распределения доходностей тяжёлохвостые.
- Автокорреляция signed returns заметно слабее, чем persistence абсолютных доходностей и квадратов доходностей.
- Волатильность кластеризуется; масштаб поперечного разброса меняется во времени.
- Состав universe и концентрация оборота существенно меняются.

**Применение:** повышенная волатильность и тяжёлые хвосты должны быть базовой частью риска. Нельзя выводить направленный LONG-сигнал из volatility clustering или корреляций. Не переносить величины статистик на фьючерсные контракты без отдельной проверки.

Источник: docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md.

## 2. Российские акции: селекторы

### RS 240/60 и Ridge Target B / H20
**Статус:** историческое селекторное свидетельство в PIT TOP50, не готовая стратегия.

RS 240/60 имеет положительное историческое преимущество над matched random TOP10, но преимущество ослабло в периоде 2020–2026 и не включает полные издержки и total return. Target B + Ridge H20 показал положительный OOS lift относительно RS в зафиксированной выборке. Прямой исторический портфельный тест показал значимую просадку и не моделировал все реальные execution/liquidation effects.

**Граница:** эти инструменты формируют cross-sectional shortlist акций для более длинного spot-процесса. Они не предсказывают абсолютный рост и не являются подтверждёнными сигналами на фьючерсы 1–5 дней.

Источники:
- docs/research/models/results/rs_selector/RS_SELECTOR_FALSIFICATION_REPORT.md
- docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md
- docs/tools/rs_ru_stocks/README.md

## 3. Global Macro: поддержанные результаты

### H1 pooled RS20
**Статус:** прошёл frozen inference только на H20; H5 не прошёл.

RS20 как относительный cross-sectional ranking между десятью рынками показал поддержку на H20 по Rank IC и двум Top5 spread metrics после Holm correction. H5 gate не пройден. Это forward-origin ranking test, не портфельный бэктест и не абсолютный directional forecast.

**Граница:** H20 нельзя автоматически перенести на 1–5 дней; cross-market ranking не равен LONG-сигналу на конкретный FORTS-контракт.

Источник: docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md.

### H3-A volatility-state classification
**Статус:** survivor в Research Agent checkpoint, но не directional alpha.

Исследование относится к состоянию/классификации волатильности на горизонтах H5/H20. Оно может быть полезно для контекста риска и режима, но не сообщает, куда должен двигаться рынок.

### H3-B EWMA volatility
**Статус:** survivor/reference для оценки волатильности в исследовательском контуре.

EWMA(0.94) — принятая простая reference-модель. Прямое сравнение EWMA и HAR на H5/H20 не показало статистически подтверждённого превосходства одного над другим после Holm correction. Это не направленный сигнал и не готовый futures sizing rule.

Источники:
- docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md
- docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md
- docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_comparison.md

## 4. Global Macro: отрицательные и ограниченные результаты

### H4 CNY/RUB trend
**Статус:** не поддержан в тестированной спецификации.

Momentum-20 и linear-regression slope-60 не показали подтверждённого улучшения прогноза над baseline на первичном H20 gate. Не реанимировать простым изменением окна или знака после просмотра результата.

### CNY/RUB ARIMA
**Статус:** не поддержана как текущая спецификация.

ARIMA не показала подтверждённого превосходства над основными базовыми прогнозами после множественной коррекции. Не использовать как источник направленного сигнала.

### Stage 2 межрыночные связи
**Статус:** Batch 1–4 tested relationships KILLED; P5 имеет один узкий survivor.

Единственный survivor P5 — persistence rolling correlation NASDAQ100–S&P500. Он показывает устойчивость самой зависимости, а не прогноз доходности, не причинность и не alpha. Остальные проверенные пары/отношения не прошли свои gates или имели недостаточную поддержку.

**Поправка:** отрицательные результаты снижают prior для общих межрыночных историй. Не строить торговую идею на простом утверждении, что рост одного рынка обязательно передастся другому.

Источники: docs/research/global_macro_trading/reports/stage2_batch1_scope.md, stage2_batch2_scope.md, stage2_batch3_results.md, stage2_batch4_p4_results.md, stage2_p5_results.md.

### H6 per-instrument model attempts
**Статус:** Matching — descriptive baseline; Elastic Net — KILLED; Decision Tree и HistGradientBoosting — KILLED.

В тестированной спецификации нелинейные модели проиграли train-fold climatology по всем binary instrument/horizon combinations; положительные отдельные клетки не выдержали множественную коррекцию. Это аргумент против бессистемного усложнения модели, а не запрет на boosting при наличии новой обоснованной гипотезы.

### H6 shared market state
**Статус:** M0 observable baseline закрыт; M1 находится в исследовании/разработке; OOS-вердикта нет.

M0 — описательная база координат состояния. Согласованы две конкурирующие GMM-ветки и их спецификация, но завершённый OOS результат M1 в текущем снимке отсутствует. Не считать согласованный дизайн доказательством существования полезных состояний.

Источники: docs/research/global_macro_trading/README.md, JOURNAL.md, reports/h6_shared_market_state_report.md.

### C4 marginal tail risk
**Статус:** формальный challenger protocol: 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT. Архитектурное решение оставило EWMA-Gaussian как reference/candidate; остальные текущие спецификации не допущены. Это не подтверждённый универсальный tail-risk forecast и не directional signal.

### C5 и C9
C5 joint-tail research отложен без научного вердикта. C9 factor/residual decomposition остаётся концептуальной идеей без согласованной технической спецификации и результатов.

## 5. Toy-проекты

Author toys с HMM regime discovery и price-interaction boosting явно помечены как NON-RESEARCH / NON-PRODUCTION. Их выводы не входят в доказательную базу, не являются подтверждёнными quant tools и не должны влиять на сайзинг или торговое решение.

## 6. Применимость к Futures Psycho

На дату создания этой памяти нет подтверждённого исследования, которое одновременно:
- использует реальные FORTS-контракты и корректную контрактную историю;
- тестирует LONG-only торговлю;
- оценивает горизонт 1–5 дней;
- учитывает экспирации, роллирование, базис, комиссии, спреды, проскальзывание, маржу и гэпы;
- показывает устойчивый net-of-cost результат;
- проверяет вклад стратегии в общий портфель.

Поэтому текущая доказательная база полезна как prior для volatility/risk awareness, cross-asset context и формирования гипотез, но не как готовая торговая система. Первые торговые гипотезы должны возникнуть из reasoning, после чего мы отдельно проверим, какие из них можно подтвердить существующими данными и инструментами.

## 7. Transfer boundary and initial Futures Psycho research sequence

Existing RS evidence is a useful reason to test a relative-strength baseline first, not permission to assume it works on FORTS. The stock RS/Ridge results concern a point-in-time stock selector and longer-horizon spot process; global pooled RS20 passed H20 but not H5. Neither result proves absolute LONG direction or net-of-cost performance for 1–5-day futures.

The first task is therefore a **transfer validation**, not a claim of a new edge: establish whether RS ranking survives a properly mapped eligible FORTS universe and the target decision horizon. The test must distinguish cross-sectional ranking quality from absolute return/direction and from executable strategy returns.

The first candidate after that baseline is **Dual Momentum**: relative strength for selection plus an absolute-momentum gate for deciding whether a LONG is justified at all. It remains a proposed hypothesis until its complete specification and test family are agreed. If supported but risk characteristics are poor, investigate a separately registered risk overlay rather than silently tuning the original strategy.

No FORTS test, futures signal or quantitative run is implied by this research sequence. All specifications, thresholds and practical gates must be fixed before running; all explored variants remain in the multiple-testing record.

## 8. First Futures Psycho hypothesis: unified cross-asset RS

The owner selected a deliberately simple first design: rank every eligible FORTS underlying ticker in one combined universe and select the top three, regardless of whether an instrument is a single stock, index, bond index, FX, commodity or crypto. The single-stock contract list must be built and verified; inclusion in a stock dataset does not establish that a corresponding FORTS future exists or has usable history.

The primary candidate uses trailing 20-session roll-adjusted futures total return as the relative-strength score. It evaluates holding horizons H1–H5 as a pre-registered family. RS does not include an absolute LONG filter. It may rank the least-bad assets during a broad selloff; whether those relative leaders should actually be held LONG is a separate subsequent hypothesis.

Two-stage selection (first rank baskets such as IMOEX versus RGBI, then choose top stocks within a winning basket) is a separate architecture and must not contaminate the unified top-three baseline. IMOEX and its constituent stocks may coexist in H-FP-001; their overlapping economic exposure must be measured rather than hidden.


 
### Acceptance thresholds — frozen proposal for H-FP-001
- **Layer A statistical pass:** mean out-of-sample Spearman Rank IC must be positive and pass the pre-registered Holm-adjusted one-sided test at family-wise alpha = 0.05 across H1–H5. The top-three portfolio's net excess return over the full-universe equal-weight reference must also be positive, with a one-sided 95% block-bootstrap lower confidence bound above zero. If either condition fails, H-FP-001 is not statistically supported for that horizon family.
- **Layer B portfolio pass:** net Sharpe and net Calmar are both primary. The top-three portfolio must have positive net Sharpe and positive net Calmar, and its improvement over the full-universe equal-weight reference must be positive for both metrics, with one-sided 95% block-bootstrap lower confidence bounds above zero. If the point estimates improve but confidence bounds include zero, status is INSUFFICIENT, not SUPPORTED.
- **Practicality vetoes:** even if the above gates pass, do not advance if net results depend on illiquid contracts, impossible lot rounding, unavailable margin, unstable contract rolls, one isolated asset/period, or unacceptable gap/tail loss. The strategy must be feasible using the actual contract master and portfolio risk budget.
- No separate universal CAGR or MDD threshold is imposed at this stage; they are supporting diagnostics and risk veto inputs. Do not optimize the strategy to them after seeing results.

The evaluation has two gates:
- **Statistical:** primary cross-sectional Spearman Rank IC; key economic confirmation is top-three excess return over the equal-weight full universe, net of costs. Walk-forward/OOS inference must account for overlap and serial dependence. Correct the declared H1–H5 family with Holm FWER 5%.
- **Portfolio:** net Sharpe and net Calmar are primary. CAGR, MDD, realized volatility, turnover, tail losses, concentration and margin utilization are supporting diagnostics. The top-three portfolio is evaluated jointly with equal ex-ante risk contributions from lagged volatility as the primary sizing convention; equal-notional is diagnostic only.

The portfolio reference includes full-universe equal weight and random-top-three null. These are comparison references, not alternative fitted models. No universal numeric performance cutoff is asserted yet: practical minimum effects and confidence requirements must be frozen before result inspection, using sample size and realistic costs. Both statistical and portfolio gates must be acceptable for the result to be considered useful.

This is a proposed design, not an empirical finding. No RS/FORTS test has been run and no quantitative threshold has been calibrated. The previously documented RS stock/global results remain priors only, not proof of H-FP-001.

## 9. Official FORTS universe source and single-stock inventory task

MOEX's current public page states that 71 futures on Russian issuers' shares are traded; the list is maintained as the product line changes. The canonical machine-readable source is the MOEX ISS futures directory at `/iss/engines/futures/markets/forts/securities`. MOEX announced that the legacy `FORTS_LIST.TXT` publication was discontinued in favor of ISS. The single-stock inventory must therefore be reconstructed from current ISS contract records and intersected with the user's available Russian-stock datasets.

Inventory rules:
1. Pull all current FORTS futures contracts from ISS, not options and not unrelated markets.
2. Identify single-stock underlyings by the underlying asset fields and contract descriptions.
3. Map contract codes to underlying dataset tickers, including legacy/current code aliases where justified.
4. Verify that each underlying is present in the user's data and that the futures price history itself is available or can be reconstructed without inventing prices.
5. Track quarterly deliverable futures and perpetual futures as distinct contract structures; include only those with reliable return history and realistic execution/roll treatment.
6. Keep foreign-stock perpetual futures out of the first stock universe unless their underlying data are actually available and approved for inclusion. The December 2026 MOEX perpetual guide lists many such instruments, but a contract listing alone does not establish dataset coverage.
7. Save a dated contract master with contract code, underlying ticker, asset class, contract type, expiry/roll convention, multiplier, first/last observation, liquidity and data-quality status.

The count of 71 is a public exchange page's current headline count, not the final eligible research universe. The actual eligible count must be established by the dated ISS-to-dataset intersection.
Sources: MOEX single-stock futures page (https://www.moex.com/ru/derivatives/equity/stocks/); MOEX ISS contract directory documentation (https://docshub.moex.com/docs/protocols/ISS/futures/iss_engines_futures_markets_forts_securities); MOEX notice on discontinuing FORTS_LIST.TXT (https://www.moex.com/n94032).



## 10. Owner-approved data simplification — spot-proxy RS research (2026-12-21)

The owner declined the paid MOEX Algo subscription required for direct futures history and approved using existing spot/underlying data for the first RS experiment. This is a deliberate proxy assumption to accelerate research, not a methodological equivalence claim.

The new builder reads the existing adjusted MOEX SQLite and Global Macro processed SQLite read-only and writes a long-form Parquet panel. It reuses existing stock-panel board selection/aggregation, excluded ticker and suspension rules, and the Global Macro processed observation statuses/continuity segments. It does not create SQL, does not run a separate audit phase, and does not fill or synthesize missing prices.

The proxy panel contains all observed adjusted MOEX stock securities and the ten tradable Global Macro series. Context markers and volume-only proxies are excluded. Brent/Gold/Copper remain vendor continuous-futures proxies rather than verified spot prices; adjusted MOEX stock prices do not reinvest cash dividends. The stock universe still requires intersection with verified actual FORTS underlying availability before RS inference.

The first implementation is `scripts/futures_psycho/dataset/01_build_spot_proxy_dataset.py`; local output is `data/futures_psycho/spot_proxy_panel.parquet`. It has been committed but not executed against the owner's local data. No quantitative result or signal exists.

The RS test must use stricter slippage/cost assumptions than a low-friction spot study. Exact numerical costs are to be proposed and frozen before inspecting RS results. Report proxy gross/net outcomes and sensitivity, and never describe them as actual futures PnL or a verified futures signal.


## Futures Psycho H-FP-001 — corrected RS20 spot-proxy result (2026-12-22)

**Finding:** limited cross-sectional ranking evidence, no economically supported strategy. The corrected owner-run OOS test covers 57 eligible stock underlyings from 2018-01-17. Rank IC is positive and Holm-significant for H2-H5 (0.0133, 0.0176, 0.0193, 0.0199; adjusted p 0.0420, 0.0375, 0.0375, 0.0375); H1 is not significant (0.0062; p 0.1119). But the TOP3 portfolio's excess over the equal-weight universe has a negative one-sided 95% block-bootstrap lower bound at every horizon even at zero costs. Therefore the economic gate fails for H1-H5. At 20 bp round trip the excess is negative for H1-H3 and H5, and essentially zero for H4; confidence bounds remain negative. Higher costs deteriorate the outcome.

Gross spot-proxy portfolio diagnostics H1-H5: Sharpe 0.483/0.539/0.393/0.445/0.375; Calmar 0.235/0.225/0.137/0.161/0.150; CAGR 10.22%/11.88%/7.39%/8.99%/6.84%; MDD -43.49%/-52.70%/-53.95%/-55.66%/-45.71%; volatility 28.50%/28.08%/27.95%/27.85%/27.18%. Gross metrics are not evidence of net tradability and remain proxy-only.

**Interpretation:** RS20 may contain a weak relative-ranking association at H2-H5, but this does not establish an economically useful LONG-only strategy. Ranking significance and economic/portfolio utility are separate gates; the latter fails. Final decision: **NO TRADES; baseline closed.** No post-hoc tuning or replacement hypothesis is authorized by this result.

**Scope warning:** spot-proxy only, not a FORTS futures backtest, not executable PnL and not a live signal. Futures basis, rolls, margin, multipliers and real execution are absent. Current ISS listing snapshot was used without historical point-in-time membership reconstruction.
