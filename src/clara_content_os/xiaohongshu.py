from __future__ import annotations

import csv
import hashlib
import re
from datetime import date
from io import StringIO
from pathlib import Path
from typing import Any

from .storage import load_json, save_json

XHS_SOURCE_ID = "src_xiaohongshu_user_account"

ACCOUNT_DEFAULT = {
    "platform": "xiaohongshu",
    "account_name": "",
    "profile_url": "",
    "user_id": "",
    "notes": "",
    "connection_mode": "auto_import_folder",
    "import_directory": "~/Downloads",
    "import_patterns": "xhs*.csv,小红书*.csv,rednote*.csv",
    "imported_files": {},
    "status": "needs_user_export",
    "updated_at": "",
}

COLUMN_ALIASES = {
    "note_id": ["note_id", "笔记id", "笔记ID", "作品id", "作品ID", "id", "ID"],
    "title": ["title", "标题", "笔记标题", "作品标题"],
    "url": ["url", "链接", "笔记链接", "作品链接"],
    "published_at": ["published_at", "发布时间", "发布日期", "发布于", "date"],
    "content_pillar": ["content_pillar", "内容主线", "主线", "分类"],
    "views": ["views", "观看", "播放", "浏览", "阅读", "曝光", "展现", "播放量", "阅读量"],
    "likes": ["likes", "点赞", "点赞数"],
    "comments": ["comments", "评论", "评论数"],
    "shares": ["shares", "分享", "转发", "分享数", "转发数"],
    "saves": ["saves", "收藏", "收藏数"],
    "followers_gained": ["followers_gained", "涨粉", "新增粉丝"],
    "completion_rate": ["completion_rate", "完播率", "读完率", "完成率"],
    "search_traffic": ["search_traffic", "搜索流量", "搜索曝光", "搜索点击"],
    "business_leads": ["business_leads", "商业线索", "咨询", "私信咨询"],
    "comment_emotions": ["comment_emotions", "评论情绪", "用户情绪"],
    "review_notes": ["review_notes", "复盘备注", "备注"],
}


def account_path(root: Path) -> Path:
    return root / "profiles" / "xiaohongshu_account.json"


def load_xhs_account(root: Path) -> dict[str, Any]:
    path = account_path(root)
    if not path.exists():
        return dict(ACCOUNT_DEFAULT)
    return {**ACCOUNT_DEFAULT, **load_json(path)}


def save_xhs_account(root: Path, payload: dict[str, Any]) -> dict[str, Any]:
    account = {**ACCOUNT_DEFAULT, **payload}
    account["updated_at"] = date.today().isoformat()
    required = ["account_name", "profile_url"]
    has_required = all(account.get(field) for field in required)
    has_import_dir = bool(str(account.get("import_directory", "")).strip())
    account["connection_mode"] = "auto_import_folder" if has_import_dir else "manual_import"
    account["status"] = "ready_for_auto_import" if has_required and has_import_dir else "needs_user_export"
    save_json(account_path(root), account)
    ensure_xhs_source(root, account)
    return account


def ensure_xhs_source(root: Path, account: dict[str, Any] | None = None) -> None:
    account = account or load_xhs_account(root)
    path = root / "data" / "sources.json"
    sources = load_json(path)
    by_id = {item["id"]: item for item in sources}
    by_id[XHS_SOURCE_ID] = {
        "id": XHS_SOURCE_ID,
        "name": "小红书用户账号数据",
        "type": "owned_account_auto_import_export",
        "url": account.get("profile_url", "manual_import"),
        "region": "china",
        "language": "zh-CN",
        "focus_area": ["owned_content", "xiaohongshu", "performance", "comments"],
        "credibility": "user_provided_owned_data",
        "update_frequency": "folder_scan_or_manual",
        "auto_collect": True,
        "valid_topic_count": 0,
        "notes": "用户本人从小红书创作中心/账号后台导出或复制的数据。系统自动扫描本地导出文件夹；不抓取、不绕过登录、不保存账号密码。",
    }
    save_json(path, list(by_id.values()))


