import unittest
from datetime import date

from src.clara_content_os.guards import can_generate_script, propose_ip_rule_change
from src.clara_content_os.scoring import score_topic
from src.clara_content_os.workflows import (
    generate_daily_trend_brief,
    generate_script_pack,
    generate_weekly_topic_meeting_pack,
)


DATABASE = {
    "sources": [
        {"id": "src_1", "name": "Source 1"},
    ],
    "trend_signals": [
        {
            "id": "trend_1",
            "title": "AI 工作流趋势",
            "summary": "AI 使用从工具展示走向工作流。",
            "source_ids": ["src_1"],
            "regions": ["global"],
            "evidence": ["example"],
            "heat_level": 5,
            "lifecycle": "long_term_trend",
        }
    ],
    "trend_interpretations": [
        {
            "id": "interpretation_1",
            "trend_signal_id": "trend_1",
            "china_young_women_relevance": "想变强但不想被工具焦虑绑架。",
            "clara_expression_qualification": "approved",
        }
    ],
    "user_psychology": [
        {
            "id": "psy_1",
            "motif": "怕落后，但又不想卷",
            "signal": "想变强但不想被绑架",
            "source_ids": ["src_1"],
        }
    ],
    "personal_materials": [
        {
            "id": "pm_approved",
            "verification_status": "approved",
            "title": "已确认素材",
        },
        {
            "id": "pm_placeholder",
            "verification_status": "needs_clara_input",
            "title": "待补充素材",
        },
    ],
    "viral_structures": [
        {"id": "viral_1", "name": "反常识开场", "source_ids": ["src_1"]},
    ],
    "topics": [
        {
            "id": "topic_approved",
            "title": "为什么普通人需要自己的 AI 工作流？",
            "angle": "定位到可持续成长。",
            "content_pillar": "new_life_solutions",
            "trend_signal_ids": ["trend_1"],
            "psychology_signal_ids": ["psy_1"],
            "personal_material_ids": ["pm_approved"],
            "viral_structure_ids": ["viral_1"],
            "source_ids": ["src_1"],
            "positioning_fit": 18,
            "long_term_value": 8,
            "execution_feasibility": 5,
            "anxiety_risk": "low",
            "similarity_risk": "low",
            "trust_risk": "low",
            "status": "approved",
        },
        {
            "id": "topic_blocked",
            "title": "缺少真实 Clara 素材的热点",
            "angle": "只有热度，没有个人素材。",
            "content_pillar": "new_life_solutions",
            "trend_signal_ids": ["trend_1"],
            "psychology_signal_ids": ["psy_1"],
            "personal_material_ids": ["pm_placeholder"],
            "viral_structure_ids": ["viral_1"],
            "source_ids": ["src_1"],
            "positioning_fit": 18,
            "long_term_value": 8,
            "execution_feasibility": 5,
            "anxiety_risk": "low",
            "similarity_risk": "low",
            "trust_risk": "low",
            "status": "approved",
        },
    ],
    "scripts": [],
    "content_performance": [],
}


class ScoringTests(unittest.TestCase):
    def test_topic_score_requires_positioning_fit(self):
        result = score_topic(
            {
                "trend_evidence": 15,
                "user_psychology": 20,
                "positioning_fit": 10,
                "personal_material_support": 20,
                "long_term_value": 8,
                "viral_structure_fit": 10,
                "execution_feasibility": 5,
            }
        )
        self.assertEqual(result["total"], 88)
        self.assertEqual(result["recommendation"], "hold")

    def test_topic_score_can_recommend_when_thresholds_pass(self):
        result = score_topic(
            {
                "trend_evidence": 15,
                "user_psychology": 20,
                "positioning_fit": 18,
                "personal_material_support": 18,
                "long_term_value": 8,
                "viral_structure_fit": 10,
                "execution_feasibility": 5,
            }
        )
        self.assertEqual(result["recommendation"], "recommend")

    def test_topic_score_rejects_anxiety_dependency(self):
        result = score_topic(
            {
                "trend_evidence": 15,
                "user_psychology": 20,
                "positioning_fit": 18,
                "personal_material_support": 18,
                "long_term_value": 8,
                "viral_structure_fit": 10,
                "execution_feasibility": 5,
            },
            rejection_flags=["anxiety_required"],
        )
        self.assertEqual(result["recommendation"], "reject")


class GuardTests(unittest.TestCase):
    def test_script_generation_requires_approved_topic_and_material(self):
        allowed, errors = can_generate_script(DATABASE["topics"][1], DATABASE["personal_materials"])
        self.assertFalse(allowed)
        self.assertIn("unverified_personal_material:pm_placeholder", errors)

    def test_ip_rule_change_is_proposal_only(self):
        proposal = propose_ip_rule_change("old", "new", "because")
        self.assertEqual(proposal["status"], "needs_human_review")
        self.assertEqual(proposal["enforcement"], "proposal_only_do_not_auto_apply")


class WorkflowTests(unittest.TestCase):
    def test_daily_brief_includes_sources_and_interpretation(self):
        brief = generate_daily_trend_brief(DATABASE, today=date(2026, 7, 13))
        self.assertEqual(brief["global_changes"][0]["citations"]["source_ids"], ["src_1"])
        self.assertIn("想变强", brief["markdown"])

    def test_topic_pack_has_funnel_and_cites_materials(self):
        pack = generate_weekly_topic_meeting_pack(DATABASE, week_of="2026-W29")
        approved = pack["topics"][0]
        self.assertEqual(approved["citations"]["personal_material_ids"], ["pm_approved"])
        self.assertIn("shoot_now_topics", pack["funnel"])

    def test_script_pack_blocks_unverified_personal_material(self):
        script = generate_script_pack(DATABASE["topics"][1], DATABASE)
        self.assertEqual(script["status"], "blocked")
        self.assertIn("unverified_personal_material:pm_placeholder", script["errors"])

    def test_script_pack_for_approved_topic_has_full_production_assets(self):
        script = generate_script_pack(DATABASE["topics"][0], DATABASE)
        self.assertEqual(script["status"], "ready_for_draft")
        self.assertEqual(script["citations"]["source_ids"], ["src_1"])
        self.assertEqual(script["citations"]["personal_material_ids"], ["pm_approved"])
        self.assertIn("traffic_angle", script["angles"])
        self.assertEqual(len(script["production_assets"]["title_options"]), 5)
        self.assertEqual(len(script["production_assets"]["sequels"]), 3)


if __name__ == "__main__":
    unittest.main()
