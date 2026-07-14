from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DATA_FILES = {
    "sources": "sources.json",
    "trend_signals": "trend_signals.json",
    "trend_interpretations": "trend_interpretations.json",
    "user_psychology": "user_psychology.json",
    "personal_materials": "personal_materials.json",
    "viral_structures": "viral_structures.json",
    "topics": "topics.json",
    "scripts": "scripts.json",
    "content_performance": "content_performance.json",
    "intake_inbox": "intake_inbox.json",
    "content_calendar": "content_calendar.json",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def load_database(root: Path) -> dict[str, Any]:
    data_dir = root / "data"
    return {name: load_json(data_dir / filename) for name, filename in DATA_FILES.items()}


def index_by_id(items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in items}