def _canonical_row(row: dict[str, str]) -> dict[str, str]:
    normalized_headers = {key.strip(): value.strip() for key, value in row.items() if key is not None}
    output: dict[str, str] = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized_headers:
                output[canonical] = normalized_headers[alias]
                break
        output.setdefault(canonical, "")
    return output


def _number(value: str | int | float | None) -> int:
    if value is None:
        return 0
    text = str(value).strip().replace(",", "")
    if not text:
        return 0
    multiplier = 1
    if text.lower().endswith("k"):
        multiplier = 1000
        text = text[:-1]
    elif text.lower().endswith("w") or text.endswith("万"):
        multiplier = 10000
        text = text[:-1]
    elif text.endswith("+"):
        text = text[:-1]
    match = re.search(r"\d+(?:\.\d+)?", text)
    if not match:
        return 0
    return int(float(match.group(0)) * multiplier)


def _rate(value: str | int | float | None) -> float:
    if value is None:
        return 0.0
    text = str(value).strip()
    if not text:
        return 0.0
    match = re.search(r"\d+(?:\.\d+)?", text)
    if not match:
        return 0.0
    number = float(match.group(0))
    return number / 100 if "%" in text else number


def _detect_table_dialect(table_text: str) -> csv.Dialect:
    sample = table_text[:4096]
    try:
        return csv.Sniffer().sniff(sample, delimiters=",\t;，")
    except csv.Error:
        class FallbackDialect(csv.excel):
            delimiter = "\t" if "\t" in sample else ","
        return FallbackDialect


def parse_xhs_table(table_text: str) -> list[dict[str, Any]]:
    cleaned = table_text.strip().lstrip("\ufeff")
    if not cleaned:
        return []
    reader = csv.DictReader(StringIO(cleaned), dialect=_detect_table_dialect(cleaned))
    notes = []
    for index, row in enumerate(reader, start=1):
        item = _canonical_row(row)
        note_id = item.get("note_id") or f"manual_{index:03d}"
        title = item.get("title") or f"未命名笔记 {index}"
        emotions = [part.strip() for part in re.split(r"[;,，、]\s*", item.get("comment_emotions", "")) if part.strip()]
        notes.append(
            {
                "note_id": note_id,
                "title": title,
                "url": item.get("url", ""),
                "published_at": item.get("published_at", ""),
                "content_pillar": item.get("content_pillar", "needs_classification"),
                "metrics": {
                    "views": _number(item.get("views")),
                    "likes": _number(item.get("likes")),
                    "comments": _number(item.get("comments")),
                    "shares": _number(item.get("shares")),
                    "saves": _number(item.get("saves")),
                    "followers_gained": _number(item.get("followers_gained")),
                    "completion_rate": _rate(item.get("completion_rate")),
                    "search_traffic": _number(item.get("search_traffic")),
                    "business_leads": _number(item.get("business_leads")),
                },
                "comment_emotions": emotions,
                "review_notes": item.get("review_notes", ""),
            }
        )
    return notes


def parse_xhs_csv(csv_text: str) -> list[dict[str, Any]]:
    return parse_xhs_table(csv_text)


def _performance_from_note(note: dict[str, Any]) -> dict[str, Any]:
    note_id = note.get("note_id") or "unknown"
    return {
        "id": f"perf_xhs_{re.sub(r'[^a-zA-Z0-9_]+', '_', str(note_id))}",
        "script_id": f"xhs_note_{note_id}",
        "platform": "xiaohongshu",
        "published_at": note.get("published_at", ""),
        "content_pillar": note.get("content_pillar", "needs_classification"),
        "topic": note.get("title", ""),
        "title_structure": "needs_analysis",
        "opening_type": "needs_analysis",
        "video_duration_seconds": 0,
        "metrics": note.get("metrics", {}),
        "qualitative_feedback": [],
        "comment_emotions": note.get("comment_emotions", []),
        "problem_diagnosis": {
            "topic": "needs_analysis",
            "title": "needs_analysis",
            "opening": "needs_analysis",
            "pace": "needs_analysis",
            "expression": "needs_analysis",
        },
        "high_quality_signals": {
            "trust": 0,
            "commercial_opportunity": note.get("metrics", {}).get("business_leads", 0),
            "interview_resources": 0,
            "startup_collaboration": 0,
        },
        "worth_sequel": False,
        "review_notes": note.get("review_notes", ""),
        "source_ids": [XHS_SOURCE_ID],
        "raw_url": note.get("url", ""),
    }


