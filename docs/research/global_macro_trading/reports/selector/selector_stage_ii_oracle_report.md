# Selector Stage II — Oracle report

This file is the **human-readable report** and belongs in `docs/research/global_macro_trading/reports/selector/`.

Machine-readable experiment artifacts remain under `data/gm_dataset/selector_oracle/`:
- row-level panel and CSV diagnostics;
- JSON run manifest;
- any other machine-consumable outputs.

The report generator writes this Markdown file directly to this path. It must never write a human-readable report into `data/`.

The first-pass Oracle comparison is superseded because it compared scores with different available cross-sections. Rebuild the corrected matched-sample diagnostics from the existing row-level panel:

```bash
python -m scripts.global_macro_research.selector.oracle --rebuild-matched --elapsed-seconds 1486.57 --panel-rows 458456
```

The command reads and rewrites machine-readable outputs in `data/gm_dataset/selector_oracle/`, then writes the human-readable report here in `docs/`. It does not rerun raw-data preparation or the full Oracle.
