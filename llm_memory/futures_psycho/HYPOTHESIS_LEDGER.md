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
