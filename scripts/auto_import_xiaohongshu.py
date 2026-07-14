from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from clara_content_os.xiaohongshu import auto_import_xhs_exports


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto-import Xiaohongshu owned account export CSV files.")
    parser.add_argument("--directory", default=None, help="Folder containing exported CSV files. Defaults to account config.")
    parser.add_argument("--patterns", default=None, help="Comma-separated glob patterns, e.g. 'xhs*.csv,小红书*.csv'.")
    parser.add_argument("--force", action="store_true", help="Re-import files even if their fingerprint was already imported.")
    args = parser.parse_args()
    patterns = [item.strip() for item in args.patterns.split(",") if item.strip()] if args.patterns else None
    result = auto_import_xhs_exports(ROOT, directory=args.directory, patterns=patterns, force=args.force)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
