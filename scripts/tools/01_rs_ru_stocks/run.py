from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
TOOL_DIR = Path(__file__).resolve().parent


def main() -> int:
    os.chdir(PROJECT_ROOT)
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    if str(TOOL_DIR) not in sys.path:
        sys.path.insert(0, str(TOOL_DIR))

    print("=" * 68)
    print("RS 240/60 + RIDGE H20 | ONE-CLICK RUN")
    print("=" * 68)
    print(f"Project: {PROJECT_ROOT}")
    try:
        from orchestrator import main as run_orchestrator
        return run_orchestrator()
    except Exception as exc:
        print(f"\nERROR: signal generation failed: {exc}", file=sys.stderr)
        traceback.print_exc()
        print(
            "\nNo fresh report was published. Resolve the error or refresh the source dataset, "
            "then run this file again.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
