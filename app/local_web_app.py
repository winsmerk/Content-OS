from __future__ import annotations

import html
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from clara_content_os.automation import (  # noqa: E402
    run_daily_trend_brief,
    run_script_pack_for_approved_topics,
    run_weekly_performance_review,
    run_weekly_topic_meeting_pack,
)
from clara_content_os.google_trends import ingest_google_trends  # noqa: E402
from clara_content_os.xiaohongshu import auto_import_xhs_exports, import_xhs_table, import_xhs_notes, load_xhs_account, save_xhs_account  # noqa: E402
from clara_content_os.onboarding import (  # noqa: E402
    add_personal_material,
    completion_report,
    load_user_profile,
    save_user_profile,
)

PORT = 8765

STYLE = """
:root { color-scheme: light; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif; background: #f6f4ef; color: #171717; }
.shell { display: grid; grid-template-columns: 230px 1fr; min-height: 100vh; }
aside { background: #202124; color: #f6f4ef; padding: 28px 14px; }
aside h1 { font-size: 28px; line-height: 1.05; margin: 0 0 28px 6px; }
nav a { display: block; color: #f6f4ef; text-decoration: none; background: #303134; margin: 8px 0; padding: 13px 16px; border-radius: 6px; }
nav a:hover { background: #3d4043; }
.metric-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 18px 0; }
.metric { background: #fff; border: 1px solid #ddd8ce; border-radius: 8px; padding: 16px; }
.metric strong { display: block; font-size: 26px; margin-top: 6px; }
.badge { display: inline-block; padding: 4px 9px; border-radius: 999px; background: #efe8d8; font-size: 12px; font-weight: 700; margin: 3px 6px 3px 0; }
.badge.reject { background: #ffe1dc; color: #9f2416; }
.badge.ok { background: #def4e6; color: #176b35; }
.report-actions { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
.table { width: 100%; border-collapse: collapse; margin-top: 14px; }
.table th, .table td { border-bottom: 1px solid #e5dfd3; padding: 10px 8px; text-align: left; vertical-align: top; }
.table th { color: #555; font-size: 13px; }
main { padding: 34px 42px 60px; max-width: 980px; }
h2 { font-size: 30px; margin: 0 0 8px; }
.sub { color: #5a5a5a; margin: 0 0 26px; }
.card { background: white; border: 1px solid #ddd8ce; border-radius: 8px; padding: 20px; margin: 16px 0; }
label { display: block; font-weight: 700; margin: 16px 0 7px; }
input, textarea, select { box-sizing: border-box; width: 100%; border: 1px solid #cfc8bb; border-radius: 6px; padding: 11px 12px; font-size: 15px; background: #fff; }
textarea { min-height: 92px; resize: vertical; }
button, .button { display: inline-block; border: 0; border-radius: 6px; background: #111; color: white; padding: 12px 18px; font-weight: 700; font-size: 15px; cursor: pointer; text-decoration: none; margin-top: 18px; }
button.secondary { background: #5f6368; }
.notice { background: #fff8df; border: 1px solid #ead58b; border-radius: 8px; padding: 14px 16px; margin: 18px 0; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
pre { white-space: pre-wrap; background: #111; color: #f6f4ef; padding: 16px; border-radius: 8px; overflow: auto; }
ul { line-height: 1.7; }
"""


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def layout(title: str, subtitle: str, body: str) -> bytes:
    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clara Content OS</title>
