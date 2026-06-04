# -*- coding: utf-8 -*-
from __future__ import annotations

from dataclasses import dataclass

import win32gui


@dataclass(frozen=True)
class WindowInfo:
    hwnd: int
    title: str
    rect: tuple[int, int, int, int]

    @property
    def left(self) -> int:
        return self.rect[0]

    @property
    def top(self) -> int:
        return self.rect[1]

    @property
    def right(self) -> int:
        return self.rect[2]

    @property
    def bottom(self) -> int:
        return self.rect[3]

    @property
    def width(self) -> int:
        return max(0, self.right - self.left)

    @property
    def height(self) -> int:
        return max(0, self.bottom - self.top)

    @property
    def area(self) -> int:
        return self.width * self.height

    def contains_screen_xy(self, x: int, y: int) -> bool:
        return self.left <= x < self.right and self.top <= y < self.bottom

    def to_relative_xy(self, x: int, y: int) -> tuple[int, int]:
        return x - self.left, y - self.top

    def to_json(self) -> dict:
        return {
            "hwnd": self.hwnd,
            "title": self.title,
            "rect": list(self.rect),
            "width": self.width,
            "height": self.height,
        }


def enum_visible_windows() -> list[WindowInfo]:
    windows: list[WindowInfo] = []

    def callback(hwnd: int, _: object) -> bool:
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return True
            title = win32gui.GetWindowText(hwnd).strip()
            if not title:
                return True
            rect = win32gui.GetWindowRect(hwnd)
            left, top, right, bottom = rect
            if right <= left or bottom <= top:
                return True
            windows.append(WindowInfo(hwnd=hwnd, title=title, rect=rect))
        except Exception:
            return True
        return True

    win32gui.EnumWindows(callback, None)
    windows.sort(key=lambda w: w.title.lower())
    return windows


def find_windows_by_keyword(keyword: str) -> list[WindowInfo]:
    keyword = keyword.strip().lower()
    windows = enum_visible_windows()
    if keyword:
        windows = [w for w in windows if keyword in w.title.lower()]
    windows.sort(key=lambda w: w.area, reverse=True)
    return windows


def find_best_window(keyword: str) -> WindowInfo | None:
    wins = find_windows_by_keyword(keyword)
    return wins[0] if wins else None
