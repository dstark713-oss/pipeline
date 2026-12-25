# Hypothesis Ledger

## Назначение

Реестр всех гипотез, проверок и семейств тестов Futures Psycho. Его задача — не допускать скрытого перебора и постфактум выбора удачного результата.

На дату первичной калибровки подтверждённых фьючерсных торговых гипотез нет. Никакая гипотеза не считается проверенной только потому, что она выглядит экономически правдоподобно.

## Статусы

- PROPOSED — идея записана, дизайн ещё не согласован.
- OWNER_APPROVED — владелец согласовал конкретный дизайн.
- IMPLEMENTED — код/скрипт создан.
- OWNER_RUN — владелец сообщил о запуске.
- REVIEWED — результаты и ограничения проверены.
- SUPPORTED — заранее заданный gate пройден в указанной спецификации.
- KILLED — заранее заданный gate не пройден.
- INSUFFICIENT — данных/мощности недостаточно для вердикта.
- MONITORING — гипотеза не тестируется повторно, наблюдается по заранее указанным условиям.

Статусы не взаимозаменяемы. Commit не доказывает запуск; запуск не доказывает валидность; статистическая поддержка не означает торговую ценность.

## Обязательная карточка гипотезы

Для каждой гипотезы фиксировать до теста:
1. ID и дату регистрации.
2. Наблюдаемый факт и экономический механизм.
3. Объект решения: какой конкретный выбор должен улучшиться.
4. Universe и правила допуска инструментов.
5. Target и точное определение результата.
6. Горизонт 1–5 дней и единицу времени.
7. Decision timestamp и PIT-доступность каждого признака.
8. Baseline, с которым сравнивается гипотеза.
9. Validation / walk-forward / purge / embargo.
10. Primary metric и практический минимальный эффект.
11. Семейство тестов: все варианты инструмента, горизонта, признаков, порогов и моделей, которые могут повлиять на выбор.
12. Inference и correction method.
13. Missingness, continuity, contract roll и execution-cost assumptions.
14. Условия SUPPORTED, KILLED и INSUFFICIENT.
15. Kill conditions и дата maturity.
16. Статус согласования владельца.

## Multiple-testing governance

- Один скрипт в день не отменяет множественное тестирование.
- Нельзя последовательно пробовать варианты до появления положительного p-value, а затем показывать только победителя.
- Все confirmatory варианты и метрики регистрируются как одна заранее заданная family.
- Для confirmatory family метод коррекции фиксируется до просмотра результата; стандартный кандидат — Holm FWER.
- Для exploratory screening можно применять BH FDR, но exploratory результат не становится подтверждающим без отдельной заранее зафиксированной проверки.
- Повторное использование тех же данных после просмотра результатов увеличивает исследовательскую множественность; новый запуск не является независимой репликацией.
- Результаты по разным контрактам/экспирациям, горизонтам и режимам не объединяются без обоснованного estimand.
- Если данных недостаточно, результат INSUFFICIENT, а не «почти поддержан».

## Первичный статус

- Активные зарегистрированные Futures Psycho hypotheses: 0.
- SUPPORTED trading hypotheses: 0.
- KILLED trading hypotheses: 0.
- Quantitative runs performed by Futures Psycho: 0.
- Новые количественные запуски требуют согласования владельца.

## Calibration update — initial research queue (2026-12-21)

The following sequence is recorded as proposed work, not as evidence of profitability and not as authorization to run tests.

### Transfer baseline: existing RS
- **Role:** baseline/transfer-validation task, not a new candidate trading hypothesis.
- **Question:** does the existing relative-strength information retain useful ranking value when mapped to actually tradable FORTS futures and evaluated at the 1–5-day decision horizon?
- **Prior limitation:** existing stock RS and global RS findings were produced on different universes and/or horizons. They do not establish absolute LONG alpha for short-horizon futures.
- **Required controls:** eligible contract mapping, point-in-time universe, realistic roll/expiry treatment, costs and execution assumptions, matched simple baselines, walk-forward/OOS evaluation and explicit separation of relative ranking from absolute direction.
- **Status:** PROPOSED transfer validation. No run authorized or performed.

### Candidate hypothesis H-FP-001: Dual Momentum
- **Role:** first candidate trading hypothesis after the RS baseline is specified.
- **Mechanism:** combine relative momentum (which eligible instrument is stronger) with absolute momentum (whether its own trend/return state supports a LONG rather than merely being less weak than peers).
- **Decision object:** select or abstain from LONG exposure in eligible FORTS contracts over a 1–5-day holding horizon.
- **Status:** PROPOSED. The exact lookbacks, thresholds, target, decision timestamp, universe eligibility, baselines, costs, validation, primary metric, practical effect threshold and multiple-testing family remain to be designed and approved before any run.
- **Important:** do not count parameter variants as independent hypotheses or conceal them. Register the full family before examining results.
- **Conditional next step:** only if the agreed Dual Momentum specification is supported but exhibits unacceptable drawdown/tail risk, propose a separately registered risk-overlay family. No overlay is presumed effective.

