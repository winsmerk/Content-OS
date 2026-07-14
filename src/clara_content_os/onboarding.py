from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from .storage import load_json, save_json


DEFAULT_PROFILE = {
    "app_user_id": "local_user",
    "display_name": "",
    "ip_name": "Clara",
    "one_sentence_positioning": "",
    "i_am": "",
    "i_am_not": "",
    "target_audience": "",
    "content_pillars": [],
    "forbidden_expressions": [],
    "status": "needs_clara_input",
    "updated_at": "",
}


def profile_path(root: Path) -> Path:
    return root / "profiles" / "user_profile.json"


def load_user_profile(root: Path) -> dict[str, Any]:
    path = profile_path(root)
    if not path.exists():
        return dict(DEFAULT_PROFILE)
    profile = load_json(path)
    return {**DEFAULT_PROFILE, **profile}


def save_user_profile(root: Path, profile: dict[str, Any]) -> dict[str, Any]:
    payload = {**DEFAULT_PROFILE, **profile}
    payload["updated_at"] = date.today().isoformat()
    payload["status"] = infer_profile_status(payload)
    save_json(profile_path(root), payload)
    return payload


def infer_profile_status(profile: dict[str, Any]) -> str:
    required = [
        "display_name",
        "ip_name",
        "one_sentence_positioning",
        "i_am",
        "i_am_not",
        "target_audience",
    ]
    if all(str(profile.get(field, "")).strip() for field in required):
        return "ready_for_materials"
    return "needs_clara_input"


def completion_report(root: Path) -> dict[str, Any]:
    profile = load_user_profile(root)
    personal_materials_path = root / "data" / "personal_materials.json"
    personal_materials = load_json(personal_materials_path) if personal_materials_path.exists() else []
    approved_materials = [
        item
        for item in personal_materials
        if item.get("verification_status") in {"approved", "user_confirmed"}
    ]
    fields = {
        "profile_required_fields": profile["status"] == "ready_for_materials",
        "approved_personal_materials": len(approved_materials),
        "has_enough_minimum_materials": len(approved_materials) >= 5,
    }
    missing = []
    if not fields["profile_required_fields"]:
        missing.append("请先补齐个人定位、我是谁、我不是谁、目标用户。")
    if not fields["has_enough_minimum_materials"]:
        missing.append("请至少补充 5 条 approved 或 user_confirmed 的真实个人素材。")
    return {
        "profile_status": profile["status"],
        "approved_personal_material_count": len(approved_materials),
        "checks": fields,
        "missing": missing,
    }


def add_personal_material(root: Path, material: dict[str, Any]) -> dict[str, Any]:
    path = root / "data" / "personal_materials.json"
    items = load_json(path) if path.exists() else []
    next_id = material.get("id") or f"pm_user_{len(items) + 1:03d}"
    payload = {
        "id": next_id,
        "type": material.get("type", "experience"),
        "title": material.get("title", ""),
        "details": material.get("details", ""),
        "content_pillars": material.get("content_pillars", []),
        "material_forms": material.get("material_forms", []),
        "tags": material.get("tags", []),
        "verification_status": material.get("verification_status", "needs_clara_input"),
        "usable_boundaries": material.get("usable_boundaries", ""),
        "public_data": material.get("public_data", []),
        "private_or_forbidden_data": material.get("private_or_forbidden_data", []),
        "source_note": material.get("source_note", "Desktop App input"),
    }
    items.append(payload)
    save_json(path, items)
    return payload
