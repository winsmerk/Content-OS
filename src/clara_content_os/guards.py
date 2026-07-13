from __future__ import annotations

from typing import Any


APPROVED_MATERIAL_STATUSES = {"approved", "user_confirmed"}
BLOCKING_TOPIC_FLAGS = {
    "requires_anxiety": "topic_requires_anxiety",
    "lacks_conflict_or_story": "topic_lacks_conflict_or_story",
}


def validate_required_references(content: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not content.get("source_ids"):
        errors.append("missing_source_ids")
    if not content.get("personal_material_ids"):
        errors.append("missing_personal_material_ids")
    if not content.get("content_pillar"):
        errors.append("missing_content_pillar")
    return errors


def validate_personal_materials(
    personal_material_ids: list[str],
    personal_materials: list[dict[str, Any]],
) -> list[str]:
    material_by_id = {item["id"]: item for item in personal_materials}
    errors: list[str] = []
    for material_id in personal_material_ids:
        material = material_by_id.get(material_id)
        if material is None:
            errors.append(f"unknown_personal_material:{material_id}")
            continue
        if material.get("verification_status") not in APPROVED_MATERIAL_STATUSES:
            errors.append(f"unverified_personal_material:{material_id}")
    return errors


def validate_topic_safety(topic: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for field, error in BLOCKING_TOPIC_FLAGS.items():
        if topic.get(field):
            errors.append(error)
    if topic.get("anxiety_risk") == "high":
        errors.append("topic_high_anxiety_risk")
    if topic.get("similarity_risk") == "high":
        errors.append("topic_high_similarity_risk")
    if topic.get("trust_risk") == "high":
        errors.append("topic_high_trust_risk")
    if int(topic.get("long_term_value", 0)) < 6:
        errors.append("topic_low_long_term_value")
    return errors


def can_generate_script(topic: dict[str, Any], personal_materials: list[dict[str, Any]]) -> tuple[bool, list[str]]:
    errors = []
    if topic.get("status") != "approved":
        errors.append("topic_not_approved")
    errors.extend(validate_required_references(topic))
    errors.extend(validate_personal_materials(topic.get("personal_material_ids", []), personal_materials))
    errors.extend(validate_topic_safety(topic))
    return (not errors, errors)


def propose_ip_rule_change(current_rule: str, proposed_rule: str, reason: str) -> dict[str, str]:
    return {
        "type": "ip_rule_change_proposal",
        "status": "needs_human_review",
        "current_rule": current_rule,
        "proposed_rule": proposed_rule,
        "reason": reason,
        "enforcement": "proposal_only_do_not_auto_apply",
    }
