import tempfile
import unittest
from pathlib import Path

from src.clara_content_os.storage import save_json, load_json
from src.clara_content_os.xiaohongshu import auto_import_xhs_exports, import_xhs_table, import_xhs_notes, parse_xhs_csv, parse_xhs_table, save_xhs_account


class XiaohongshuTests(unittest.TestCase):
    def test_parse_xhs_csv_with_chinese_headers(self):
        csv_text = "笔记ID,标题,发布时间,阅读量,点赞,收藏,评论,分享,评论情绪\n001,测试笔记,2026-07-13,1.2万,300,80,12,5,共鸣、提问\n"
        notes = parse_xhs_csv(csv_text)
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["note_id"], "001")
        self.assertEqual(notes[0]["metrics"]["views"], 12000)
        self.assertEqual(notes[0]["metrics"]["likes"], 300)
        self.assertIn("共鸣", notes[0]["comment_emotions"])

    def test_import_xhs_notes_updates_performance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profiles").mkdir()
            (root / "data").mkdir()
            save_json(root / "data" / "sources.json", [])
            save_json(root / "data" / "content_performance.json", [])
            save_xhs_account(root, {"account_name": "Clara", "profile_url": "https://www.xiaohongshu.com/user/profile/test"})
            result = import_xhs_notes(
                root,
                "note_id,title,published_at,views,likes,saves,comments,shares\n001,Test Note,2026-07-13,1000,20,10,3,2\n",
            )
            self.assertEqual(result["imported_count"], 1)
            performance = load_json(root / "data" / "content_performance.json")
            self.assertEqual(performance[0]["platform"], "xiaohongshu")
            self.assertEqual(performance[0]["metrics"]["views"], 1000)
            sources = load_json(root / "data" / "sources.json")
            self.assertEqual(sources[0]["id"], "src_xiaohongshu_user_account")

    def test_parse_xhs_table_with_tab_separated_spreadsheet_data(self):
        table_text = "笔记ID\t标题\t发布时间\t阅读量\t点赞\t收藏\t评论\t分享\n002\t表格复制笔记\t2026-07-14\t2.3万\t500\t120\t33\t11\n"
        notes = parse_xhs_table(table_text)
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["note_id"], "002")
        self.assertEqual(notes[0]["title"], "表格复制笔记")
        self.assertEqual(notes[0]["metrics"]["views"], 23000)
        self.assertEqual(notes[0]["metrics"]["saves"], 120)

    def test_import_xhs_table_updates_performance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profiles").mkdir()
            (root / "data").mkdir()
            save_json(root / "data" / "sources.json", [])
            save_json(root / "data" / "content_performance.json", [])
            result = import_xhs_table(
                root,
                "笔记ID\t标题\t发布时间\t阅读量\t点赞\t收藏\t评论\t分享\n003\t表格导入笔记\t2026-07-15\t888\t40\t18\t6\t3\n",
            )
            self.assertEqual(result["imported_count"], 1)
            performance = load_json(root / "data" / "content_performance.json")
            self.assertEqual(performance[0]["topic"], "表格导入笔记")
            self.assertEqual(performance[0]["metrics"]["views"], 888)

    def test_auto_import_xhs_exports_deduplicates_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            export_dir = Path(tmp) / "exports"
            (root / "profiles").mkdir(parents=True)
            (root / "data").mkdir()
            export_dir.mkdir()
            save_json(root / "data" / "sources.json", [])
            save_json(root / "data" / "content_performance.json", [])
            save_xhs_account(
                root,
                {
                    "account_name": "Clara",
                    "profile_url": "https://www.xiaohongshu.com/user/profile/test",
                    "import_directory": str(export_dir),
                    "import_patterns": "xhs*.csv",
                },
            )
            (export_dir / "xhs_export.csv").write_text(
                "note_id,title,published_at,views,likes,saves,comments,shares\n001,Test Note,2026-07-13,1000,20,10,3,2\n",
                encoding="utf-8",
            )
            first = auto_import_xhs_exports(root)
            second = auto_import_xhs_exports(root)
            forced = auto_import_xhs_exports(root, force=True)
            self.assertEqual(first["imported_file_count"], 1)
            self.assertEqual(second["imported_file_count"], 0)
            self.assertEqual(second["skipped_file_count"], 1)
            self.assertEqual(forced["imported_file_count"], 1)


if __name__ == "__main__":
    unittest.main()