The active count must distinguish registered candidate hypotheses from baseline transfer tasks. Current quantitative runs remain 0. No quantitative run is authorized by this entry.

## Revised initial queue — 2026-12-21

### H-FP-001 — Pure cross-asset RS top-three (first hypothesis)
- **Status:** PROPOSED; design candidate specified, no run authorized or performed.
- **Universe:** one combined, point-in-time pool of all eligible FORTS underlyings with verified actual futures contracts and sufficient usable futures history. Asset classes compete directly; no separate stock/index/commodity/crypto ranking pools.
- **Single-stock coverage:** build and maintain a verified FORTS single-stock contract master. Stock dataset membership alone is not sufficient evidence of a tradable futures contract.
- **Score:** trailing 20-trading-session total return of a roll-adjusted futures series, known at the evening decision timestamp.
- **Selection:** top 3 across the combined universe, LONG-only; no absolute-momentum or market-regime gate in the pure RS specification.
- **Horizons:** H1–H5, pre-registered as one test family. Holm FWER 5% across the five horizons. The primary lookback is fixed at 20 sessions; other lookbacks/filters/universe variants are exploratory and must be registered.
- **Layer A statistical gate:** primary Spearman Rank IC of cross-sectional RS rank versus forward net futures return; key economic confirmation is top-three excess return versus equal-weight full-universe return, net of costs. Walk-forward/OOS inference must account for overlapping horizons and serial dependence. Freeze the inference method and practical minimum effect before results.
- **Layer B portfolio gate:** primary net Sharpe and net Calmar; supporting CAGR, MDD, volatility, turnover, tail loss, concentration and margin utilization. Top-three weights use inverse-lagged-volatility weights (an equal-standalone-volatility proxy, not full correlation-aware risk parity) for the primary portfolio implementation; equal-notional top-three is diagnostic only. Account for correlated and nested exposures.

 
### Acceptance thresholds — frozen proposal for H-FP-001
- **Layer A statistical pass:** mean out-of-sample Spearman Rank IC must be positive and pass the pre-registered Holm-adjusted one-sided test at family-wise alpha = 0.05 across H1–H5. The top-three portfolio's net excess return over the full-universe equal-weight reference must also be positive, with a one-sided 95% block-bootstrap lower confidence bound above zero. If either condition fails, H-FP-001 is not statistically supported for that horizon family.
- **Layer B portfolio pass:** net Sharpe and net Calmar are both primary. The top-three portfolio must have positive net Sharpe and positive net Calmar, and its improvement over the full-universe equal-weight reference must be positive for both metrics, with one-sided 95% block-bootstrap lower confidence bounds above zero. If the point estimates improve but confidence bounds include zero, status is INSUFFICIENT, not SUPPORTED.
- **Practicality vetoes:** even if the above gates pass, do not advance if net results depend on illiquid contracts, impossible lot rounding, unavailable margin, unstable contract rolls, one isolated asset/period, or unacceptable gap/tail loss. The strategy must be feasible using the actual contract master and portfolio risk budget.
- No separate universal CAGR or MDD threshold is imposed at this stage; they are supporting diagnostics and risk veto inputs. Do not optimize the strategy to them after seeing results.

- **Interpretation:** RS ranks relative winners only. It does not answer whether the absolute market return is positive or whether a LONG should be opened. Pure RS may rank the least-bad assets during a broad decline; this is intentional and must be visible in the results.
- **Baseline comparison:** report full-universe equal-weight return and a random-top-three null/reference. These are comparison references, not competing fitted models.
- **Decision:** require both statistical and portfolio layers to be acceptable. No post-hoc selection of the best horizon or variant.

### H-FP-002 — Two-stage asset basket then stock selection
- **Status:** FUTURE / PROPOSED separately; not part of H-FP-001.
- First rank eligible asset-class/index instruments (e.g. IMOEX versus RGBI and other eligible macro instruments); only if the equity basket ranks sufficiently strongly, rank eligible single stocks and choose top names.
- This is a separate architecture and test family, to be compared with the unified all-ticker H-FP-001 only after the pure RS baseline has been evaluated.

### H-FP-003 — Absolute LONG eligibility layer
- **Status:** FUTURE / NOT SPECIFIED.
- A separate layer may decide whether relative leaders have sufficient absolute expected return/trend conditions to justify a LONG. It must not be mixed into or used to redefine the H-FP-001 RS score.

### H-FP-004 — Dual Momentum
- **Status:** FUTURE / PROPOSED.
- Candidate combines relative momentum ranking with an absolute-momentum gate. It is not the first baseline and cannot be tested as a replacement for H-FP-001 before the RS specification is evaluated.

