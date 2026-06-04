#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P1-B common helpers for AutoTaskStudio MaaLab experiment.

These helpers intentionally use only Python standard library so the files can be
dropped into the existing experiment project without adding dependencies.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import struct
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    if not path.exists():
        raise FileNotFoundError(f"events.jsonl not found: {path}")

    with path.open("r", encoding="utf-8-sig") as f:
        for line_no, line in enumerate(f, 1):
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at {path}:{line_no}: {exc}") from exc
            if isinstance(obj, dict):
                obj.setdefault("_line_no", line_no)
                rows.append(obj)
    return rows


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def relpath(path: Optional[Path], start: Path) -> Optional[str]:
    if path is None:
        return None
    try:
        return path.resolve().relative_to(start.resolve()).as_posix()
    except Exception:
        return os.path.relpath(path, start).replace("\\", "/")


def list_images(folder: Path) -> List[Path]:
    if not folder.exists():
        return []
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    return sorted(files, key=lambda p: natural_key(str(p.relative_to(folder))))


def natural_key(s: str) -> List[Any]:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def looks_like_click_event(event: Dict[str, Any]) -> bool:
    # Be permissive: old recorders may only have coordinates, not a clean type.
    type_text = " ".join(str(event.get(k, "")) for k in (
        "type", "event", "event_type", "kind", "action", "name"
    )).lower()
    if any(word in type_text for word in ("click", "mouse_down", "mouse_up", "tap")):
        return True

    # If it has obvious coordinate fields, treat as a click-like event.
    return extract_point(event) is not None


def _get_number(obj: Any, keys: Iterable[str]) -> Optional[float]:
    if not isinstance(obj, dict):
        return None
    for key in keys:
        if key in obj and isinstance(obj[key], (int, float)):
            return float(obj[key])
    return None


def _get_nested_number(obj: Dict[str, Any], paths: Iterable[Tuple[str, str]]) -> Optional[float]:
    for a, b in paths:
        child = obj.get(a)
        if isinstance(child, dict) and isinstance(child.get(b), (int, float)):
            return float(child[b])
    return None



# P1B_XY_LIST_PATCH_V1
def _get_pair_from_list_field(obj: Dict[str, Any], keys: Iterable[str]) -> Optional[Tuple[float, float]]:
    # Extract [x, y] or (x, y) from list-style coordinate fields.
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, (list, tuple)) and len(value) >= 2:
            x, y = value[0], value[1]
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                return float(x), float(y)
    return None

