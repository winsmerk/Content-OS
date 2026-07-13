from __future__ import annotations

from typing import Any


WEIGHTS = {
    "trend_evidence": 15,
    "user_psychology": 20,
    "positioning_fit": 20,
    "personal_material_support": 20,
    "long_term_value": 10,
    "viral_structure_fit": 10,
    "execution_feasibility": 5,
}

REJECTION_RULES = {
    "no_real_clara_experience": "Clara没有真实经验，只能空谈。",
    "only_hotness_no_long_term": "只有热点，没有长期价值。",
    "anxiety_required": "需要制造女性焦虑才能成立。",
    "off_ip_pillar": "与IP主线没有关系。",
    "copycat_expression": "和同类博主表达高度相似。",
    "no_conflict_or_story": "只有正确观点，没有冲突或故事。",
    "trust_damage_risk": "为了流量破坏可信度。",
}


def _bounded(value: int | float, maximum: int) -> int:
    return max(0, min(int(value), maximum))


def score_topic(
    inputs: dict[str, int | float],
    rejection_flags: list[str] | None = None,
) -> dict[str, Any]:
    """Score a topic on the Clara Content OS 100-point model."""
    breakdown = {
        name: _bounded(inputs.get(name, 0), maximum)
        for name, maximum in WEIGHTS.items()
    }
    total = sum(breakdown.values())
    active_rejections = [flag for flag in (rejection_flags or []) if flag in REJECTION_RULES]
    recommendation = (
        not active_rejections
        and total >= 78
        and breakdown["positioning_fit"] >= 16
        and breakdown["user_psychology"] >= 12
        and breakdown["personal_material_support"] >= 12
        and breakdown["long_term_value"] >= 6
    )
    return {
        "total": total,
        "breakdown": breakdown,
        "recommendation": "recommend" if recommendation else ("reject" if active_rejections else "hold"),
        "rejection_flags": active_rejections,
        "rejection_reasons": [REJECTION_RULES[flag] for flag in active_rejections],
        "thresholds": {
            "total_minimum": 78,
            "positioning_fit_minimum": 16,
            "user_psychology_minimum": 12,
            "personal_material_support_minimum": 12,
            "long_term_value_minimum": 6,
        },
    }


def infer_topic_score(
    topic: dict[str, Any],
    trend_signals: list[dict[str, Any]],
    psychology_signals: list[dict[str, Any]],
    personal_materials: list[dict[str, Any]],
    viral_structures: list[dict[str, Any]],
) -> dict[str, Any]:
    """Infer a conservative score from linked records."""
    linked_trends = [item for item in trend_signals if item["id"] in topic.get("trend_signal_ids", [])]
    linked_psychology = [
        item for item in psychology_signals if item["id"] in topic.get("psychology_signal_ids", [])
    ]
    linked_materials = [
        item for item in personal_materials if item["id"] in topic.get("personal_material_ids", [])
    ]
    linked_structures = [
        item for item in viral_structures if item["id"] in topic.get("viral_structure_ids", [])
    ]

    approved_materials = [
        item
        for item in linked_materials
        if item.get("verification_status") in {"approved", "user_confirmed"}
    ]

    long_term_value = int(topic.get("long_term_value", 5))
    positioning_fit = int(topic.get("positioning_fit", 12))
    rejection_flags: list[str] = []
    if not approved_materials:
        rejection_flags.append("no_real_clara_experience")
    if long_term_value < 6:
        rejection_flags.append("only_hotness_no_long_term")
    if topic.get("requires_anxiety") or topic.get("anxiety_risk") == "high":
        rejection_flags.append("anxiety_required")
    if not topic.get("content_pillar") or positioning_fit < 12:
        rejection_flags.append("off_ip_pillar")
    if topic.get("similarity_risk") == "high":
        rejection_flags.append("copycat_expression")
    if topic.get("lacks_conflict_or_story"):
        rejection_flags.append("no_conflict_or_story")
    if topic.get("trust_risk") == "high":
        rejection_flags.append("trust_damage_risk")

    inputs = {
        "trend_evidence": min(15, sum(int(item.get("heat_level", 0)) * 3 for item in linked_trends)),
        "user_psychology": 20 if linked_psychology else int(topic.get("user_psychology", 0)),
        "positioning_fit": positioning_fit,
        "personal_material_support": 20 if approved_materials else 0,
        "long_term_value": long_term_value,
        "viral_structure_fit": 10 if linked_structures else 0,
        "execution_feasibility": int(topic.get("execution_feasibility", 3)),
    }
    result = score_topic(inputs, rejection_flags)
    missing = []
    if not topic.get("source_ids"):
        missing.append("source_ids")
    if not approved_materials:
        missing.append("approved_personal_material")
    if not topic.get("content_pillar"):
        missing.append("content_pillar")
    if missing:
        result["recommendation"] = "reject" if result["rejection_flags"] else "hold"
        result["missing"] = missing
    return result