Active queue counts: H-FP-001 proposed first hypothesis; H-FP-002/003/004 future proposals. Quantitative runs remain 0. No run is authorized by this ledger entry.



## Data implementation update — 2026-12-21

Owner-approved simplification for the first RS experiment: use existing spot/underlying proxy series instead of paid MOEX Algo futures history. The primary ranking concept remains unified cross-asset RS20 TOP3 with H1–H5 holding horizons and no absolute LONG filter. The implementation target is now a spot-proxy transfer test, not a futures-return test.

The Parquet builder is committed at `scripts/futures_psycho/dataset/01_build_spot_proxy_dataset.py`. It has not yet been run locally. The RS experiment script is deliberately deferred until the owner builds the Parquet, so its schema and actual available universe can be grounded in the produced dataset. The experiment must intersect stocks with verified FORTS underlyings; all stock SECIDs in the panel are not automatically eligible futures underlyings.

Stricter slippage/cost assumptions are required. Exact numeric assumptions and the final inference implementation remain to be frozen before result inspection. No quantitative run has occurred; H-FP-001 remains PROPOSED and no signal is supported.


## H-FP-001 implementation freeze — 2026-12-22

The owner directed local-only execution. Experiment runner and config are committed. The stock universe is generated before the statistical run from the current MOEX ISS FORTS session securities table intersected with the observed MOEX stock panel; contract series collapse to one underlying ticker. Current listing is accepted without historical listing reconstruction, but the limitation remains explicit.

The economic layer reports Sharpe, Calmar, CAGR, MDD and volatility for each scenario. Cost grid: commission 5/10/15/20 bps per side x slippage 5/10/15/20/25 bps per side, plus gross reference. Round-trip stressed cost spans 20-90 bps. A random TOP3 selection control is included alongside the equal-weight universe benchmark.

Run sequence: --prepare-universe first, inspect and push the frozen JSON; then --run. No local or sandbox execution by the assistant. No results or PASS are claimed until owner-run outputs are returned and reviewed.


## H-FP-001 owner-run baseline review (2026-12-22)

- **Baseline output reviewed:** H2-H5 Rank IC positive and Holm-adjusted significant; gross TOP3-vs-equal-weight economic lower bound positive only for H1/H2; at 20 bps round-trip, TOP3-vs-equal-weight excess is negative for H1/H2 and only marginally positive for H3/H4 with confidence bounds below zero; H5 is negative. No horizon meets the economic gate under costs.
- **Decision:** retain as baseline; do not admit RS20 into a trading signal. This is spot-proxy evidence only.
- **Review defects:** random TOP3 relative excess had common costs incorrectly subtracted; portfolio metrics used row-stride sampling that did not guarantee non-overlapping forward windows across missing/heterogeneous instrument calendars; 5th/95th bootstrap quantiles were labelled as 95% CI despite representing a central 90% interval / one-sided 95% bounds.
- **Corrections committed:** equal cost treatment for TOP3 and random TOP3; greedy cross-sectional forward-window purging and spacing-based annualization; explicit one-sided 95% bootstrap field names.
- **Status:** OWNER_RUN / REVIEWED provisionally for the original baseline; corrected rerun pending. Not SUPPORTED for trading.


## H-FP-001 corrected owner-run result and decision (2026-12-22)

- **Status:** COMPLETED BASELINE / NO TRADES. Not admitted to any signal.
- **Data scope:** spot-proxy only; OOS from 2018-01-17; 57 frozen eligible stock underlyings.
- **Statistical result:** Rank IC passed Holm FWER 5% for H2-H5 (IC 0.0133-0.0199; adjusted p 0.0420-0.0375). H1 failed (IC 0.0062; adjusted p 0.1119).
- **Economic result:** TOP3 excess over full-universe EW had a negative one-sided 95% bootstrap lower bound at every horizon, including gross/no-cost reference. Therefore no horizon passes the economic confirmation gate. At 20 bp round-trip, H1-H3/H5 excess is negative and H4 is effectively flat; all lower bounds remain negative. Higher costs worsen results.
- **Portfolio diagnostics:** gross Sharpe H1-H5 = 0.483/0.539/0.393/0.445/0.375; gross Calmar = 0.235/0.225/0.137/0.161/0.150; gross CAGR = 10.22%/11.88%/7.39%/8.99%/6.84%; gross MDD = -43.49%/-52.70%/-53.95%/-55.66%/-45.71%; gross volatility = 28.50%/28.08%/27.95%/27.85%/27.18%. These are spot-proxy diagnostics only.
- **Methodology:** corrected runner uses cross-sectional greedy forward-window purging, spacing-based annualization, one-sided 95% bootstrap labels and equal cost treatment for TOP3/random TOP3. Corrected owner-run artifacts are in data/futures_psycho/rs20_spot_proxy_results.json, data/futures_psycho/rs20_spot_proxy_cost_grid.csv and docs/futures_psycho/RS20_SPOT_PROXY_REPORT.md.
- **Decision:** NO TRADES. Do not optimize or rescue H-FP-001 post hoc. Do not replace it with another hypothesis during the same session. Any future idea is a separately registered hypothesis with a frozen specification. H-FP-001 is not a real futures backtest and cannot be described as futures PnL or a live signal.


