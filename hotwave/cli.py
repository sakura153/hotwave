"""Command line interface for hotwave."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import PLATFORMS, fetch, fetch_all, search, format_text, format_markdown


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="hotwave",
        description="中文热榜聚合：微博 / 知乎 / B站 / 抖音 / 头条 / 百度，一条命令全看完",
    )
    parser.add_argument("--version", action="version", version=f"hotwave {__version__}")
    sub = parser.add_subparsers(dest="cmd")

    p_list = sub.add_parser("list", help="查看某个平台的热榜（默认微博）")
    p_list.add_argument("platform", nargs="?", default="weibo", choices=list(PLATFORMS))
    p_list.add_argument("-n", "--top", type=int, default=20, help="显示条数")
    p_list.add_argument("--links", action="store_true", help="同时显示链接")
    p_list.add_argument("--json", action="store_true", help="JSON 输出")
    p_list.add_argument("--md", action="store_true", help="Markdown 输出")

    p_all = sub.add_parser("all", help="一次看全部平台")
    p_all.add_argument("-n", "--top", type=int, default=10, help="每榜显示条数")
    p_all.add_argument("--links", action="store_true", help="同时显示链接")
    p_all.add_argument("--json", action="store_true", help="JSON 输出")
    p_all.add_argument("--md", action="store_true", help="Markdown 输出")

    p_search = sub.add_parser("search", help="在所有热榜里搜关键词")
    p_search.add_argument("keyword")
    p_search.add_argument("--json", action="store_true", help="JSON 输出")

    sub.add_parser("platforms", help="列出支持的平台")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 0

    try:
        if args.cmd == "platforms":
            for key, name in PLATFORMS.items():
                print(f"{key:<10} {name}")
        elif args.cmd == "list":
            boards = {args.platform: fetch(args.platform)}
            _emit(boards, args)
        elif args.cmd == "all":
            _emit(fetch_all(), args)
        elif args.cmd == "search":
            hits = search(args.keyword)
            if args.json:
                print(json.dumps([h.to_dict() for h in hits], ensure_ascii=False, indent=2))
            elif not hits:
                print(f"各热榜里都没找到「{args.keyword}」")
            else:
                for h in hits:
                    print(f"[{PLATFORMS[h.platform]} #{h.rank}] {h.title}")
                    if h.url:
                        print(f"    {h.url}")
    except Exception as e:
        print(f"hotwave: {e}", file=sys.stderr)
        return 1
    return 0


def _emit(boards, args):
    if args.json:
        print(json.dumps(
            {p: [i.to_dict() for i in items[: args.top]] for p, items in boards.items()},
            ensure_ascii=False, indent=2))
    elif args.md:
        print(format_markdown(boards, top=args.top))
    else:
        print(format_text(boards, top=args.top, links=args.links))


if __name__ == "__main__":
    raise SystemExit(main())
