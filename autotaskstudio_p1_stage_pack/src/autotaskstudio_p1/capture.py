# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path

import mss
from PIL import Image

from .win32_window import WindowInfo


def capture_window_image(win: WindowInfo) -> Image.Image:
    if win.width <= 0 or win.height <= 0:
        raise ValueError(f"窗口尺寸无效：{win.rect}")

    monitor = {
        "left": int(win.left),
        "top": int(win.top),
        "width": int(win.width),
        "height": int(win.height),
    }
    with mss.mss() as sct:
        raw = sct.grab(monitor)
        return Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")


def crop_around(
    img: Image.Image,
    rel_x: int,
    rel_y: int,
    size: int = 160,
) -> tuple[Image.Image, tuple[int, int, int, int]]:
    half = size // 2

    left = max(0, rel_x - half)
    top = max(0, rel_y - half)
    right = min(img.width, rel_x + half)
    bottom = min(img.height, rel_y + half)

    if right <= left:
        right = min(img.width, left + 1)
    if bottom <= top:
        bottom = min(img.height, top + 1)

    return img.crop((left, top, right, bottom)), (left, top, right, bottom)


def save_image(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