## H-FP-004 — owner approval and frozen implementation (2026-12-22)

**Status:** OWNER_APPROVED / IMPLEMENTED on `main`. This dated entry supersedes the earlier FUTURE / PROPOSED status above. No owner-run test has occurred yet.

### Frozen hypothesis
Combining relative momentum ranking with an absolute momentum eligibility gate improves the net LONG-only result over pure RS TOP3, the equal-weight eligible universe and cash.

### Frozen specification
- **Universe:** the existing H-FP-001 spot-proxy panel, restricted to the frozen 57-stock FORTS-underlying intersection plus the ten registered macro proxy series. Current stock eligibility comes from the previously frozen MOEX ISS snapshot; historical point-in-time membership is not reconstructed.
- **Relative momentum:** 20 observations, log return.
- **Absolute momentum:** same 20-observation log return; eligible only when strictly greater than 0.
- **Selection:** rank eligible instruments by relative momentum and hold up to TOP3 LONG.
- **Partial selection:** if fewer than three pass, hold only the available passers; unused weight remains cash. If none pass, hold cash.
- **Horizons:** H1 and H5 observations per instrument. Exactly two pre-registered horizons; no H2/H3/H4 grid and no horizon above five days.
- **Costs:** 10/20/30/40/50 bps all-in round trip. No scenario above 50 bps. 10 bps is the confirmatory cost; 20–50 bps are robustness stresses.
- **Comparators:** pure RS TOP3, equal-weight full eligible universe and cash/zero return.
- **Inference:** primary cross-sectional Spearman Rank IC is calculated among absolute-momentum passers; its two-horizon family (H1/H5) uses Holm FWER 5%. Economic paired comparisons (Dual Momentum minus pure RS, equal-weight universe and cash) form a separate six-test family with Holm FWER 5%. Moving-block bootstrap uses 4,000 replications and block length 5; IC resampling preserves missing-date gaps. All portfolio strategies use identical greedily purged non-overlapping OOS cohorts.
- **Survival gate per horizon:** at 10 bps, mean Rank IC among absolute-momentum passers must be positive, its one-sided 95% lower bound must be above zero and its Holm-adjusted p-value must be below 0.05; all three paired excess-return one-sided 95% lower bounds must be above zero and all three economic Holm-adjusted p-values must be below 0.05; Dual Momentum net mean return, Sharpe and Calmar must be positive. KILLED when a required paired mean or net mean is non-positive with sufficient sample; otherwise INSUFFICIENT. H1 and H5 are assessed separately, with the six-test family corrected jointly.
- **Economic diagnostics:** net Sharpe, Calmar, CAGR, MDD, volatility, 5% VaR/CVaR, worst cohort return, average positions and estimated round-trip turnover. Turnover is a portfolio-level notional proxy (twice average invested fraction), not actual contract-level fills.
- **Implementation:** one owner-run invocation performs historical TEST and current proxy SIGNAL under the same frozen rule and panel snapshot. Grouped shifts, wide matrices, NumPy ranking/portfolio construction and bootstrap resampling are vectorized. No per-instrument feature loop or per-date ranking loop.
- **Execution boundary:** the data are spot/underlying proxies, not actual FORTS futures history. ISS contract identifiers are informational; live futures quotes, spreads, margin and executable prices are not verified. Macro proxy-to-FORTS contract mappings are not verified. A surviving proxy result is a reason for actual-futures validation, not an executable trade signal.

### Implementation files
- Config: data/futures_psycho/hfp004_dual_momentum_config.json
- Runner: scripts/futures_psycho/experiments/03_run_hfp004_dual_momentum.py
- Frozen spec: docs/futures_psycho/HFP004_DUAL_MOMENTUM_SPEC.md
- Owner-run outputs: data/futures_psycho/hfp004_dual_momentum_results.json, data/futures_psycho/hfp004_dual_momentum_cost_grid.csv, docs/futures_psycho/HFP004_DUAL_MOMENTUM_REPORT.md

No results, survival status or current trade signal are claimed until the owner runs the script locally and pushes the outputs.


