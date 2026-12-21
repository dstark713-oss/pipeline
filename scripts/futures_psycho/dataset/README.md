# Futures Psycho — spot-proxy dataset

## Build

Run from the repository root after pulling `main`:

```powershell
git pull origin main
python scripts/futures_psycho/dataset/01_build_spot_proxy_dataset.py
```

Optional explicit source/output paths:

```powershell
python scripts/futures_psycho/dataset/01_build_spot_proxy_dataset.py `
  --stock-db data/processed/moex_daily_adjusted.sqlite `
  --macro-db data/gm_dataset/global_macro_processed.sqlite `
  --output data/futures_psycho/spot_proxy_panel.parquet `
  --metadata data/futures_psycho/spot_proxy_panel_metadata.json
```

## Daily working refresh (separate from research)

Run from the repository root:

```powershell
git pull origin main
python scripts/futures_psycho/dataset/refresh_working_dataset.py
```

The refresh starts 7 calendar days before the oldest instrument's latest stored candle date (or from 1990-01-01 if the raw database is empty), then re-downloads all Global Macro instruments through today into `data/gm_dataset/global_macro.sqlite` using timestamp-keyed UPSERTs. This catches up gaps left by the historical cutoff and rechecks a recent overlap. It does not delete older SQL history. Yahoo daily requests use an exclusive `end` of tomorrow, which makes current-range yfinance requests bypass its completed-range cache; Yahoo may still omit a not-yet-published daily bar. MOEX ISS `candles` with `interval=24` are used for IMOEX, RGBI and CNYRUB_TOM. Today's rows are retained in raw SQL and marked partial by the downloader.

The working processor writes a separate `global_macro_working_processed.sqlite`, and the builder writes `spot_proxy_panel_working.parquet` plus matching metadata. Partial rows remain available in raw SQL but are excluded from processed return features until complete. The existing `spot_proxy_panel.parquet` and `spot_proxy_panel_metadata.json` are not touched by this command.

Use `--lookback-days 7` to set the overlap explicitly.

## Inputs and outputs

The builder opens the existing adjusted MOEX stock database and processed Global Macro database in read-only mode. It creates no SQL database and does not modify either input.

Output:
- `data/futures_psycho/spot_proxy_panel.parquet`
- `data/futures_psycho/spot_proxy_panel_metadata.json`

The panel is long-form, one observed close per instrument/date. It includes adjusted MOEX stocks and the ten tradable Global Macro series. Context markers and volume-only futures proxies are excluded.

## Construction rules

- MOEX stocks: TQBR/EQBR only; TQBR price priority with EQBR fallback; activity summed across boards; the existing TOP50 builder's exclusions and 2022 suspension interval are reused.
- Global Macro series: reuse the already processed observations, only `USABLE` rows, and preserve the stored continuity segments and working-Saturday/weekend policy.
- Returns: one-observation log/simple returns; MOEX stock returns require an observation on the immediately preceding approved-board market session.
- No forward-fill, interpolation, synthetic bars, or invented prices.
- Historical observed SECIDs are retained; no current TOP50 membership filter is applied.

## Interpretation boundary

This is a research proxy panel, not futures history and not executable futures PnL. Brent, Gold and Copper currently come from the existing vendor continuous-futures series, not verified spot prices. MOEX adjusted stock prices do not reinvest cash dividends. The later RS experiment must apply conservative cost/slippage assumptions and report proxy results as proxy results.

The builder does not establish which individual stocks have listed FORTS contracts. The research universe must be intersected with the separately verified FORTS underlying list before RS inference.
