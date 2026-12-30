"""Core fetching and formatting logic for hotwave.

Data comes from the public newsnow API (https://newsnow.busiyi.world),
which aggregates trending lists from Chinese platforms. No API key needed.
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass, asdict

API_BASE = "https://newsnow.busiyi.world/api/s"

PLATFORMS = {
    "weibo": "微博热搜",
    "zhihu": "知乎热榜",
    "bilibili": "B站热搜",
    "douyin": "抖音热点",
    "toutiao": "今日头条",
    "baidu": "百度热搜",
}

# newsnow source ids differ slightly from our friendly names
_SOURCE_IDS = {
    "weibo": "weibo",
    "zhihu": "zhihu",
    "bilibili": "bilibili-hot-search",
    "douyin": "douyin",
    "toutiao": "toutiao",
    "baidu": "baidu",
}


@dataclass
class HotItem:
    rank: int
    title: str
    url: str
    platform: str

    def to_dict(self):
        return asdict(self)


def fetch(platform: str, timeout: int = 15) -> list[HotItem]:
    """Fetch the current trending list for one platform."""
    if platform not in PLATFORMS:
        raise ValueError(
            f"unknown platform {platform!r}, choose from: {', '.join(PLATFORMS)}"
        )
    url = f"{API_BASE}?id={_SOURCE_IDS[platform]}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; hotwave/0.1)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = []
    for i, raw in enumerate(data.get("items") or [], 1):
        if not isinstance(raw, dict):
            continue
        title = (raw.get("title") or "").strip()
        if not title:
            continue
        items.append(
            HotItem(
                rank=i,
                title=title,
                url=raw.get("url") or raw.get("mobileUrl") or "",
                platform=platform,
            )
        )
    return items


def fetch_all(platforms=None, timeout: int = 15) -> dict[str, list[HotItem]]:
    """Fetch several platforms; failures yield an empty list, not a crash."""
    result = {}
    for p in platforms or list(PLATFORMS):
        try:
            result[p] = fetch(p, timeout=timeout)
        except Exception:
            result[p] = []
    return result


def search(keyword: str, platforms=None, timeout: int = 15) -> list[HotItem]:
    """Find a keyword across trending lists."""
    hits = []
    for items in fetch_all(platforms, timeout=timeout).values():
        hits.extend(it for it in items if keyword.lower() in it.title.lower())
    return hits


def format_text(boards: dict[str, list[HotItem]], top: int = 10, links: bool = False) -> str:
    lines = []
    for platform, items in boards.items():
        lines.append(f"\n== {PLATFORMS[platform]} ==")
        if not items:
            lines.append("  (暂无数据)")
        for it in items[:top]:
            lines.append(f"{it.rank:>2}. {it.title}")
            if links and it.url:
                lines.append(f"    {it.url}")
    return "\n".join(lines).strip()


def format_markdown(boards: dict[str, list[HotItem]], top: int = 10) -> str:
    lines = []
    for platform, items in boards.items():
        lines.append(f"\n## {PLATFORMS[platform]}\n")
        for it in items[:top]:
            lines.append(f"{it.rank}. [{it.title}]({it.url})" if it.url else f"{it.rank}. {it.title}")
    return "\n".join(lines).strip()
