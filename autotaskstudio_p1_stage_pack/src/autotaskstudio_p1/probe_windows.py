# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse

from .win32_window import enum_visible_windows, find_windows_by_keyword


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyword", default="", help="窗口标题关键词，可留空列出全部可见窗口")
    parser.add_argument("--limit", type=int, default=120)
    args = parser.parse_args()

    if args.keyword:
        windows = find_windows_by_keyword(args.keyword)
        print(f"匹配窗口数量：{len(windows)} keyword={args.keyword!r}")
    else:
        windows = enum_visible_windows()
        print(f"可见窗口数量：{len(windows)}")

    print("-" * 100)
    for win in windows[: args.limit]:
        l, t, r, b = win.rect
        print(f"HWND={win.hwnd} RECT=({l},{t},{r},{b}) SIZE={win.width}x{win.height} TITLE={win.title}")

    if len(windows) > args.limit:
        print(f"... 已限制显示前 {args.limit} 个窗口")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
