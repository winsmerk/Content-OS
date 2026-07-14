from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from clara_content_os.google_trends import ingest_google_trends


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Google Trends Trending Now into Clara Content OS.")
    parser.add_argument("--geo", default="US", help="Google Trends geo code, e.g. US, GB, SG, ID.")
    parser.add_argument("--hl", default="en-US", help="Google Trends UI language, e.g. en-US, zh-CN.")
    parser.add_argument("--limit", type=int, default=20, help="Maximum number of trends to ingest.")
    args = parser.parse_args()
    result = ingest_google_trends(ROOT, geo=args.geo, hl=args.hl, limit=args.limit)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
