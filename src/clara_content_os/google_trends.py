from __future__ import annotations

import re
from datetime import date
from html import unescape
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .storage import load_json, save_json

GOOGLE_TRENDS_SOURCE_ID = "src_google_trends_trending_now"
DEFAULT_TRENDS_URL = "https://trends.google.com/trending"


def google_trends_url(geo: str = "US", hl: str = "en-US", hours: int = 24) -> str:
    params = {"geo": geo, "hl": hl, "hours": str(hours)}
    return f"{DEFAULT_TRENDS_URL}?{urlencode(params)}"


def fetch_google_trends_html(geo: str = "US", hl: str = "en-US", hours: int = 24) -> str:
    url = google_trends_url(geo=geo, hl=hl, hours=hours)
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X) ClaraContentOS/0.1",
            "Accept-Language": hl,
        },
    )
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def _clean_html_text(value: str | None) -> str:
    if not value:
        return ""
    value = re.sub(r"<[^>]+>", " ", value)
    value = unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def parse_google_trends_html(html: str, limit: int = 25) -> list[dict[str, Any]]:
    """Parse the current Google Trends Trending Now HTML.

    Google does not provide a stable official public API for Trending Now.
    This parser intentionally uses visible page markup and returns a clear
    empty result if Google changes the page structure.
    """
    rows = re.findall(r"<tr\b.*?</tr>", html, flags=re.S | re.I)
    if not rows:
        rows = re.split(r'<td class="enOdEe-wZVHld-aOtOmf jvkLtd">', html)[1:]

    trends: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        term_match = re.search(r'<div class="mZ3RIc">(.*?)</div>', row, flags=re.S)
        if not term_match:
            continue
        keyword = _clean_html_text(term_match.group(1))
        if not keyword or keyword.lower() in seen:
            continue
        seen.add(keyword.lower())

        volume_match = re.search(r'<div class="qNpYPd">(.*?)</div>', row, flags=re.S)
        if not volume_match:
            volume_match = re.search(r'<div class="lqv0Cb">(.*?)</div>', row, flags=re.S)
        growth_match = re.search(r'<div class="TXt85b">(.*?)</div>', row, flags=re.S)
        recency_match = re.search(r'<div class="A7jE4">(.*?)</div>', row, flags=re.S)
        if not recency_match:
            recency_match = re.search(r'<div class="vdw3Ld"[^>]*>(.*?)</div>', row, flags=re.S)
        status_match = re.search(r">(Active|Lasted)<", row, flags=re.S)
        related_terms = [
            _clean_html_text(match)
            for match in re.findall(r'data-term="([^"]+)"', row, flags=re.S)
        ]
        related_terms = list(dict.fromkeys([term for term in related_terms if term and term != keyword]))

        trends.append(
            {
                "keyword": keyword,
                "search_volume": _clean_html_text(volume_match.group(1) if volume_match else ""),
                "growth": _clean_html_text(growth_match.group(1) if growth_match else ""),
                "started": _clean_html_text(recency_match.group(1) if recency_match else ""),
                "status": _clean_html_text(status_match.group(1) if status_match else ""),
                "related_terms": related_terms[:8],
            }
        )
        if len(trends) >= limit:
            break
    return trends


