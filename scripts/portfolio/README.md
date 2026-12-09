# Portfolio review runner

One entry point for portfolio-level diagnostics. Does not refresh source datasets, execute trades, rerun the completed RS validation, or modify Ridge.

## Run

From repository root, using the project's Python environment:

```powershell
python scripts/portfolio/run.py
```

Reads:
- `data/processed/top50/top50_panel.parquet`
- `docs/tools/rs_ru_stocks/latest.md` (current quant nomination ranks; consumed as-is)
- adjusted SQLite history for trailing returns and 252-session historical risk diagnostics
- committed global macro/fundamental research documents for interpretive context

Writes:
- tracked report: `docs/portfolio/latest.md`
- local machine output: `data/output/portfolio_review/latest.json` (do not commit)

Dependencies: pandas, numpy, pyarrow (for Parquet), already used by the research pipeline.

## Quant and historical risk

The existing RS validation is completed upstream and is not recalculated by this runner. Current RS/Ridge ranks are used only to nominate candidates. The runner reports 252-session return, annualized volatility, downside deviation, maximum drawdown, correlation with SBER, and a pairwise correlation/annualized covariance matrix from adjusted closes. These are historical diagnostics, not forecasts or a complete portfolio stress model; current positions and futures are still required before sizing.

## Scope intentionally minimal

- Does not retrain or alter Ridge, its OOS folds, features or degradation monitor.
- Does not claim SBLB bond-return/curve data exists in the equity panel.
- Does not fabricate CoE or SBER fair value. SBER bridge is identified as the next required valuation calculation.
- Historical 5% / 5% / residual SBMM weights are shown only as the last reported initial loading reference, not as targets or sizing rules. The 5% heuristic is retired.
- No fixed percentage, equal-weight rule or rank-to-weight mapping is used. Position size must follow marginal expected return, portfolio covariance/stress, liquidity and margin constraints.
- No orders or allocation changes.


## Unified quantitative hypothesis sprint (1A + 1B + 2A)

Run all three user-approved working hypotheses in one invocation:

```powershell
python -m unittest scripts.portfolio.test_ridge_1a_unit scripts.portfolio.test_hypothesis_sprint_unit -v
python scripts/portfolio/run_hypothesis_sprint.py
```

The runner loads the PIT TOP50 panel, Stage 2 frozen RS 240/60 ranks, adjusted-price SQLite history and H5/H20 target outcomes once, then evaluates:

- **1A:** historical OOS Ridge H20 TOP10 agreement with RS 240/60 TOP10. Uses only `wf1`–`wf4`; verifies reconstructed Target B labels; partitions BOTH / RS-only / Ridge-only / neither; tests BOTH against both single-selector groups.
- **1B:** five-session RS rank displacement within current-rank bands TOP10 / 11–25 / 26–50. Positive displacement means improvement. H20 is primary, H5 secondary; TOP10 entry/exit/persistence are descriptive only.
- **2A:** equal-weight PIT TOP50 panel behavior after expanding-history bottom-decile 5- and 20-session selloffs. Membership is taken from the prior session; daily return requires at least 40 names and 80% coverage; 252 valid historical observations warm up the expanding threshold; 20-session cooldown identifies event episodes.

Inference preserves chronological session order. 1A uses fold-separated Newey–West and circular block bootstrap. 1B uses date-level paired contrasts, HAC and circular block bootstrap with chronological-period checks. 2A reports full daily conditional estimates with HAC/block bootstrap plus cooldown episode counts and period stability.

Output:
- Tracked report: `docs/portfolio_management/quant_hypothesis_sprint_2026-12-08.md`

The run excludes `final_lockbox`, does not retrain/refit Ridge, does not alter source Parquet/SQLite/model artifacts, and does not produce portfolio weights or trading instructions. Each hypothesis receives its own PASS / REJECT / INCONCLUSIVE / BLOCKED result; a result for one does not override another.


## T 1:10 split correction

MOEX's adjusted-dataset builder currently has no T split entry. The 1:10 split boundary is 2026-04-17 (last old-scale session: 2026-04-10; trading resumed in new scale on 2026-04-17). Use the guarded portfolio-scoped repair utility on the derived adjusted SQLite:

```powershell
python scripts/portfolio/repair_t_split_adjustment.py
python scripts/portfolio/repair_t_split_adjustment.py --apply
python scripts/dataset/05_build_top50_panel.py
python -m unittest scripts.portfolio.test_t_split_adjustment -v
```

The first command audits scale ratio and projected continuity without mutation. `--apply` creates a timestamped full SQLite backup, divides pre-effective adjusted OHLC/price fields by 10, multiplies adjusted volume by 10, records adjustment metadata, leaves raw fields and raw SQLite untouched, and checks continuity. If the postcondition fails, it restores the backup. The panel must then be rebuilt from corrected adjusted closes.

Important: the canonical dataset builder under `scripts/dataset` is intentionally not modified by this PM-scoped repair. Any subsequent full adjusted-dataset rebuild (including the standard fresh refresh) will recreate the uncorrected T history until this repair is reapplied before rebuilding the TOP50 panel. Do not treat the panel produced by the uncorrected refresh as split-corrected.