<style>{STYLE}</style>
</head>
<body>
<div class="shell">
<aside>
<h1>Clara<br>Content OS</h1>
<nav>
<a href="/">内容管理首页</a>
<a href="/profile">个人资料</a>
<a href="/materials">真实素材</a>
<a href="/xiaohongshu">小红书账号</a>
<a href="/xiaohongshu/table">小红书表格导入</a>
<a href="/generators">生成报告</a>
<a href="/reports">查看报告</a>
<a href="/raw/profile">查看资料 JSON</a>
</nav>
</aside>
<main>
<h2>{esc(title)}</h2>
<p class="sub">{esc(subtitle)}</p>
{body}
</main>
</div>
</body>
</html>"""
    return page.encode("utf-8")


def read_body(handler: BaseHTTPRequestHandler) -> dict[str, str]:
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length).decode("utf-8")
    parsed = parse_qs(raw, keep_blank_values=True)
    return {key: values[0] if values else "" for key, values in parsed.items()}


class ClaraHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def send_html(self, title: str, subtitle: str, body: str, status: int = 200) -> None:
        payload = layout(title, subtitle, body)
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def redirect(self, path: str) -> None:
        self.send_response(303)
        self.send_header("Location", path)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/":
            self.home()
        elif path == "/profile":
            self.profile_form()
        elif path == "/materials":
            self.material_form()
        elif path == "/xiaohongshu":
            self.xiaohongshu_page()
        elif path == "/xiaohongshu/table":
            self.xiaohongshu_table_page()
        elif path == "/generators":
            self.generators()
        elif path == "/reports":
            self.reports()
        elif path == "/report":
            self.report_detail()
        elif path == "/raw/profile":
            self.raw_profile()
        else:
            self.send_html("未找到", "这个页面不存在。", "<p>返回 <a href='/'>首页</a></p>", 404)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/profile":
            self.save_profile()
        elif path == "/materials":
            self.save_material()
        elif path == "/xiaohongshu/account":
            self.save_xiaohongshu_account()
        elif path == "/xiaohongshu/import":
            self.import_xiaohongshu_notes()
        elif path == "/xiaohongshu/table-import":
            self.import_xiaohongshu_table()
        elif path == "/xiaohongshu/scan":
            self.scan_xiaohongshu_exports()
        elif path == "/generate":
            self.run_generator()
        elif path == "/update-google-trends":
            self.update_google_trends()
        else:
            self.send_html("未找到", "这个动作不存在。", "<p>返回 <a href='/'>首页</a></p>", 404)

    def home(self) -> None:
        report = completion_report(ROOT)
        missing = "".join(f"<li>{esc(item)}</li>" for item in report["missing"])
        body = f"""
<div class="card">
<p><strong>资料状态：</strong>{esc(report['profile_status'])}</p>
<p><strong>已确认个人素材：</strong>{esc(report['approved_personal_material_count'])} 条</p>
<p><strong>是否达到最小素材量：</strong>{'是' if report['checks']['has_enough_minimum_materials'] else '否'}</p>
</div>
<div class="notice">系统不会虚构你的经历。没有 approved 或 user_confirmed 的个人素材，选题不会进入完整脚本阶段。</div>
<div class="card">
<h3>下一步</h3>
<ul>{missing or '<li>基础资料已比较完整，可以继续生成选题会议包。</li>'}</ul>
<div class="report-actions"><a class="button" href="/generators">生成报告</a><a class="button" href="/reports">查看报告</a></div>
</div>
"""
        self.send_html("内容管理首页", "先看资料完整度，再决定是否进入选题和脚本生产。", body)

    def profile_form(self) -> None:
        profile = load_user_profile(ROOT)
        body = f"""
<form method="post" action="/profile" class="card">
<label>你的名字/昵称</label><input name="display_name" value="{esc(profile.get('display_name'))}">
<label>IP 名称</label><input name="ip_name" value="{esc(profile.get('ip_name'))}">
<label>一句话定位</label><textarea name="one_sentence_positioning">{esc(profile.get('one_sentence_positioning'))}</textarea>
<label>我是</label><textarea name="i_am">{esc(profile.get('i_am'))}</textarea>
<label>我不是</label><textarea name="i_am_not">{esc(profile.get('i_am_not'))}</textarea>
<label>目标用户</label><textarea name="target_audience">{esc(profile.get('target_audience'))}</textarea>
<button type="submit">保存个人资料</button>
</form>
"""
        self.send_html("先填写个人资料", "系统会基于这些资料做内容管理。", body)

    def save_profile(self) -> None:
        data = read_body(self)
        profile = load_user_profile(ROOT)
        profile.update(data)
        save_user_profile(ROOT, profile)
        self.redirect("/")

    def material_form(self) -> None:
        body = """
