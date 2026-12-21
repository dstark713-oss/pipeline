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
