# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, Any


def now_iso() -> str:
    return datetime.now().isoformat(timespec="microseconds")


def safe_rel(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    if not path.exists():
        return events
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no} JSON 解析失败：{exc}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{line_no} 不是 JSON object")
        events.append(obj)
    return events


def append_jsonl(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def create_trace_dir(output_root: Path) -> Path:
    trace_dir = output_root / f"trace_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    (trace_dir / "screenshots").mkdir(parents=True, exist_ok=True)
    (trace_dir / "crops").mkdir(parents=True, exist_ok=True)
    return trace_dir