def extract_point(event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    # Extract click coordinates from many possible recorder field shapes.
    # P1B_XY_LIST_PATCH_V1: support list-style fields used by current recorder:
    #   screen_xy: [x, y]
    #   window_relative_xy: [x, y]
    window_pair = _get_pair_from_list_field(
        event,
        (
            "window_relative_xy",
            "window_xy",
            "client_xy",
            "relative_xy",
            "rel_xy",
            "local_xy",
            "window_pos",
            "client_pos",
            "relative_pos",
        ),
    )
    screen_pair = _get_pair_from_list_field(
        event,
        (
            "screen_xy",
            "global_xy",
            "abs_xy",
            "screen_pos",
            "global_pos",
            "mouse_xy",
            "click_xy",
            "xy",
            "pos",
            "position",
        ),
    )

    # Window-relative coordinates first.
    wx = window_pair[0] if window_pair else None
    wy = window_pair[1] if window_pair else None
    if wx is None:
        wx = _get_number(event, ("window_x", "client_x", "relative_x", "rel_x", "local_x"))
    if wy is None:
        wy = _get_number(event, ("window_y", "client_y", "relative_y", "rel_y", "local_y"))
    if wx is None:
        wx = _get_nested_number(event, (("window_point", "x"), ("client_point", "x"), ("relative_point", "x")))
    if wy is None:
        wy = _get_nested_number(event, (("window_point", "y"), ("client_point", "y"), ("relative_point", "y")))

    sx = screen_pair[0] if screen_pair else None
    sy = screen_pair[1] if screen_pair else None
    if sx is None:
        sx = _get_number(event, ("screen_x", "global_x", "abs_x", "x"))
    if sy is None:
        sy = _get_number(event, ("screen_y", "global_y", "abs_y", "y"))
    if sx is None:
        sx = _get_nested_number(event, (("screen_point", "x"), ("point", "x"), ("mouse", "x")))
    if sy is None:
        sy = _get_nested_number(event, (("screen_point", "y"), ("point", "y"), ("mouse", "y")))

    # Derive window point from screen point and window rect if possible.
    rect = extract_window_rect(event)
    if (wx is None or wy is None) and sx is not None and sy is not None and rect is not None:
        left, top, _w, _h = rect
        wx = sx - left
        wy = sy - top

    if wx is None and sx is None:
        return None
    if wy is None and sy is None:
        return None

    result: Dict[str, Any] = {}
    if sx is not None and sy is not None:
        result["screen_x"] = int(round(sx))
        result["screen_y"] = int(round(sy))
    if wx is not None and wy is not None:
        result["window_x"] = int(round(wx))
        result["window_y"] = int(round(wy))
    return result

def extract_window_rect(event: Dict[str, Any]) -> Optional[Tuple[int, int, int, int]]:
    """Return left, top, width, height if available."""
    rect = event.get("window_rect") or event.get("rect")
    if isinstance(rect, dict):
        left = rect.get("left", rect.get("x"))
        top = rect.get("top", rect.get("y"))
        width = rect.get("width", rect.get("w"))
        height = rect.get("height", rect.get("h"))
        if width is None and "right" in rect and left is not None:
            width = rect["right"] - left
        if height is None and "bottom" in rect and top is not None:
            height = rect["bottom"] - top
        if all(isinstance(v, (int, float)) for v in (left, top, width, height)):
            return int(left), int(top), int(width), int(height)

    if isinstance(rect, (list, tuple)) and len(rect) >= 4:
        a, b, c, d = rect[:4]
        if all(isinstance(v, (int, float)) for v in (a, b, c, d)):
            # Accept either [left, top, width, height] or [left, top, right, bottom].
            left, top, third, fourth = int(a), int(b), int(c), int(d)
            if third > left and fourth > top and (third - left) > 50 and (fourth - top) > 50:
                # Ambiguous. Prefer width/height only if third/fourth look small-ish relative fields.
                # This branch treats it as right/bottom when it obviously forms a rect.
                return left, top, third - left, fourth - top
            return left, top, third, fourth

    left = _get_number(event, ("window_left", "left"))
    top = _get_number(event, ("window_top", "top"))
    width = _get_number(event, ("window_width", "width"))
    height = _get_number(event, ("window_height", "height"))
    if all(v is not None for v in (left, top, width, height)):
        return int(left), int(top), int(width), int(height)

    return None


def get_path_field(event: Dict[str, Any], keys: Iterable[str]) -> Optional[str]:
    for key in keys:
        value = event.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def resolve_trace_path(trace: Path, value: Optional[str]) -> Optional[Path]:
    if not value:
        return None
    p = Path(value)
    if p.is_absolute():
        return p if p.exists() else None
    candidate = trace / p
    if candidate.exists():
        return candidate
    # Sometimes events store only a filename.
    for folder_name in ("crops", "screenshots", "images"):
        candidate = trace / folder_name / value
        if candidate.exists():
            return candidate
    return None


def pick_image_for_event(
    trace: Path,
    event: Dict[str, Any],
    ordinal: int,
    files: List[Path],
    field_keys: Iterable[str],
) -> Optional[Path]:
    field = get_path_field(event, field_keys)
    direct = resolve_trace_path(trace, field)
    if direct:
        return direct

    if not files:
        return None

    # Match by 1-based ordinal or source line/index if filename includes a number.
    possible_numbers = {
        ordinal,
        int(event.get("index")) if isinstance(event.get("index"), int) else None,
        int(event.get("event_index")) if isinstance(event.get("event_index"), int) else None,
        int(event.get("_line_no")) if isinstance(event.get("_line_no"), int) else None,
    }
    possible_numbers = {n for n in possible_numbers if isinstance(n, int)}
    for n in possible_numbers:
        pattern = re.compile(rf"(^|[^0-9])0*{n}([^0-9]|$)")
        matched = [p for p in files if pattern.search(p.stem)]
        if matched:
            return matched[0]

    # Fallback: same ordinal in sorted images.
    if 1 <= ordinal <= len(files):
        return files[ordinal - 1]
    return None


def image_size(path: Path) -> Optional[Tuple[int, int]]:
    """Return image size for PNG/JPEG/GIF/BMP using stdlib only."""
    try:
        with path.open("rb") as f:
            header = f.read(32)
            if len(header) < 10:
                return None

            # PNG
            if header.startswith(b"\x89PNG\r\n\x1a\n"):
                f.seek(16)
                w, h = struct.unpack(">II", f.read(8))
                return int(w), int(h)

            # GIF
            if header[:6] in (b"GIF87a", b"GIF89a"):
                w, h = struct.unpack("<HH", header[6:10])
                return int(w), int(h)

            # BMP
            if header.startswith(b"BM"):
                f.seek(18)
                w, h = struct.unpack("<ii", f.read(8))
                return abs(int(w)), abs(int(h))

            # JPEG
            if header.startswith(b"\xff\xd8"):
                f.seek(2)
                while True:
                    marker_start = f.read(1)
                    if not marker_start:
                        return None
                    if marker_start != b"\xff":
                        continue
                    marker = f.read(1)
                    while marker == b"\xff":
                        marker = f.read(1)
                    if marker in (b"\xd8", b"\xd9"):
                        continue
                    size_bytes = f.read(2)
                    if len(size_bytes) != 2:
                        return None
                    block_len = struct.unpack(">H", size_bytes)[0]
                    if marker in (
                        b"\xc0", b"\xc1", b"\xc2", b"\xc3", b"\xc5", b"\xc6", b"\xc7",
                        b"\xc9", b"\xca", b"\xcb", b"\xcd", b"\xce", b"\xcf",
                    ):
                        data = f.read(5)
                        if len(data) != 5:
                            return None
                        _precision, h, w = struct.unpack(">BHH", data)
                        return int(w), int(h)
                    f.seek(block_len - 2, 1)
    except Exception:
        return None
    return None


def default_roi(point: Optional[Dict[str, Any]], crop_path: Optional[Path]) -> List[int]:
    # ROI is window/screenshot-relative [x, y, width, height].
    width, height = 160, 120
    if crop_path is not None:
        size = image_size(crop_path)
        if size:
            width, height = size
    cx = None
    cy = None
    if point:
        if "window_x" in point and "window_y" in point:
            cx, cy = point["window_x"], point["window_y"]
        elif "screen_x" in point and "screen_y" in point:
            cx, cy = point["screen_x"], point["screen_y"]
    if cx is None or cy is None:
        return [0, 0, int(width), int(height)]
    x = max(0, int(round(cx - width / 2)))
    y = max(0, int(round(cy - height / 2)))
    return [x, y, int(width), int(height)]


def ensure_backup(path: Path) -> Optional[Path]:
    if not path.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = path.with_name(path.name + f".bak_{stamp}")
    shutil.copy2(path, backup)
    return backup


def normalize_elements_payload(payload: Any) -> List[Dict[str, Any]]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        if isinstance(payload.get("elements"), list):
            return [x for x in payload["elements"] if isinstance(x, dict)]
    raise ValueError("Expected a JSON list or an object with an 'elements' list.")


def validate_roi(roi: Any) -> bool:
    return (
        isinstance(roi, list)
        and len(roi) == 4
        and all(isinstance(v, int) and v >= 0 for v in roi)
        and roi[2] > 0
        and roi[3] > 0
    )


def html_escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def find_project_root_from_trace(trace: Path) -> Path:
    # Common case: <project>/traces/<trace_name>
    parent = trace.resolve().parent
    if parent.name.lower() == "traces":
        return parent.parent
    return trace.resolve().parent