def _stable_id(keyword: str, day: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", keyword.lower()).strip("_")[:48]
    return f"trend_google_{day.replace('-', '')}_{slug}"


def trends_to_signals(
    trends: list[dict[str, Any]],
    geo: str = "US",
    hl: str = "en-US",
    fetched_at: str | None = None,
) -> list[dict[str, Any]]:
    day = fetched_at or date.today().isoformat()
    source_url = google_trends_url(geo=geo, hl=hl)
    signals = []
    for trend in trends:
        keyword = trend["keyword"]
        related = trend.get("related_terms", [])
        signals.append(
            {
                "id": _stable_id(keyword, day),
                "title": f"Google Trends: {keyword}",
                "summary": f"{keyword} is trending on Google Trends Trending Now ({geo}). Search volume: {trend.get('search_volume') or 'unknown'}. Status: {trend.get('status') or 'unknown'}.",
                "source_ids": [GOOGLE_TRENDS_SOURCE_ID],
                "raw_links": [source_url],
                "regions": [geo],
                "trend_tags": ["google_trends", "trending_now"],
                "audience_segments": [],
                "emotion_keywords": [],
                "rising_speed": trend.get("growth") or "unknown",
                "lifecycle": "short_term_hotspot",
                "credibility": "google_trends_visible_page",
                "china_content_transferability": "needs_analysis",
                "clara_expression_qualification": "needs_analysis",
                "evidence": [
                    f"Google Trends Trending Now keyword: {keyword}",
                    f"Search volume: {trend.get('search_volume') or 'unknown'}",
                    f"Started/status: {trend.get('started') or 'unknown'} / {trend.get('status') or 'unknown'}",
                    f"Related queries: {', '.join(related) if related else 'none parsed'}",
                ],
                "heat_level": 4 if trend.get("search_volume") else 3,
                "first_seen": day,
                "status": "real_source_unreviewed",
            }
        )
    return signals


def trends_to_interpretations(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    interpretations = []
    for signal in signals:
        interpretations.append(
            {
                "id": f"interpretation_{signal['id']}",
                "trend_signal_id": signal["id"],
                "what_happened": signal["summary"],
                "why_now": "needs_human_or_ai_analysis",
                "user_psychology_reflected": "needs_human_or_ai_analysis",
                "lifecycle_judgement": signal.get("lifecycle", "short_term_hotspot"),
                "china_young_women_relevance": "needs_analysis",
                "clara_expression_qualification": "needs_clara_or_editor_review",
                "clara_possible_angle": "Do not convert to Clara content until it matches a content pillar and cites approved Clara personal material.",
                "source_ids": signal.get("source_ids", []),
                "status": "needs_analysis",
            }
        )
    return interpretations


def ensure_google_trends_source(root: Path, geo: str = "US", hl: str = "en-US") -> None:
    path = root / "data" / "sources.json"
    sources = load_json(path)
    by_id = {item["id"]: item for item in sources}
    by_id[GOOGLE_TRENDS_SOURCE_ID] = {
        "id": GOOGLE_TRENDS_SOURCE_ID,
        "name": "Google Trends - Trending Now",
        "type": "trend_page",
        "url": google_trends_url(geo=geo, hl=hl),
        "region": geo,
        "language": hl,
        "focus_area": ["search_trends", "public_interest", "hotspots"],
        "credibility": "high_platform_signal",
        "update_frequency": "daily_or_manual",
        "auto_collect": True,
        "valid_topic_count": 0,
        "notes": "Real Google Trends Trending Now page. Parsed from visible page markup; may fail if Google changes structure or rate-limits access.",
    }
    save_json(path, list(by_id.values()))


def ingest_google_trends(root: Path, geo: str = "US", hl: str = "en-US", limit: int = 20) -> dict[str, Any]:
    ensure_google_trends_source(root, geo=geo, hl=hl)
    html = fetch_google_trends_html(geo=geo, hl=hl)
    trends = parse_google_trends_html(html, limit=limit)
    if not trends:
        raise RuntimeError("Google Trends page was fetched, but no trend rows could be parsed. The page structure may have changed.")

    signals = trends_to_signals(trends, geo=geo, hl=hl)
    signal_path = root / "data" / "trend_signals.json"
    existing_signals = load_json(signal_path)
    signal_by_id = {item["id"]: item for item in existing_signals}
    for signal in signals:
        signal_by_id[signal["id"]] = signal
    save_json(signal_path, list(signal_by_id.values()))

    interpretations = trends_to_interpretations(signals)
    interpretation_path = root / "data" / "trend_interpretations.json"
    existing_interpretations = load_json(interpretation_path)
    interpretation_by_id = {item["id"]: item for item in existing_interpretations}
    for interpretation in interpretations:
        interpretation_by_id[interpretation["id"]] = interpretation
    save_json(interpretation_path, list(interpretation_by_id.values()))

    return {
        "source_id": GOOGLE_TRENDS_SOURCE_ID,
        "geo": geo,
        "hl": hl,
        "count": len(signals),
        "trend_ids": [signal["id"] for signal in signals],
    }