<form method="post" action="/materials" class="card">
<label>素材标题</label><input name="title" required>
<label>素材类型</label>
<select name="type">
<option value="experience">真实经历</option>
<option value="viewpoint">长期观点</option>
<option value="startup_update">创业进展</option>
<option value="health_experiment">健康/精力实验</option>
<option value="global_observation">全球观察</option>
<option value="voice">Clara 原话</option>
</select>
<label>真实内容</label><textarea name="details" required></textarea>
<label>公开边界</label><textarea name="usable_boundaries"></textarea>
<label>确认状态</label>
<select name="verification_status">
<option value="needs_clara_input">needs_clara_input</option>
<option value="user_confirmed">user_confirmed</option>
<option value="approved">approved</option>
<option value="do_not_use">do_not_use</option>
</select>
<button type="submit">保存素材</button>
</form>
<div class="notice">建议只有你确认愿意公开、且不会伤害隐私或合作关系的素材，才标记为 approved。</div>
"""
        self.send_html("补充真实素材", "素材默认不会自动 approved；只有你确认可公开的素材才会进入脚本。", body)

    def save_material(self) -> None:
        data = read_body(self)
        add_personal_material(ROOT, data)
        self.redirect("/")

    def xiaohongshu_page(self) -> None:
        account = load_xhs_account(ROOT)
        body = f"""
<div class="notice">合规说明：第一版只导入你本人从小红书创作中心/账号后台导出或复制的数据；系统不抓取、不绕登录、不保存账号密码。</div>
<div class="card">
<h3>账号信息</h3>
<form method="post" action="/xiaohongshu/account">
<label>账号名称</label><input name="account_name" value="{esc(account.get('account_name'))}">
<label>主页链接</label><input name="profile_url" value="{esc(account.get('profile_url'))}">
<label>小红书 ID / 用户 ID</label><input name="user_id" value="{esc(account.get('user_id'))}">
<label>备注</label><textarea name="notes">{esc(account.get('notes'))}</textarea>
<label>自动导入目录</label><input name="import_directory" value="{esc(account.get('import_directory'))}">
<label>文件匹配规则</label><input name="import_patterns" value="{esc(account.get('import_patterns'))}">
<button type="submit">保存账号信息</button>
</form>
<p><span class="badge">状态：{esc(account.get('status'))}</span><span class="badge">模式：{esc(account.get('connection_mode'))}</span></p>
</div>
<div class="card">
<h3>自动扫描导出文件夹</h3>
<p>把小红书后台导出的 CSV 放入上面的目录，系统会按文件哈希去重，只导入新增文件。</p>
<form method="post" action="/xiaohongshu/scan"><button type="submit">扫描并导入新增 CSV</button></form>
</div>
<div class="card">
<h3>导入笔记数据 CSV</h3>
<p>支持列名：标题、链接、发布时间、内容主线、阅读量/播放量、点赞、收藏、评论、分享、涨粉、搜索流量、商业线索、评论情绪、复盘备注。</p>
<p><a class="button" href="/xiaohongshu/table">打开表格导入页</a></p>
<form method="post" action="/xiaohongshu/import">
<label>粘贴 CSV</label><textarea name="csv_text" style="min-height: 220px" placeholder="note_id,title,published_at,views,likes,saves,comments,shares\n001,我的第一条笔记,2026-07-13,1000,30,12,5,2"></textarea>
<button type="submit">导入到内容复盘库</button>
</form>
</div>
"""
        self.send_html("小红书账号数据", "导入用户本人账号数据，用于内容复盘和选题学习。", body)

    def xiaohongshu_table_page(self) -> None:
        example = "笔记ID\t标题\t发布时间\t阅读量\t点赞\t收藏\t评论\t分享\t评论情绪\n001\t我的第一条笔记\t2026-07-13\t1000\t30\t12\t5\t2\t共鸣、提问"
        body = f"""
