import tempfile
import unittest
from pathlib import Path

from src.clara_content_os.onboarding import (
    add_personal_material,
    completion_report,
    load_user_profile,
    save_user_profile,
)
from src.clara_content_os.storage import save_json


class OnboardingTests(unittest.TestCase):
    def test_profile_status_moves_to_ready_when_required_fields_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profiles").mkdir()
            (root / "data").mkdir()
            save_json(root / "data" / "personal_materials.json", [])
            profile = save_user_profile(
                root,
                {
                    "display_name": "Clara",
                    "ip_name": "大鹅 Clara",
                    "one_sentence_positioning": "定位",
                    "i_am": "我是",
                    "i_am_not": "我不是",
                    "target_audience": "目标用户",
                },
            )
            self.assertEqual(profile["status"], "ready_for_materials")
            loaded = load_user_profile(root)
            self.assertEqual(loaded["display_name"], "Clara")

    def test_completion_report_requires_approved_materials(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profiles").mkdir()
            (root / "data").mkdir()
            save_json(root / "data" / "personal_materials.json", [])
            save_user_profile(
                root,
                {
                    "display_name": "Clara",
                    "ip_name": "大鹅 Clara",
                    "one_sentence_positioning": "定位",
                    "i_am": "我是",
                    "i_am_not": "我不是",
                    "target_audience": "目标用户",
                },
            )
            report = completion_report(root)
            self.assertFalse(report["checks"]["has_enough_minimum_materials"])
            for idx in range(5):
                add_personal_material(
                    root,
                    {
                        "title": f"素材{idx}",
                        "details": "真实内容",
                        "verification_status": "approved",
                    },
                )
            report = completion_report(root)
            self.assertTrue(report["checks"]["has_enough_minimum_materials"])


if __name__ == "__main__":
    unittest.main()
