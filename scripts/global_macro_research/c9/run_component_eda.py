from __future__ import annotations

import argparse
from pathlib import Path

from .component_eda import analyze_components, load_component_database, render_report, write_diagnostics
from .config import ROOT

DEFAULT_COMPONENTS_DB = ROOT / "data" / "gm_dataset" / "c9" / "components" / "c9_components.sqlite"
DEFAULT_EDA_DB = ROOT / "data" / "gm_dataset" / "c9" / "component_eda" / "c9_component_eda.sqlite"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "c9" / "component_eda_report.md"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run descriptive C9.2 component EDA.")
    parser.add_argument("--components-db", type=Path, default=DEFAULT_COMPONENTS_DB)
    parser.add_argument("--output-db", type=Path, default=DEFAULT_EDA_DB)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    metadata, components = load_component_database(args.components_db)
    diagnostics = analyze_components(components)
    report = render_report(metadata, diagnostics)
    write_diagnostics(args.output_db, metadata, diagnostics)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print({
        "source_input_fingerprint": metadata.get("input_fingerprint"),
        "rows": int(len(components)),
        "successful_rows": int(components["status"].eq("OK").sum()),
        "diagnostic_tables": {k: int(len(v)) for k, v in diagnostics.items()},
        "output_db": str(args.output_db),
        "report": str(args.report),
    })


if __name__ == "__main__":
    main()