### Signal mechanics addendum — 2026-12-22
- Entry trigger: at the latest completed panel observation, 20-observation log momentum is strictly positive and the instrument ranks within TOP3 among all eligible passers.
- If fewer than three pass, each available passer receives one-third portfolio weight; the unused weight remains cash. If none pass, cash.
- Exit at the close after the selected H1 or H5 observation horizon. No discretionary extension or unregistered stop.
- A proxy candidate is not an executable FORTS order. Actual contract quote, spread, liquidity and margin remain unverified.


## H-FP-004 owner-run result and final decision — 2026-12-22

- **Status:** KILLED at both registered horizons; NO SIGNAL / NO TRADES. Owner ran the frozen TEST + SIGNAL script locally and pushed the outputs. The current proxy signal is `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`; no candidates are emitted. Narrative does not override this result.
- **Run:** generated 2026-12-22 18:32:08 UTC; OOS starts 2018-01-17; 67 spot-proxy instruments (57 frozen stock underlyings + 10 macro proxy series); panel range 1990-01-02 through 2026-12-22. This is not a FORTS futures backtest.
- **H1:** Rank IC -0.00971; one-sided 95% lower bound -0.01900; upper bound -0.00016; Holm p=1.000. Net Dual Momentum mean -0.000157 per cohort; Sharpe -0.092; Calmar -0.085. The positive excess mean versus pure RS is negligible (+0.0000115) and its lower bound is negative (-0.0000281). KILLED.
- **H5:** Rank IC -0.00551; one-sided 95% lower bound -0.01932; upper bound +0.00800; Holm p=1.000. Net Dual Momentum mean is positive (+0.002019), Sharpe 0.250 and Calmar 0.063, but all three paired economic gates fail: lower bounds are negative and Holm-adjusted p-values are approximately 1.000. Excess versus pure RS is effectively zero (mean -0.00000548). KILLED, not a marginal survivor.
- **Critical diagnostic:** the absolute-momentum gate barely constrained the portfolio: average positions were 2.98 of 3 and average invested fraction about 99.3% at both horizons. The proposed Dual Momentum therefore behaved almost exactly like pure RS. It did not demonstrate incremental value from the absolute filter.
- **No post-hoc rescue:** do not change lookback, threshold, TOP-N, horizon, universe or cost assumptions to revive H-FP-004. Any genuinely different causal mechanism must be separately registered and approved.

### Cumulative learning after H-FP-001 and H-FP-004

1. H-FP-001 was a 57-stock spot-proxy RS20 baseline. Rank IC was positive and Holm-significant at H2-H5, but TOP3 economic excess versus equal-weight had a negative one-sided 95% lower bound at every horizon even before costs. It was not admitted to trading.
2. H-FP-004 expanded the same spot-proxy panel to 67 instruments by adding ten macro proxies, but retained the 20-observation raw-return ranking, TOP3 LONG selection and short holding horizons. Both H1 and H5 were killed. These are related tests, not two independent replications across unrelated data-generating processes.
3. The shared negative lesson is specifically about the tested family: short-horizon, long-only TOP3 selection from raw trailing 20-observation returns on spot/underlying proxies did not establish robust economic value. It is not proof that all momentum, trend, relative strength, or futures strategies fail.
4. H-FP-001 showed that a ranking association can be statistically real without producing portfolio-level economic excess. H-FP-004 showed that adding a simple positive-return eligibility filter did not solve this; the filter passed almost the entire TOP3 portfolio and added effectively no value over pure RS.
5. H-FP-004's pooled 67-instrument result cannot be cleanly attributed to stocks versus macro assets: universe composition, cross-asset trading calendars, proxy quality and unnormalized return scales differ. The result motivates a better-defined mechanism and data mapping, not a post-hoc stock-only rerun.
6. Both experiments use spot/underlying proxies. They do not establish actual FORTS futures PnL, basis/roll behavior, contract-level costs, liquidity or margin effects. Proxy failure is evidence against the tested proxy specification, not a definitive verdict on every corresponding futures implementation.

### Implications for the next hypothesis

- Do not propose another cosmetic variant of raw 20-observation momentum, TOP3, or a simple absolute threshold. No window/threshold/horizon fishing to rescue either result.
- Start from the first-pass narrative and cumulative learning, then identify a distinct causal channel with a specific 1–5-day transmission path, observable leading variable/catalyst, directional LONG asymmetry and measurable invalidation.
- Prefer mechanisms that explain *why* a particular FORTS underlying should reprice over the next 1–5 days, rather than assuming recent price strength itself is the cause. Examples of mechanism classes to investigate (not approved hypotheses): rate repricing and duration sensitivity; physical supply/logistics shocks and commodity curve response; event-driven sector cash-flow repricing; cross-market transmission with a measurable lead-lag channel.
- Separate heterogeneous asset classes unless a documented mechanism justifies pooling them. If a cross-asset ranking is proposed, specify comparable signal scaling, synchronized observation timing and contract/proxy mapping before testing.
- Improve evidence fidelity where feasible: actual FORTS contract histories, rolls, quotes and realistic costs are preferable. If spot proxies are used, label the experiment as transfer research and never treat a surviving proxy result as an executable futures signal.
- The next session must refresh the current narrative before proposing a hypothesis. The examples above are search directions, not a pre-approval or a watchlist. The owner must approve a complete frozen design before any script is written.


