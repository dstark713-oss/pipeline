# RS 240/60 + Ridge H20: current signal tool

## Purpose

Generate two independent point-in-time TOP10 lists for the latest available MOEX session:

- **RS 240/60** — the frozen relative-strength benchmark.
- **Ridge Target B / H20** — the currently supported statistical selector candidate.

The tool also checks whether each source can produce a valid current signal and reports historical out-of-sample (OOS) evidence separately. It is a research signal generator, not a portfolio allocator, order system, or trade recommendation.

## One-click launch

Open `scripts/tools/01_rs_ru_stocks/run.py` in the IDE and click **Run**. No command-line arguments are required. The launcher sets the repository root as the working directory.

The selected Python interpreter must have the project dependencies installed. The tool does not refresh source data; run the dataset refresh process first if the latest completed session is missing.

## Workflow

```mermaid
flowchart TD
    A["IDE: run.py"] --> B["orchestrator"]
    B --> C["Validate source dates and PIT panel"]
    C --> D["Read adjusted SQLite + PIT TOP50"]
    D --> E["Build approved feature matrix"]
    E --> F["Calculate frozen RS 240/60 ranks"]
    E --> G["Rebuild Target B / H20 labels"]
    G --> H["Keep only labels matured before signal date"]
    H --> I["Fit StandardScaler + Ridge(alpha=1000)"]
    I --> J["Score current complete-case PIT cohort"]
    F --> K["RS TOP10"]
    J --> L["Ridge TOP10"]
    K --> M["Source-specific health checks"]
    L --> M
    M --> N["Historical OOS monitor (separate status)"]
    N --> O["Human report: latest.md"]
    N --> P["Machine output: latest.json + history"]
```

### Execution sequence

1. Read the existing PIT TOP50 panel and adjusted SQLite database in read-only mode.
2. Require the latest PIT panel date to match the latest TQBR/EQBR adjusted database date. If the panel is stale, stop rather than publishing a signal on an outdated universe.
3. Rebuild the approved ten-feature matrix from current adjusted-price history.
4. Calculate frozen RS 240/60 using the existing Stage 4 feature definition.
5. Rebuild Target B / H20 labels from adjusted prices.
6. Refit StandardScaler + Ridge(alpha=1000) on complete-case labels whose H20 endpoint is strictly earlier than the current signal date.
7. Score the latest formation-date PIT TOP50 cohort and select the ten highest predictions.
8. Run source-specific checks and the historical OOS degradation monitor.
9. Write the human-readable report and machine-readable output.

## Health logic

Current signal health and historical OOS evidence are deliberately separate.

| Status | Meaning |
|---|---|
| `HEALTHY` | Current source data, model fit and cross-sectional signal checks passed. |
| `DEGRADED` | A current-data, coverage, training-size check or sufficiently recent OOS underperformance raises a warning. |
| `BLOCKED` | The source cannot provide a valid current signal. |

Historical OOS monitor:

| Status | Meaning |
|---|---|
| `HEALTHY` | Full paired OOS coverage across wf1–wf4 and final_lockbox is present; recent comparison does not trigger the frozen underperformance warning. |
| `DEGRADED` | Complete paired OOS coverage shows Ridge no better than RS in both trailing 63- and 126-date windows. |
| `STALE` | Complete OOS history exists, but its latest paired date is more than 365 calendar days old. |
| `INCOMPLETE` | One or more required OOS folds are absent, or fewer than 63 paired dates are available. This is not a complete historical evidence package. |
| `UNAVAILABLE` | No valid paired comparison, invalid schema, duplicate model keys or overlapping fold dates. |

The historical monitor uses all five Stage 3 evaluation folds: wf1–wf4 plus final_lockbox. The lockbox is included to complete historical coverage, **not** to claim untouched independent confirmation: its period was already inspected in the Stage 3 baseline review. It must remain labelled as previously inspected in reports and downstream portfolio reasoning.

The monitor pairs Ridge Target B / H20 / combined_all with frozen RS 240/60 by both fold and formation date. It reports paired date counts per fold and trailing 63/126/252-date windows. A missing fold is explicitly marked INCOMPLETE; the tool must not silently report the remaining four folds as full OOS.

RS and Ridge current-signal statuses remain independent of historical evidence freshness. However, the machine output exposes `ridge.research_evidence_status`; Portfolio Agent must not award full research-evidence credit unless this field is `COMPLETE`. Current signal health `HEALTHY` does not override incomplete historical OOS evidence.