<div class="notice">可以直接从 Excel、飞书表格、Numbers 或小红书后台表格复制整块数据粘贴。系统会自动识别制表符 TSV 或逗号 CSV。</div>
<div class="card">
<h3>粘贴表格数据</h3>
<p>建议至少包含：笔记ID、标题、发布时间、阅读量/播放量、点赞、收藏、评论、分享。</p>
<form method="post" action="/xiaohongshu/table-import">
<label>表格数据</label>
<textarea name="table_text" style="min-height: 320px" placeholder="{esc(example)}"></textarea>
<button type="submit">导入表格数据</button>
</form>
</div>
<div class="card">
<h3>支持列名</h3>
<p><span class="badge">note_id / 笔记ID</span><span class="badge">title / 标题</span><span class="badge">published_at / 发布时间</span><span class="badge">views / 阅读量</span><span class="badge">likes / 点赞</span><span class="badge">saves / 收藏</span><span class="badge">comments / 评论</span><span class="badge">shares / 分享</span></p>
</div>
"""
        self.send_html("小红书表格导入", "从表格复制粘贴，自动写入内容复盘库。", body)

    def save_xiaohongshu_account(self) -> None:
        save_xhs_account(ROOT, read_body(self))
        self.redirect("/xiaohongshu")

    def scan_xiaohongshu_exports(self) -> None:
        try:
            result = auto_import_xhs_exports(ROOT)
        except Exception as exc:
            body = f"<div class='notice'>自动扫描失败：{esc(exc)}</div><p><a href='/xiaohongshu'>返回小红书账号页</a></p>"
            self.send_html("自动扫描失败", "请检查导入目录是否存在。", body, 500)
            return
        body = "<div class='card'><h3>扫描完成</h3>"
        body += f"<p>扫描文件：<strong>{esc(result['scanned_count'])}</strong> 个</p>"
        body += f"<p>新导入：<strong>{esc(result['imported_file_count'])}</strong> 个文件</p>"
        body += f"<p>已跳过：<strong>{esc(result['skipped_file_count'])}</strong> 个文件</p>"
        body += f"<p>失败：<strong>{esc(result['failed_file_count'])}</strong> 个文件</p>"
        if result["imported_results"]:
            body += "<h4>导入文件</h4><ul>"
            for item in result["imported_results"]:
                body += f"<li>{esc(item['path'])}：{esc(item['imported_count'])} 条笔记</li>"
            body += "</ul>"
        if result["failed_files"]:
            body += "<h4>失败文件</h4><ul>"
            for item in result["failed_files"]:
                body += f"<li>{esc(item['path'])}：{esc(item['error'])}</li>"
            body += "</ul>"
        body += "<div class='report-actions'><a class='button' href='/report?type=review'>查看复盘报告</a><a class='button' href='/xiaohongshu'>返回</a></div></div>"
        self.send_html("小红书自动导入完成", "新增文件已写入内容表现库。", body)

    def import_xiaohongshu_table(self) -> None:
        data = read_body(self)
        try:
            result = import_xhs_table(ROOT, data.get("table_text", ""))
        except Exception as exc:
            body = f"<div class='notice'>小红书表格导入失败：{esc(exc)}</div><p><a href='/xiaohongshu/table'>返回表格导入页</a></p>"
            self.send_html("表格导入失败", "请检查表头和数据格式。", body, 500)
            return
        body = "<div class='card'><h3>表格导入完成</h3>"
        body += f"<p>导入笔记：<strong>{esc(result['imported_count'])}</strong> 条</p><ul>"
        for note_id in result["note_ids"][:30]:
            body += f"<li>{esc(note_id)}</li>"
        body += "</ul><div class='report-actions'><a class='button' href='/report?type=review'>查看复盘报告</a><a class='button' href='/xiaohongshu/table'>继续导入</a></div></div>"
        self.send_html("小红书表格导入完成", "数据已写入内容表现库。", body)

    def import_xiaohongshu_notes(self) -> None:
        data = read_body(self)
        try:
            result = import_xhs_notes(ROOT, data.get("csv_text", ""))
        except Exception as exc:
            body = f"<div class='notice'>小红书数据导入失败：{esc(exc)}</div><p><a href='/xiaohongshu'>返回小红书账号页</a></p>"
            self.send_html("导入失败", "请检查 CSV 列名和格式。", body, 500)
            return
        body = "<div class='card'><h3>导入完成</h3>"
        body += f"<p>导入笔记：<strong>{esc(result['imported_count'])}</strong> 条</p><ul>"
        for note_id in result["note_ids"][:20]:
            body += f"<li>{esc(note_id)}</li>"
        body += "</ul><div class='report-actions'><a class='button' href='/report?type=review'>查看复盘报告</a><a class='button' href='/xiaohongshu'>继续导入</a></div></div>"
        self.send_html("小红书导入完成", "数据已写入内容表现库。", body)

    def generators(self) -> None:
        body = """