## H-FP-005 — Breadth-confirmed recovery (2026-12-23)

- Status: **OWNER_APPROVED / IMPLEMENTED / AWAITING_OWNER_RUN**.
- Claim: persistent broad participation, measured by PIT TOP50 advance/decline breadth, may predict positive IMOEX proxy returns over H1–H5 and motivate a later MIX futures validation. The frozen rule has no separate prior-drawdown filter, so it tests breadth-led participation rather than a narrowly conditioned post-selloff rebound.
- Mechanism: demand diffusion after a broad selloff may distinguish market-wide recovery from a narrow index-heavy rebound.
- Frozen trigger: breadth = advancers/(advancers+decliners), at least 30 valid names, above its trailing 252-valid-session 75th percentile for two consecutive sessions.
- Entry: next common IMOEX session close; five-session cooldown; H1–H5.
- Test target: raw daily IMOEX index close from the existing Global Macro source after documented OHLC/partial/weekend filters. This is a spot/index proxy, not MIX futures PnL.
- OOS: final 30% of common sessions; primary round-trip cost 20 bps; sensitivity 10/20/30/50 bps; moving-block bootstrap 10,000 reps, block 5; Holm FWER 5% over ten economic comparisons.
- Required files: `docs/futures_psycho/HFP005_BREADTH_RECOVERY_SPEC.md`, `docs/futures_psycho/HFP005_BREADTH_RECOVERY_REPORT.md`, runner `scripts/futures_psycho/experiments/04_run_hfp005_breadth_recovery.py`.
- Machine output remains local under gitignored `data/futures_psycho/`. No JSON/CSV upload.
- No signal or verdict exists until the owner runs the script and the report is reviewed. Even survival is transfer evidence only; actual MIX futures execution data and Portfolio Agent compatibility remain mandatory.


## H-FP-005 Breadth-confirmed recovery — owner-run result review (2026-12-23)

Owner-run report was pushed in commit `2bcd510d57ae1f0c872634d961422f56521f0f65`: `docs/futures_psycho/HFP005_BREADTH_RECOVERY_REPORT.md`, generated 2026-12-23 17:45:25 UTC.

**Final verdict: KILLED. NO SIGNAL / NO TRADES.** The frozen OOS economic gates failed at every horizon. Each horizon has 50 events. At 20 bps round-trip cost:

| Horizon | Gross mean | Net mean | Net one-sided L95 | Net Holm p | Excess vs unconditional IMOEX | Excess L95 | Excess Holm p |
|---:|---:|---:|---:|---:|---:|---:|---:|
| H1 | 0.0405% | -0.1595% | -0.4864% | 1.0000 | -0.1622% | -0.4863% | 1.0000 |
| H2 | 0.0267% | -0.1733% | -0.7023% | 1.0000 | -0.1749% | -0.7149% | 1.0000 |
| H3 | -0.0815% | -0.2815% | -0.8855% | 1.0000 | -0.2852% | -0.8745% | 1.0000 |
| H4 | 0.1509% | -0.0491% | -0.6154% | 1.0000 | -0.0574% | -0.6329% | 1.0000 |
| H5 | 0.1985% | -0.0015% | -0.6805% | 1.0000 | -0.0119% | -0.6707% | 1.0000 |

The gross H4/H5 means do not rescue the hypothesis: net estimates are non-positive and confidence bounds remain negative; excess versus unconditional IMOEX is negative throughout. Cost sensitivity also shows no robust positive edge: at 10 bps H4/H5 means are slightly positive, but the frozen primary cost is 20 bps and inferential gates fail. No post-result cost or horizon selection is permitted.

Data: PIT TOP50 panel, 199,255 rows / 206 tickers / 5,510 sessions; 3,285 valid breadth sessions; 172 trigger sessions overall; OOS sample 50 events per horizon. Target is filtered raw IMOEX close, not MIX futures PnL. Current as-of date 2026-12-22: breadth 0.86, threshold 0.6891, 50 valid names, 43 advancers / 7 decliners, two-session trigger false. Signal state `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`; execution blocked because actual MIX quote, spread, liquidity and margin were not verified.

