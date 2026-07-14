import unittest

from src.clara_content_os.google_trends import parse_google_trends_html, trends_to_signals


class GoogleTrendsTests(unittest.TestCase):
    def test_parse_visible_google_trends_row(self):
        html = '\n        <tr>\n          <td class="enOdEe-wZVHld-aOtOmf jvkLtd">\n            <div class="mZ3RIc">sample trend</div>\n            <div class="Rz403"><div class="UFqBx"><div class="qNpYPd">200K+ searches</div></div>\n            <div class="QxIiwc TUfb9d"><div>Active</div></div><div class="J4lHAc"><div class="A7jE4">2h ago</div></div></div>\n          </td>\n          <td><div class="TXt85b">500%</div></td>\n          <td><button data-term="sample trend meaning"></button><button data-term="sample trend news"></button></td>\n        </tr>\n        '
        trends = parse_google_trends_html(html)
        self.assertEqual(len(trends), 1)
        self.assertEqual(trends[0]["keyword"], "sample trend")
        self.assertEqual(trends[0]["search_volume"], "200K+ searches")
        self.assertEqual(trends[0]["growth"], "500%")
        self.assertEqual(trends[0]["status"], "Active")
        self.assertIn("sample trend news", trends[0]["related_terms"])

    def test_trends_to_signals_uses_google_source(self):
        signals = trends_to_signals(
            [{"keyword": "sample trend", "search_volume": "200K+ searches", "growth": "500%", "status": "Active", "started": "2h ago", "related_terms": ["sample trend news"]}],
            fetched_at="2026-07-13",
        )
        self.assertEqual(signals[0]["source_ids"], ["src_google_trends_trending_now"])
        self.assertIn("Google Trends", signals[0]["title"])
        self.assertEqual(signals[0]["status"], "real_source_unreviewed")


if __name__ == "__main__":
    unittest.main()