def import_xhs_notes(root: Path, csv_text: str) -> dict[str, Any]:
    ensure_xhs_source(root)
    notes = parse_xhs_table(csv_text)
    notes_path = root / "data" / "xiaohongshu_notes.json"
    existing_notes = load_json(notes_path) if notes_path.exists() else []
    notes_by_id = {item.get("note_id"): item for item in existing_notes}
    for note in notes:
        notes_by_id[note["note_id"]] = note
    save_json(notes_path, list(notes_by_id.values()))

    perf_path = root / "data" / "content_performance.json"
    performance = load_json(perf_path)
    perf_by_id = {item["id"]: item for item in performance}
    for note in notes:
        perf = _performance_from_note(note)
        perf_by_id[perf["id"]] = perf
    save_json(perf_path, list(perf_by_id.values()))

    return {
        "source_id": XHS_SOURCE_ID,
        "imported_count": len(notes),
        "note_ids": [note["note_id"] for note in notes],
    }


def import_xhs_table(root: Path, table_text: str) -> dict[str, Any]:
    return import_xhs_notes(root, table_text)



def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_csv_file(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def _patterns_from_account(account: dict[str, Any]) -> list[str]:
    raw = str(account.get("import_patterns") or "*.csv")
    patterns = [item.strip() for item in re.split(r"[,，]\s*", raw) if item.strip()]
    return patterns or ["*.csv"]


def find_xhs_export_files(directory: str | Path, patterns: list[str] | None = None) -> list[Path]:
    base = Path(directory).expanduser()
    if not base.exists() or not base.is_dir():
        return []
    patterns = patterns or ["*.csv"]
    files: dict[Path, None] = {}
    for pattern in patterns:
        for path in base.glob(pattern):
            if path.is_file() and path.suffix.lower() == ".csv":
                files[path.resolve()] = None
    return sorted(files.keys(), key=lambda item: item.stat().st_mtime, reverse=True)


def auto_import_xhs_exports(
    root: Path,
    directory: str | Path | None = None,
    patterns: list[str] | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Import new Xiaohongshu export CSV files from a local folder.

    This is a compliant automation path: the user exports or downloads their
    own account data, and Clara Content OS imports files from disk. It does not
    log in, scrape, bypass anti-bot checks, or store account credentials.
    """
    account = load_xhs_account(root)
    import_directory = str(directory or account.get("import_directory") or "~/Downloads")
    import_patterns = patterns or _patterns_from_account(account)
    imported_files = dict(account.get("imported_files") or {})

    files = find_xhs_export_files(import_directory, import_patterns)
    imported_results = []
    skipped_files = []
    failed_files = []

    for file_path in files:
        fingerprint = _file_sha256(file_path)
        file_key = str(file_path)
        if not force and imported_files.get(file_key) == fingerprint:
            skipped_files.append(file_key)
            continue
        try:
            result = import_xhs_notes(root, _read_csv_file(file_path))
        except Exception as exc:  # keep scan resilient across unrelated files
            failed_files.append({"path": file_key, "error": str(exc)})
            continue
        imported_files[file_key] = fingerprint
        imported_results.append({"path": file_key, **result})

    account["import_directory"] = import_directory
    account["import_patterns"] = ",".join(import_patterns)
    account["imported_files"] = imported_files
    account["connection_mode"] = "auto_import_folder"
    save_xhs_account(root, account)

    return {
        "source_id": XHS_SOURCE_ID,
        "directory": import_directory,
        "patterns": import_patterns,
        "scanned_count": len(files),
        "imported_file_count": len(imported_results),
        "skipped_file_count": len(skipped_files),
        "failed_file_count": len(failed_files),
        "imported_results": imported_results,
        "skipped_files": skipped_files,
        "failed_files": failed_files,
    }