Cumulative interpretation: H-FP-005 is a distinct breadth mechanism from the killed raw-return TOP3 momentum family in H-FP-001/H-FP-004, so this is not evidence that all market breadth concepts fail. It does establish that this exact PIT TOP50 breadth trigger, IMOEX proxy target, horizons and frozen costs did not demonstrate OOS economic value. Do not tune threshold, breadth definition, cooldown, horizons or costs to rescue this result. Any future breadth idea must be independently motivated, registered and tested on fresh/independent evidence. Prefer actual MIX futures validation for any surviving proxy mechanism.

Status: **KILLED / REVIEWED / CLOSED**. No approved trading hypothesis; no trade.

## H-FP-006 — Inventory Shock Continuation (2026-12-24)

- **Status:** OWNER_APPROVED / IMPLEMENTED / AWAITING_OWNER_RUN. Revised data design and full TEST + SIGNAL runner are committed. No research run has been executed by the assistant.
- **Claim:** an unusually large seasonal-adjusted draw in U.S. commercial crude inventories contains information about subsequent LONG returns in the existing Yahoo Brent continuous-futures proxy over H1–H5, incremental to the price move spanning the assumed publication window.
- **Owner-approved revision:** replace EIA API + WPSR vintage/archive parsing with one local CSV, `data/futures_psycho/us-crude-oil-stocks.csv`, and the existing Yahoo series. The earlier EIA smoke test is superseded and not required.
- **Inventory input:** CSV columns `date`, `crude_stocks_excl_spr`; owner reported 2,308 rows, 1982-08-20 through 2026-12-18. Expected Friday week-ending dates; weekly changes across gaps >10 days are excluded.
- **Target input:** existing raw Global Macro SQLite, `data/gm_dataset/global_macro.sqlite`, table `candles`, `instrument_id='BRENT_FUT_YAHOO'`, `timeframe='1d'`; instrument metadata must confirm Yahoo `BZ=F`. Only completed, valid OHLC rows are used, read-only.
- **Feature:** weekly stock change; seasonal median of changes over prior five calendar years within ±14 day-of-year, minimum 15 observations; residual divided by 1.4826 × MAD of prior 260 valid residuals, excluding current observation; LONG trigger Z ≤ -1.0.
- **Calendar timing:** assume Wednesday publication = week-ending Friday +5 calendar days; conservative entry at the close of the following Friday (+7 days), first Yahoo close on/after that date. No actual release-date parsing. Initial reaction is the Yahoo return from the last close before assumed Wednesday through conservative Friday entry.
- **Horizons / overlap:** H1–H5 are next 1–5 Yahoo daily closes after entry; five-observation cooldown avoids overlapping H5 cohorts.
- **Test:** chronological OOS final 30% of weekly inventory observations; 20 bps round-trip primary cost, 10/20/30/50 bps sensitivity; benchmark unconditional Yahoo LONG; incremental OOS regression of net event return on shock magnitude (-Z) and initial reaction.
- **Inference / gates:** 10,000 circular moving-block bootstrap replicates, block length five events; Holm FWER 5% over 15 comparisons. Minimum OOS events 30. SURVIVED requires at every H1–H5 positive net mean and lower 95% bound, positive excess vs unconditional LONG and lower bound, and positive incremental shock coefficient controlling initial reaction with lower bound >0; all Holm p ≤0.05. Otherwise KILLED or INSUFFICIENT.
- **Current signal:** same Z rule; no signal unless hypothesis SURVIVED, latest inventory input is ≤14 days old, Z ≤-1, and conservative Friday entry is the latest usable Yahoo close. Pending entries wait; expired entries are not chased.
- **Limitations:** inventory CSV is revised current history, not PIT vintages; calendar date is approximate; Yahoo BZ=F is a vendor continuous-futures proxy with unverified stitching/roll behavior and UTC date labels; no actual FORTS BR PnL. Any survivor still requires actual contract validation, current quote/spread/liquidity/margin and Portfolio Agent review.
- **Artifacts:** runner `scripts/futures_psycho/experiments/06_run_hfp006_inventory_shock.py`; frozen spec `docs/futures_psycho/HFP006_INVENTORY_SHOCK_SPEC.md`; owner-run report `docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md`; local machine JSON under ignored `data/futures_psycho/`. Never commit the CSV or machine output.


## H-FP-006 — owner-run result review and closure (2026-12-24)

Owner-run report pushed in commit `a6ff400ccbef7f52641747cc3e7072914e8dc030`, generated 2026-12-24 18:19:54 UTC: `docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md`.

**Final verdict: KILLED. NO SIGNAL / NO TRADES.** The frozen OOS sample contains 93 non-overlapping events at each horizon. At the primary 20 bps round-trip cost, all five net means are negative, all one-sided 95% lower bounds are negative, all Holm-adjusted p-values are 1.000, and excess versus unconditional Yahoo Brent LONG is negative at every horizon.

