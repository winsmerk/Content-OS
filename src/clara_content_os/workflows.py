from __future__ import annotations

from datetime import date
from typing import Any

from .guards import can_generate_script, propose_ip_rule_change
from .scoring import infer_topic_score


CONTENT_MIX_TARGETS = {
    "new_life_solutions": 2,
    "twenty_percent_energy_health_beauty": 1,
    "global_life_people_samples": 1,
    "clara_startup_reality_show": 1,
    "life_vlog_experiments": 1,
    "experimental_format": 1,
}


def _citation_block(source_ids: list[str], personal_material_ids: list[str] | None = None) -> dict[str, Any]:
    return {
        "source_ids": source_ids,
        "personal_material_ids": personal_material_ids or [],
    }


def generate_daily_trend_brief(database: dict[str, Any], today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    all_trends = database.get("trend_signals", [])
    trends = sorted(
        all_trends,
        key=lambda item: (
            "src_google_trends_trending_now" not in item.get("source_ids", []),
            item.get("status") == "example",
            item.get("first_seen", ""),
        ),
    )[:3]
    psychology = database.get("user_psychology", [])[:3]
    structures = database.get("viral_structures", [])[:5]
    topics = database.get("topics", [])[:5]
    window_topics = [topic for topic in database.get("topics", []) if topic.get("is_window_topic")][:1]
    interpretations = database.get("trend_interpretations", [])
    interpretations_by_trend = {item.get("trend_signal_id"): item for item in interpretations}

    items = []
    for trend in trends:
        interpretation = interpretations_by_trend.get(trend["id"], {})
        items.append(
            {
                "trend_id": trend["id"],
                "title": trend["title"],
                "summary": trend["summary"],
                "regions": trend.get("regions", []),
                "lifecycle": trend.get("lifecycle", "unknown"),
                "china_relevance": interpretation.get("china_young_women_relevance", "needs_analysis"),
                "clara_qualification": interpretation.get("clara_expression_qualification", "needs_analysis"),
                "evidence": trend.get("evidence", []),
                "citations": _citation_block(trend.get("source_ids", [])),
            }
        )
    output = {
        "type": "daily_trend_brief",
        "date": today.isoformat(),
        "global_changes": items,
        "china_women_psychology_signals": psychology,
        "viral_structure_samples": structures,
        "preliminary_topics": topics,
        "window_topic": window_topics[0] if window_topics else None,
    }
    output["markdown"] = _render_trend_brief_markdown(today.isoformat(), output)
    return output


def generate_weekly_topic_meeting_pack(database: dict[str, Any], week_of: str) -> dict[str, Any]:
    scored_topics = []
    for topic in database.get("topics", []):
        score = infer_topic_score(
            topic,
            database.get("trend_signals", []),
            database.get("user_psychology", []),
            database.get("personal_materials", []),
            database.get("viral_structures", []),
        )
        scored_topics.append(
            {
                "topic_id": topic["id"],
                "title": topic["title"],
                "angle": topic["angle"],
                "content_pillar": topic.get("content_pillar", "needs_classification"),
                "status": topic.get("status", "draft"),
                "score": score,
                "citations": _citation_block(topic.get("source_ids", []), topic.get("personal_material_ids", [])),
                "recommended_format": topic.get("recommended_format", "needs_format"),
            }
        )
    qualified = [item for item in scored_topics if item["score"]["recommendation"] != "reject" and item["score"]["total"] >= 60]
    focus = [item for item in qualified if item["score"]["total"] >= 70]
    shoot_now = [item for item in scored_topics if item["score"]["recommendation"] == "recommend"]
    output = {
        "type": "weekly_topic_meeting_pack",
        "week_of": week_of,
        "content_mix_targets": CONTENT_MIX_TARGETS,
        "funnel": {
            "raw_directions": scored_topics[:20],
            "qualified_topics": qualified[:10],
            "focus_topics": focus[:5],
            "shoot_now_topics": shoot_now[:2],
        },
        "topics": scored_topics,
    }
    output["markdown"] = _render_topic_pack_markdown(week_of, output)
    return output


def generate_script_pack(topic: dict[str, Any], database: dict[str, Any]) -> dict[str, Any]:
    allowed, errors = can_generate_script(topic, database.get("personal_materials", []))
    if not allowed:
        return {
            "type": "script_pack",
            "topic_id": topic["id"],
            "status": "blocked",
            "errors": errors,
            "needs_clara_input": "请补充并确认 Clara 可公开使用的个人素材后再生成脚本。",
        }

    script = {
        "type": "script_pack",
        "topic_id": topic["id"],
        "status": "ready_for_draft",
        "format": "multi_platform_short_video_package",
        "angles": {
            "traffic_angle": f"更大众冲突：{topic['title']}",
            "personality_angle": "从 Clara 已确认的真实场景出发，讲清楚为什么这个观点不是空谈。",
            "method_angle": "把观点拆成 1-3 个普通人当天可以执行的动作。",
        },
        "production_assets": {
            "title_options": [
                topic["title"],
                f"{topic['title']}｜普通女生版",
                "不想卷又想过得好，可以先重做工作流",
                "AI时代，真正稀缺的不是工具，而是你的生活系统",
                "别再收藏一堆AI工具了，先搭自己的工作流",
            ],
            "opening_options": [
                "你不是不努力，你可能只是把力气用在了不能复利的事情上。",
                "AI工具越多，越容易让人产生一种新的焦虑：我是不是又落后了？",
                "真正改变生活的，通常不是某个工具，而是你每天怎么安排自己。",
            ],
            "script_60s": [
                {"section": "bold_conclusion", "content": topic.get("bold_conclusion", topic["title"])},
                {"section": "real_scene", "content": "引用已审核 Clara 个人素材，不写未确认故事。"},
                {"section": "deeper_explanation", "content": "连接全球趋势和中国年轻女性的真实情绪。"},
                {"section": "method", "content": "给出 1-3 个当天能做的小动作。"},
                {"section": "ending", "content": "用站队、轻微挑衅或两难问题收尾。"},
            ],
            "script_90s": "在 60 秒版本基础上增加一个具体场景、一个反面误区和一个更完整的方法解释。",
            "xiaohongshu_text": "标题 + 情绪共鸣 + Clara 已确认素材 + 方法清单 + 收藏理由。",
            "platform_titles": {
                "douyin": "不想卷又想变好，先重做你的工作流",
                "video_account": topic["title"],
                "instagram_direction": "Global life experiment: building a calmer AI-enabled workflow."
            },
            "shot_list": ["正面口播", "生活或工作流现场", "工具/笔记/B-roll", "结尾看镜头提问"],
            "b_roll_list": ["Clara 已确认可拍场景", "工作台", "城市/生活移动画面", "创业项目现场"],
            "cover_text_options": ["不卷，也能变强", "先搭工作流", "别被AI工具焦虑绑架"],
            "comment_questions": ["你现在最想删掉哪一种无效忙碌？", "你觉得不卷和变强能同时存在吗？"],
            "sequels": ["如何判断一件事能不能复利", "普通女生的AI工作流清单", "我如何把工作流用到创业项目里"],
        },
        "citations": _citation_block(topic.get("source_ids", []), topic.get("personal_material_ids", [])),
    }
    script["markdown"] = _render_script_markdown(script)
    return script


def generate_weekly_review(database: dict[str, Any], week_of: str) -> dict[str, Any]:
    performance = database.get("content_performance", [])
    totals = {
        "views": sum(item.get("metrics", {}).get("views", 0) for item in performance),
        "likes": sum(item.get("metrics", {}).get("likes", 0) for item in performance),
        "comments": sum(item.get("metrics", {}).get("comments", 0) for item in performance),
        "shares": sum(item.get("metrics", {}).get("shares", 0) for item in performance),
        "saves": sum(item.get("metrics", {}).get("saves", 0) for item in performance),
        "followers_gained": sum(item.get("metrics", {}).get("followers_gained", 0) for item in performance),
        "business_leads": sum(item.get("metrics", {}).get("business_leads", 0) for item in performance),
    }
    diagnosis = {
        "topic": "needs_real_performance_data",
        "title": "needs_real_performance_data",
        "opening": "needs_real_performance_data",
        "pace": "needs_real_performance_data",
        "expression": "needs_real_performance_data",
    }
    proposal = propose_ip_rule_change(
        current_rule="不因单条内容表现自动改变 Clara 核心定位。",
        proposed_rule="若连续四周同一母题同时带来高保存、高质量评论和商业线索，可人工评估是否提高该母题权重。",
        reason="复盘不能只看播放量，还要看信任、商业机会和长期IP资产。",
    )
    output = {
        "type": "weekly_performance_review",
        "week_of": week_of,
        "totals": totals,
        "diagnosis_dimensions": diagnosis,
        "quality_signals": ["high_quality_followers", "user_trust", "brand_inquiries", "product_conversion", "interview_resources", "startup_collaboration"],
        "ip_rule_suggestions": [proposal],
    }
    output["markdown"] = _render_review_markdown(week_of, totals, diagnosis, [proposal])
    return output


def _render_trend_brief_markdown(day: str, output: dict[str, Any]) -> str:
    lines = [f"# Clara 每日趋势简报｜{day}", ""]
    lines.append("## 3个值得关注的全球变化")
    for item in output["global_changes"]:
        lines.extend([f"- **{item['title']}**：{item['summary']}", f"  - 中国年轻女性相关性：{item['china_relevance']}", f"  - Clara表达资格：{item['clara_qualification']}", f"  - 来源：{', '.join(item['citations']['source_ids'])}"])
    lines.extend(["", "## 3个中国女性情绪信号"])
    for item in output["china_women_psychology_signals"]:
        lines.append(f"- {item.get('motif', item.get('signal', item.get('id')))}：{item.get('tension', '')}")
    lines.extend(["", "## 5条爆款结构"])
    for item in output["viral_structure_samples"]:
        lines.append(f"- {item.get('name')}：{item.get('core_conflict', item.get('risk_notes', ''))}")
    lines.extend(["", "## 5个初步选题"])
    for item in output["preliminary_topics"]:
        lines.append(f"- {item.get('title')}（{item.get('status')}）")
    lines.extend(["", "## 窗口型话题"])
    lines.append(output["window_topic"].get("title") if output["window_topic"] else "暂无。")
    return "\n".join(lines).strip() + "\n"


def _render_topic_pack_markdown(week_of: str, output: dict[str, Any]) -> str:
    lines = [f"# Clara 下周选题会议包｜{week_of}", "", "## 内容配比目标", ""]
    for key, value in output["content_mix_targets"].items():
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## 建议马上拍摄", ""])
    for item in output["funnel"]["shoot_now_topics"]:
        lines.append(f"- {item['title']}｜{item['score']['total']}/100")
    if not output["funnel"]["shoot_now_topics"]:
        lines.append("- 暂无。缺少已确认 Clara 个人素材时，这是正确结果。")
    lines.extend(["", "## 全部选题", ""])
    for item in output["topics"]:
        lines.extend([
            f"### {item['title']}",
            f"- 选题 ID：`{item['topic_id']}`",
            f"- 内容主线：`{item['content_pillar']}`",
            f"- 角度：{item['angle']}",
            f"- 状态：`{item['status']}`",
            f"- 评分：{item['score']['total']}/100（{item['score']['recommendation']}）",
            f"- 淘汰原因：{'; '.join(item['score'].get('rejection_reasons', [])) or '无'}",
            f"- 信息来源：{', '.join(item['citations']['source_ids'])}",
            f"- Clara 素材：{', '.join(item['citations']['personal_material_ids'])}",
            "",
        ])
    return "\n".join(lines).strip() + "\n"


def _render_script_markdown(script: dict[str, Any]) -> str:
    assets = script["production_assets"]
    lines = [
        f"# Clara 脚本生产包｜{script['topic_id']}",
        "",
        f"- 状态：`{script['status']}`",
        "",
        "## 三个切口",
        "",
    ]
    for key, value in script["angles"].items():
        lines.append(f"- `{key}`：{value}")
    lines.extend(["", "## 标题", ""])
    lines.extend([f"- {title}" for title in assets["title_options"]])
    lines.extend(["", "## 前3秒", ""])
    lines.extend([f"- {opening}" for opening in assets["opening_options"]])
    lines.extend(["", "## 60秒脚本", ""])
    for beat in assets["script_60s"]:
        lines.append(f"- `{beat['section']}`：{beat['content']}")
    lines.extend([
        "",
        "## 生产资产",
        "",
        f"- B-roll：{', '.join(assets['b_roll_list'])}",
        f"- 封面文字：{', '.join(assets['cover_text_options'])}",
        f"- 评论问题：{', '.join(assets['comment_questions'])}",
        f"- 续集：{', '.join(assets['sequels'])}",
        "",
        "## 引用",
        "",
        f"- 信息来源：{', '.join(script['citations']['source_ids'])}",
        f"- Clara 素材：{', '.join(script['citations']['personal_material_ids'])}",
    ])
    return "\n".join(lines).strip() + "\n"


def _render_review_markdown(
    week_of: str,
    totals: dict[str, int],
    diagnosis: dict[str, str],
    proposals: list[dict[str, str]],
) -> str:
    lines = [f"# Clara 内容复盘报告｜{week_of}", "", "## 数据汇总", ""]
    for key, value in totals.items():
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## 诊断维度", ""])
    for key, value in diagnosis.items():
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## IP 规则建议", ""])
    for proposal in proposals:
        lines.extend([
            f"- 当前规则：{proposal['current_rule']}",
            f"- 建议规则：{proposal['proposed_rule']}",
            f"- 状态：`{proposal['status']}`",
            "",
        ])
    return "\n".join(lines).strip() + "\n"
