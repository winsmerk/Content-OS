from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from .storage import load_database, save_json
from .workflows import (
    generate_daily_trend_brief,
    generate_script_pack,
    generate_weekly_review,
    generate_weekly_topic_meeting_pack,
)


def run_daily_trend_brief(root: Path, today: date | None = None) -> dict[str, Any]:
    database = load_database(root)
    output = generate_daily_trend_brief(database, today)
    save_json(root / "examples" / "daily_trend_brief.output.json", output)
    return output


def run_weekly_topic_meeting_pack(root: Path, week_of: str) -> dict[str, Any]:
    database = load_database(root)
    output = generate_weekly_topic_meeting_pack(database, week_of)
    save_json(root / "examples" / "weekly_topic_meeting_pack.output.json", output)
    return output


def run_script_pack_for_approved_topics(root: Path) -> list[dict[str, Any]]:
    database = load_database(root)
    outputs = [
        generate_script_pack(topic, database)
        for topic in database["topics"]
        if topic.get("status") == "approved"
    ]
    save_json(root / "examples" / "script_packs.output.json", outputs)
    return outputs


def run_weekly_performance_review(root: Path, week_of: str) -> dict[str, Any]:
    database = load_database(root)
    output = generate_weekly_review(database, week_of)
    save_json(root / "examples" / "weekly_performance_review.output.json", output)
    return output


def main() -> None:
    root = Path.cwd()
    week_of = f"{date.today().isocalendar().year}-W{date.today().isocalendar().week:02d}"
    run_daily_trend_brief(root, date.today())
    run_weekly_topic_meeting_pack(root, week_of)
    run_script_pack_for_approved_topics(root)
    run_weekly_performance_review(root, week_of)


if __name__ == "__main__":
    main()