| Horizon | Gross mean | Net mean | Net L95 | Excess vs unconditional LONG | Excess L95 | Shock beta | Beta L95 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| H1 | -0.0310% | -0.2310% | -0.6512% | -0.2560% | -0.6767% | -0.007318 | -0.014434 |
| H2 | -0.4298% | -0.6298% | -1.3484% | -0.6813% | -1.3881% | -0.001580 | -0.010044 |
| H3 | -0.4291% | -0.6291% | -1.4234% | -0.7078% | -1.5124% | -0.000800 | -0.011162 |
| H4 | -0.6644% | -0.8644% | -1.8239% | -0.9675% | -1.9179% | +0.001772 | -0.008260 |
| H5 | -0.4477% | -0.6477% | -1.5587% | -0.7787% | -1.6897% | +0.000874 | -0.011103 |

The gross event mean is already negative at every horizon, before transaction costs. The unconditional Yahoo LONG benchmark is positive at all five horizons, so the tested shock events underperform both cash and the unconditional proxy baseline. H4/H5 have positive point estimates for the controlled shock slope, but their lower bounds remain negative and adjusted tests fail; this is not incremental evidence.

Coverage: inventory CSV 2,308 rows (1982-08-20 to 2026-12-18); Yahoo BZ=F usable daily history 4,762 rows (2007-07-30 to 2026-12-23); 286 trigger observations, 141 complete non-overlapping events, 93 OOS events per horizon. Current Z=+0.482, so the latest observation does not trigger. Signal state is `NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED`; execution is blocked because this is Yahoo continuous Brent proxy data, not verified FORTS BR futures PnL.

Implementation review: the committed runner matches the frozen feature, event, cost, OOS and decision rules. No blocking implementation defect was identified that would reverse the verdict. The bootstrap inference is circular block resampling of event observations; the OOS benchmark uses unconditional overlapping h-session Yahoo returns. Both are documented implementation choices, not grounds for post-result redesign. The main evidence limitations remain material: inventory history is revised rather than point-in-time vintage data; release timing is approximated by a fixed calendar; Yahoo continuous-contract stitching/rolls and UTC session alignment are not independently audited.

**Cumulative interpretation:** this kills the exact seasonal inventory-shock trigger on this Yahoo Brent proxy and frozen H1–H5 design. It does not prove that inventory information never matters, nor does it test actual FORTS BR. Do not tune the Z threshold, seasonality window, calendar offset, horizons, cooldown or cost assumptions to rescue this result. Any genuinely different inventory mechanism requires a separately motivated hypothesis, independent specification and fresh approval. Session closed; no replacement hypothesis or script is authorized by this result.


## H-FP-007 — Oil-FX Transmission (2026-12-25)

**Status: OWNER_APPROVED / IMPLEMENTED / AWAITING_OWNER_RUN. No result or signal exists yet.**

Owner approved the frozen hypothesis and TEST + SIGNAL design on 2026-12-25. The hypothesis tests whether the positive-quadrant interaction between five-observation Brent BZ=F proxy returns and CNY/RUB spot returns adds OOS predictive and economic value for subsequent IMOEX proxy returns, controlling for the separate oil, FX and recent IMOEX features.

Frozen runner and spec:
- Runner: `scripts/futures_psycho/experiments/07_run_hfp007_oil_fx_transmission.py`
- Spec: `docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_SPEC.md`
- Report destination: `docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_REPORT.md`
- Local machine output only: `data/futures_psycho/hfp007_oil_fx_transmission_results.json`

Inputs are existing raw Global Macro daily candles, read-only: Yahoo BZ=F continuous-futures proxy, MOEX CNYRUB_TOM spot FX and MOEX IMOEX index. The test does not use or reconstruct historical FORTS futures series. The proxy boundary is explicit and non-negotiable.

Frozen event trigger: positive five-observation raw returns and positive causal z-scores for both Brent and CNY/RUB. Frozen H1–H5 horizons, next IMOEX close entry, five-session cooldown, 70/30 chronological split, 20 bps primary cost, 10/20/30/50 bps sensitivity, 10,000 circular moving-block bootstrap reps with block length five, Holm FWER 5% across 15 tests, and all-horizon statistical/economic survival gates. No post-result tuning.

Pre-run implementation review identified and fixed:
1. Event and unconditional benchmark IMOEX returns must not cross a continuity-segment break.
2. Training purge must use actual IMOEX observation positions, not the shorter synchronized-feature row count.
3. Net event excess inference must bootstrap both event and unconditional benchmark samples, rather than treating the benchmark mean as known.
Fix commit: `391b027eef01bbb17243ff56d6dda42b0b86c721`.

The owner-run report is not yet in GitHub. Do not infer a verdict, signal or trade until the owner runs the script and pushes the human-readable report. Assistant must not run the research script. Any surviving proxy result remains non-executable pending actual FORTS contract validation and Portfolio Agent review.