<div class="grid">
<form method="post" action="/generate" class="card"><input type="hidden" name="task" value="daily"><h3>每日趋势简报</h3><p>全球变化、用户情绪、爆款结构和初步选题。</p><button type="submit">生成并查看</button></form>
<form method="post" action="/generate" class="card"><input type="hidden" name="task" value="topics"><h3>周选题会议包</h3><p>内容配比、选题漏斗、评分、淘汰原因与素材引用。</p><button type="submit">生成并查看</button></form>
<form method="post" action="/generate" class="card"><input type="hidden" name="task" value="scripts"><h3>approved 脚本包</h3><p>只有 approved 选题会进入脚本生产包。</p><button type="submit">生成并查看</button></form>
<form method="post" action="/generate" class="card"><input type="hidden" name="task" value="review"><h3>周复盘报告</h3><p>数据汇总、诊断维度与 IP 规则建议。</p><button type="submit">生成并查看</button></form>
</div>
<div class="card"><h3>真实资讯源</h3><p>从 Google Trends Trending Now 拉取当前趋势，并写入趋势库。</p><form method="post" action="/update-google-trends"><button type="submit">更新 Google Trends</button></form></div>
<p>生成结果会写入项目的 <code>examples/</code> 目录，也可以在 <a href="/reports">查看报告</a> 中打开。</p>
"""
        self.send_html("生成报告", "点击生成后会直接跳转到可视化报告页面。", body)

    def update_google_trends(self) -> None:
        try:
            result = ingest_google_trends(ROOT, geo="US", hl="en-US", limit=20)
        except Exception as exc:
            body = f"<div class='notice'>Google Trends 更新失败：{esc(exc)}</div><p><a href='/generators'>返回生成报告</a></p>"
            self.send_html("Google Trends 更新失败", "请稍后重试，或检查网络/Google 页面结构。", body, 500)
            return
        self.redirect("/report?type=daily")

    def run_generator(self) -> None:
        task = read_body(self).get("task")
        if task == "daily":
            run_daily_trend_brief(ROOT)
        elif task == "topics":
            run_weekly_topic_meeting_pack(ROOT, "2026-W29")
        elif task == "scripts":
            run_script_pack_for_approved_topics(ROOT)
        elif task == "review":
            run_weekly_performance_review(ROOT, "2026-W29")
        report_type = {
            "daily": "daily",
            "topics": "topics",
            "scripts": "scripts",
            "review": "review",
        }.get(task, "daily")
        self.redirect(f"/report?type={report_type}")


    def reports(self) -> None:
        cards = [
            ("daily", "每日趋势简报", "全球变化、用户情绪、爆款结构、初步选题。"),
            ("topics", "周选题会议包", "内容配比、选题漏斗、评分、淘汰原因。"),
            ("scripts", "脚本生产包", "approved 选题对应的多平台脚本资产。"),
            ("review", "周复盘报告", "数据汇总、诊断维度、IP 规则建议。"),
        ]
        body = '<div class="grid">'
        for key, title, desc in cards:
            body += f'<div class="card"><h3>{esc(title)}</h3><p>{esc(desc)}</p><a class="button" href="/report?type={key}">查看报告</a></div>'
        body += '</div>'
        self.send_html("查看报告", "所有生成结果都可以在这里用可视化页面打开。", body)

    def report_detail(self) -> None:
        query = parse_qs(urlparse(self.path).query)
        report_type = (query.get("type") or ["daily"])[0]
        renderers = {
            "daily": self.render_daily_report,
            "topics": self.render_topic_report,
            "scripts": self.render_script_report,
            "review": self.render_review_report,
        }
        title, subtitle, body = renderers.get(report_type, self.render_daily_report)()
        self.send_html(title, subtitle, body)

    def load_example_json(self, filename: str) -> object:
        path = ROOT / "examples" / filename
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def empty_report(self, label: str) -> tuple[str, str, str]:
        body = f'<div class="notice">还没有生成{esc(label)}。请先到 <a href="/generators">生成报告</a>。</div>'
        return label, "暂无可视化数据。", body

    def render_daily_report(self) -> tuple[str, str, str]:
        data = self.load_example_json("daily_trend_brief.output.json")
        if not isinstance(data, dict):
            return self.empty_report("每日趋势简报")
        changes = data.get("global_changes", [])
        psychology = data.get("china_women_psychology_signals", [])
        structures = data.get("viral_structure_samples", [])
        topics = data.get("preliminary_topics", [])
        body = "<div class='metric-grid'>"
        body += f"<div class='metric'>全球变化<strong>{len(changes)}</strong></div>"
        body += f"<div class='metric'>情绪信号<strong>{len(psychology)}</strong></div>"
        body += f"<div class='metric'>爆款结构<strong>{len(structures)}</strong></div>"
        body += f"<div class='metric'>初步选题<strong>{len(topics)}</strong></div>"
        body += "</div><div class='card'><h3>值得关注的全球变化</h3>"
        for item in changes:
            citations = item.get("citations", {}).get("source_ids", [])
            body += f"<h4>{esc(item.get('title'))}</h4><p>{esc(item.get('summary'))}</p>"
            body += f"<p><span class='badge'>Clara资格：{esc(item.get('clara_qualification'))}</span><span class='badge'>来源：{esc(', '.join(citations))}</span></p>"
        body += "</div><div class='card'><h3>中国女性情绪信号</h3><ul>"
        for item in psychology:
            body += f"<li><strong>{esc(item.get('motif') or item.get('signal'))}</strong>：{esc(item.get('tension'))}</li>"
        body += "</ul></div><div class='card'><h3>初步选题</h3><ul>"
        for item in topics:
            body += f"<li>{esc(item.get('title'))} <span class='badge'>{esc(item.get('status'))}</span></li>"
        body += "</ul></div>"
        return "每日趋势简报", f"日期：{esc(data.get('date'))}", body

    def render_topic_report(self) -> tuple[str, str, str]:
        data = self.load_example_json("weekly_topic_meeting_pack.output.json")
        if not isinstance(data, dict):
            return self.empty_report("周选题会议包")
        funnel = data.get("funnel", {})
        body = "<div class='metric-grid'>"
        body += f"<div class='metric'>原始方向<strong>{len(funnel.get('raw_directions', []))}</strong></div>"
        body += f"<div class='metric'>合格选题<strong>{len(funnel.get('qualified_topics', []))}</strong></div>"
        body += f"<div class='metric'>重点选题<strong>{len(funnel.get('focus_topics', []))}</strong></div>"
        body += f"<div class='metric'>马上拍摄<strong>{len(funnel.get('shoot_now_topics', []))}</strong></div>"
        body += "</div><div class='card'><h3>内容配比目标</h3><ul>"
        for key, value in data.get("content_mix_targets", {}).items():
            body += f"<li>{esc(key)}：{esc(value)}</li>"
        body += "</ul></div><div class='card'><h3>全部选题</h3><table class='table'><tr><th>选题</th><th>主线</th><th>评分</th><th>状态</th><th>原因</th></tr>"
        for item in data.get("topics", []):
            score = item.get("score", {})
            recommendation = score.get("recommendation", "")
            badge_class = "ok" if recommendation == "recommend" else "reject" if recommendation == "reject" else ""
            reasons = "; ".join(score.get("rejection_reasons", [])) or "无"
            body += f"<tr><td>{esc(item.get('title'))}</td><td>{esc(item.get('content_pillar'))}</td><td>{esc(score.get('total'))}/100</td><td><span class='badge {badge_class}'>{esc(recommendation)}</span></td><td>{esc(reasons)}</td></tr>"
        body += "</table></div>"
        return "周选题会议包", f"周期：{esc(data.get('week_of'))}", body

    def render_script_report(self) -> tuple[str, str, str]:
        data = self.load_example_json("script_packs.output.json")
        if data is None:
            return self.empty_report("脚本生产包")
        if not isinstance(data, list) or not data:
            body = "<div class='notice'>当前没有可展示的脚本包。通常是因为还没有 approved 选题，或缺少已确认 Clara 个人素材。</div>"
            return "脚本生产包", "暂无 ready 脚本。", body
        body = f"<div class='metric-grid'><div class='metric'>脚本包<strong>{len(data)}</strong></div></div>"
        for script in data:
            body += f"<div class='card'><h3>{esc(script.get('topic_id'))}</h3><p><span class='badge'>{esc(script.get('status'))}</span></p>"
            angles = script.get("angles", {})
            if angles:
                body += "<h4>三个切口</h4><ul>"
                for key, value in angles.items():
                    body += f"<li><strong>{esc(key)}</strong>：{esc(value)}</li>"
                body += "</ul>"
            assets = script.get("production_assets", {})
            titles = assets.get("title_options", [])
            if titles:
                body += "<h4>标题</h4><ul>" + "".join(f"<li>{esc(title)}</li>" for title in titles) + "</ul>"
            body += "</div>"
        return "脚本生产包", "approved 选题的多平台生产资产。", body

    def render_review_report(self) -> tuple[str, str, str]:
        data = self.load_example_json("weekly_performance_review.output.json")
        if not isinstance(data, dict):
            return self.empty_report("周复盘报告")
        totals = data.get("totals", {})
        body = "<div class='metric-grid'>"
        for key in ["views", "likes", "comments", "saves", "followers_gained", "business_leads"]:
            body += f"<div class='metric'>{esc(key)}<strong>{esc(totals.get(key, 0))}</strong></div>"
        body += "</div><div class='card'><h3>诊断维度</h3><ul>"
        for key, value in data.get("diagnosis_dimensions", {}).items():
            body += f"<li>{esc(key)}：{esc(value)}</li>"
        body += "</ul></div><div class='card'><h3>IP 规则建议</h3><ul>"
        for item in data.get("ip_rule_suggestions", []):
            body += f"<li><strong>{esc(item.get('status'))}</strong>：{esc(item.get('proposed_rule'))}</li>"
        body += "</ul></div>"
        return "周复盘报告", f"周期：{esc(data.get('week_of'))}", body

    def raw_profile(self) -> None:
        profile = load_user_profile(ROOT)
        body = f"<pre>{esc(json.dumps(profile, ensure_ascii=False, indent=2))}</pre>"
        self.send_html("用户资料 JSON", "用于确认本地保存内容。", body)


def run(open_browser: bool = True) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ClaraHandler)
    url = f"http://127.0.0.1:{PORT}"
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    print(f"Clara Content OS local app running at {url}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    run(open_browser="--no-open" not in sys.argv)
