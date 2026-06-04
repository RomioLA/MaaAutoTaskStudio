# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from .trace_io import read_jsonl, read_json


REQUIRED_EVENT_KEYS = [
    "type",
    "index",
    "time",
    "screen_xy",
    "window_relative_xy",
    "window_title",
    "window_rect",
    "pre_screenshot",
    "post_screenshot",
    "crop",
]


def validate_trace(trace_dir: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    manifest = trace_dir / "manifest.json"
    events_file = trace_dir / "events.jsonl"

    if not trace_dir.exists():
        return False, [f"[ERROR] trace 目录不存在：{trace_dir}"]
    if not manifest.exists():
        errors.append(f"[ERROR] 缺少 manifest.json：{manifest}")
    if not events_file.exists():
        errors.append(f"[ERROR] 缺少 events.jsonl：{events_file}")

    if manifest.exists():
        try:
            _ = read_json(manifest)
        except Exception as exc:
            errors.append(f"[ERROR] manifest.json 解析失败：{exc}")

    events = []
    if events_file.exists():
        try:
            events = read_jsonl(events_file)
        except Exception as exc:
            errors.append(f"[ERROR] events.jsonl 解析失败：{exc}")

    if not events:
        errors.append("[ERROR] events.jsonl 没有事件")

    click_events = [e for e in events if e.get("type") == "mouse_click"]
    if not click_events:
        errors.append("[ERROR] 没有 mouse_click 事件")

    for i, event in enumerate(click_events, start=1):
        for key in REQUIRED_EVENT_KEYS:
            if key not in event:
                errors.append(f"[ERROR] click#{i} 缺少字段：{key}")

        for img_key in ["pre_screenshot", "post_screenshot", "crop"]:
            rel = event.get(img_key)
            if not rel:
                continue
            img_path = trace_dir / str(rel)
            if not img_path.exists():
                errors.append(f"[ERROR] click#{i} 图像不存在：{img_key}={img_path}")
                continue
            try:
                with Image.open(img_path) as im:
                    w, h = im.size
                if w <= 0 or h <= 0:
                    errors.append(f"[ERROR] click#{i} 图像尺寸无效：{img_path}")
            except Exception as exc:
                errors.append(f"[ERROR] click#{i} 图像无法打开：{img_path} err={exc}")

        rel_xy = event.get("window_relative_xy")
        rect = event.get("window_rect")
        if isinstance(rel_xy, list) and len(rel_xy) == 2 and isinstance(rect, list) and len(rect) == 4:
            rel_x, rel_y = rel_xy
            left, top, right, bottom = rect
            width = right - left
            height = bottom - top
            if not (0 <= rel_x < width and 0 <= rel_y < height):
                errors.append(f"[ERROR] click#{i} 相对坐标超出窗口：rel={rel_xy} size={width}x{height}")
        else:
            warnings.append(f"[WARN] click#{i} 坐标/窗口矩形格式不标准")

    messages = warnings + errors
    return not errors, messages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace-dir", required=True)
    args = parser.parse_args()

    ok, messages = validate_trace(Path(args.trace_dir))
    for msg in messages:
        print(msg)

    if ok:
        print("[OK] trace 校验通过")
        return 0

    print("[FAIL] trace 校验失败")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