Current guardrails:
- Feature-complete coverage below 80% of the current PIT cohort.
- Ridge training sample below 1,000 rows (hard fitting minimum: 100).
- Effectively zero cross-sectional Ridge prediction dispersion blocks the Ridge source.
- Recent OOS underperformance degrades Ridge only when mean Ridge lift is no better than RS in both trailing 63- and 126-date windows, with at least 63 paired observations.
- Stale or incomplete historical OOS evidence is displayed separately from current signal health and must not be represented as full research validation.

## What the research currently supports

### Statistical selector evidence

Level 1 Stage 5 compared Target B + Ridge against frozen RS 240/60 on 1,904 paired OOS formation dates, using wf1–wf4. The previously inspected final_lockbox is not included in the confirmatory Stage 5 inference family.

| Metric | Target B + Ridge, H20 |
|---|---:|
| Mean paired Top-10-lift advantage vs RS | +0.016532 |
| HAC(299) 95% CI | [+0.007933, +0.025130] |
| Raw p-value | 0.000167706 |
| Holm-adjusted p-value across 18 selector comparisons | 0.00301871 |
| Positive chronological folds | 4/4 |
| Leave-one-fold-out estimates | All positive |

This is a statistically supported improvement in cross-sectional ranking on the tested sample. The lift is measured on the target's 0–1 cross-sectional rank scale. It is **not** a return percentage, absolute-return forecast, or proof of a profitable strategy.

H60 had a positive point estimate (+0.016653) and positive HAC lower bound, but did not survive the 18-test Holm correction (adjusted p=0.500416). No feature family passed the separate 72-test corrected incremental-contribution gate.

Source: `docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md`.

### Direct portfolio risk test

A separate historical portfolio-path test used only OOS predictions from wf1–wf4, with 1,904 signal dates from 2016-01-13 to 2024-10-10. It selected Ridge TOP10 at the close and executed at the next source-session adjusted open, using 20 overlapping buy-and-hold vintages. The final lockbox was excluded.

At 10 bps per side:

| Strategy | CAGR | Annualized vol | Sharpe (rf=0) | Max drawdown |
|---|---:|---:|---:|---:|
| Ridge TOP10 | 17.59% | 17.37% | 1.0203 | -31.61% |
| Frozen RS TOP10 | 15.76% | 19.68% | 0.8426 | -35.31% |
| Equal-weight PIT TOP50 | 7.12% | 14.88% | 0.5371 | -31.83% |

Ridge's gross CAGR was 18.43%; at 50 bps per side it was 14.31%. At 10 bps, the worst session was approximately -8.24%, the worst 20-session return -27.71%, and the worst 60-session return -28.30%.

The test suggests a better historical return/risk path than the matched RS TOP10 under the specified mechanics, but the drawdown remains severe. It is not a live-trading recommendation or independent untouched confirmation. Adjusted prices do not reinvest cash dividends; market impact, taxes, capacity and cash yield are not modeled. Intraday drawdowns are not measured.

Source: `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md` and frozen mechanics in `docs/research/models/RIDGE_H20_PORTFOLIO_TEST_DESIGN_01.md`.

### Important distinction

The statistical selector result and portfolio test answer different questions:

- Stage 5 asks whether Ridge ranks the selected names better than frozen RS on a paired OOS sample.
- The portfolio test asks what a specific execution and overlapping-vintage rule would have done historically, including modeled transaction-cost sensitivities and portfolio risk.

Neither result implies that the current daily TOP10 list should be bought automatically.

## Outputs

- Human-readable report: `docs/tools/rs_ru_stocks/latest.md` (overwritten on each successful run).
- Latest machine-readable package: `data/output/rs_ru_stocks/latest.json`.
- Run history: `data/output/rs_ru_stocks/history/`.

Generated JSON and history remain local and must not be committed. The Markdown report is deliberately written under `docs/tools/rs_ru_stocks/` so it can be inspected and committed when desired.

## Implementation and verification

- Launcher/orchestrator: `scripts/tools/01_rs_ru_stocks/run.py`, `orchestrator.py`.
- Signal construction: `signals.py`.
- Health and OOS monitoring: `degradation.py`.
- Focused tests: `scripts/tools/01_rs_ru_stocks/tests/test_core.py`.

Regression tests cover all-five-fold pairing, explicit detection of a missing lockbox, stale evidence, and recent OOS underperformance. They must be executed in the user's data environment before runtime verification is claimed.

## Important limits

- Ridge is refit on each run. Its model version fingerprints the actual training feature/label values, signal date and frozen configuration; no binary artifact is persisted.
- A training row is eligible only when its forward H20 endpoint is strictly earlier than the current signal date.
- RS and Ridge use the same complete-case candidate cohort so the lists are directly comparable.
- Adjusted prices do not include reinvested cash dividends.
- A successful run confirms data and signal construction, not profitability or suitability for a live portfolio.
- The tool does not refresh source data, set portfolio weights, submit orders or determine position sizing.
