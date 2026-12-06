from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DOWNLOAD_DIR = Path(__file__).resolve().parent


def main() -> int:
    os.chdir(PROJECT_ROOT)
    for path in (PROJECT_ROOT, DOWNLOAD_DIR):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))

    print("=" * 72)
    print("GLOBAL MACRO RESEARCH | INITIAL DAILY CANDLE DOWNLOAD")
    print("=" * 72)
    print(f"Project: {PROJECT_ROOT}")
    try:
        from downloader import main as download_main
        return download_main()
    except Exception as exc:
        print(f"ERROR: download failed: {exc}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
