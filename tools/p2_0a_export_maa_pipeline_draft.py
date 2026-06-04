#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoTaskStudio P2-0a Maa Pipeline Draft Exporter

Human version:
    This tool reads P1-B output files from a trace folder and exports a
    human-readable Maa Pipeline draft. It does NOT run Maa, does NOT click any
    real window, and does NOT generate a complete Maa project.

P2-0a scope:
    input : elements.json + actions.json + steps_p1b.json
    output: maa_pipeline_draft.json + maa_export_report.md
    v1    : supports click steps only; records gesture/swipe/wait/input as unsupported.

Usage from project root:
    python .\tools\p2_0a_export_maa_pipeline_draft.py --trace ".\traces\trace_20260602_215943" --overwrite
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


VERSION = "p2_0a_exporter v0.1.1"  # P2_0A_ROI_RUNTIME_SAFETY_V0_1_1


class ExportError(Exception):
    """Raised for expected user-facing export errors."""


def read_json(path: Path) -> Any:
    if not path.exists():
        raise ExportError(f"Missing required file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ExportError(f"Invalid JSON in {path}: {exc}") from exc


def write_json(path: Path, data: Any, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise ExportError(f"Output exists, pass --overwrite to replace it: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise ExportError(f"Output exists, pass --overwrite to replace it: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def unwrap_list(data: Any, preferred_keys: Iterable[str]) -> List[Dict[str, Any]]:
    """Accept either a list, or a dict containing one of the common list keys."""
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    if isinstance(data, dict):
        for key in preferred_keys:
            value = data.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
        # Some early tools may store records under a single unknown list field.
        for value in data.values():
            if isinstance(value, list) and all(isinstance(x, dict) for x in value):
                return list(value)
    return []


def first_non_empty(*values: Any) -> Optional[Any]:
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and value.strip() == "":
            continue
        return value
    return None


def normalize_id(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def safe_node_name(raw: Any, index: int, prefix: str = "ATS_Click") -> str:
    """Make a Maa node name that is stable and readable."""
    text = str(raw or "").strip()
    if not text:
        text = f"step_{index:03d}"
    # Keep ASCII letters/digits and common separators to avoid tool-chain surprises.
    text = re.sub(r"[^0-9A-Za-z_\-]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        text = f"step_{index:03d}"
    return f"{prefix}_{index:03d}_{text}"


def normalize_rect(value: Any) -> Optional[List[int]]:
    """Normalize ROI to [x, y, w, h] when possible."""
    if value is None:
        return None
    if isinstance(value, (list, tuple)) and len(value) >= 4:
        try:
            return [int(round(float(value[0]))), int(round(float(value[1]))),
                    int(round(float(value[2]))), int(round(float(value[3])))]
        except (TypeError, ValueError):
            return None
    if isinstance(value, dict):
        x = first_non_empty(value.get("x"), value.get("left"), value.get("l"))
        y = first_non_empty(value.get("y"), value.get("top"), value.get("t"))
        w = first_non_empty(value.get("w"), value.get("width"))
        h = first_non_empty(value.get("h"), value.get("height"))
        if w is None and "right" in value and x is not None:
            try:
                w = float(value["right"]) - float(x)
            except (TypeError, ValueError):
                w = None
        if h is None and "bottom" in value and y is not None:
            try:
                h = float(value["bottom"]) - float(y)
            except (TypeError, ValueError):
                h = None
        if None not in (x, y, w, h):
            try:
                return [int(round(float(x))), int(round(float(y))),
                        int(round(float(w))), int(round(float(h)))]
            except (TypeError, ValueError):
                return None
    return None


def normalize_point(value: Any) -> Optional[List[int]]:
    """Normalize a point to [x, y] when possible."""
    if value is None:
        return None
    if isinstance(value, (list, tuple)) and len(value) >= 2:
        try:
            return [int(round(float(value[0]))), int(round(float(value[1])))]
        except (TypeError, ValueError):
            return None
    if isinstance(value, dict):
        x = first_non_empty(value.get("x"), value.get("cx"), value.get("center_x"))
        y = first_non_empty(value.get("y"), value.get("cy"), value.get("center_y"))
        if x is not None and y is not None:
            try:
                return [int(round(float(x))), int(round(float(y)))]
            except (TypeError, ValueError):
                return None
    return None


def normalize_path(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, dict):
        value = first_non_empty(value.get("path"), value.get("file"), value.get("filename"), value.get("template"))
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return text.replace("\\", "/")


def iter_recognizers(element: Dict[str, Any]) -> List[Dict[str, Any]]:
    recognizers = element.get("recognizers")
    if recognizers is None:
        recognizers = element.get("locator") or element.get("recognition")
    if isinstance(recognizers, list):
        return [x for x in recognizers if isinstance(x, dict)]
    if isinstance(recognizers, dict):
        # Support both {"template": {...}} and {"type": "template", ...}
        if any(k in recognizers for k in ("type", "kind", "method", "recognition", "template", "path", "file")):
            return [recognizers]
        out = []
        for key, value in recognizers.items():
            if isinstance(value, dict):
                merged = dict(value)
                merged.setdefault("type", key)
                out.append(merged)
        return out
    return []


def pick_locator(element: Dict[str, Any]) -> Tuple[str, Dict[str, Any], List[str]]:
    """
    Choose a minimal Maa recognition/action pair for a click step.

    Priority:
      1. TemplateMatch if a template path exists.
      2. DirectHit + fixed target point if no template exists.
      3. DirectHit without target as last-resort draft only.
    """
    warnings: List[str] = []
    roi = normalize_rect(first_non_empty(element.get("roi"), element.get("box"), element.get("region")))
    point = normalize_point(first_non_empty(element.get("point"), element.get("target"), element.get("fixed_point")))

    template_path: Optional[str] = None
    for rec in iter_recognizers(element):
        rec_type = str(first_non_empty(rec.get("type"), rec.get("kind"), rec.get("method"), rec.get("recognition"), "")).lower()
        candidate = normalize_path(first_non_empty(rec.get("template"), rec.get("path"), rec.get("image"), rec.get("file"), rec.get("filename")))
        if candidate and ("template" in rec_type or "match" in rec_type or template_path is None):
            template_path = candidate
            rec_roi = normalize_rect(first_non_empty(rec.get("roi"), rec.get("box"), rec.get("region")))
            if rec_roi:
                roi = rec_roi
            break

    if template_path:
        node: Dict[str, Any] = {
            "recognition": "TemplateMatch",
            "template": template_path,
            "action": "Click",
            "target": True,
        }
        # P2_0A_ROI_RUNTIME_SAFETY_V0_1_1
        # Recorder/P1-B ROI may be stored in raw window coordinates, while Maa runtime
        # recognition uses the controller-resized screenshot coordinate system.
        # Until coordinate scaling is implemented, do not export TemplateMatch ROI.
        # Full-screen template matching is less precise but avoids runtime
        # "failed to get rois" when stale/raw ROI is outside the Maa image.
        if roi:
            warnings.append(
                "dropped TemplateMatch roi for P2-0c runtime safety; "
                "ROI coordinate scaling is not implemented yet"
            )
        return "TemplateMatch", node, warnings

    if point:
        node = {
            "recognition": "DirectHit",
            "action": "Click",
            "target": point,
        }
        if roi:
            node["roi"] = roi
        warnings.append("used DirectHit/fixed_point because no template path was found")
        return "DirectHit", node, warnings

    node = {
        "recognition": "DirectHit",
        "action": "Click",
    }
    if roi:
        node["roi"] = roi
    warnings.append("no template path or point found; generated DirectHit draft node without explicit target")
    return "DirectHit", node, warnings


def get_step_kind(step: Dict[str, Any], element: Optional[Dict[str, Any]]) -> str:
    fields = [
        step.get("kind"), step.get("type"), step.get("action"), step.get("action_type"),
        step.get("gesture"), step.get("direction"),
    ]
    if element:
        fields.extend([element.get("kind"), element.get("action")])
    return " ".join(str(x).lower() for x in fields if x is not None)


def classify_step(step: Dict[str, Any], element: Optional[Dict[str, Any]]) -> Tuple[str, str]:
    kind_text = get_step_kind(step, element)
    if any(x in kind_text for x in ("swipe", "gesture", "drag", "scroll", "input", "wait")):
        return "unsupported", kind_text or "non-click step"
    if "click" in kind_text:
        return "click", "click"
    if element and normalize_id(first_non_empty(step.get("element_id"), step.get("target_element_id"), step.get("element"))):
        # P1-B early outputs may imply click by having an element reference.
        return "click", "implicit click via element reference"
    return "unsupported", kind_text or "unknown step kind"


def build_pipeline(
    trace: Path,
    elements: List[Dict[str, Any]],
    actions: List[Dict[str, Any]],
    steps: List[Dict[str, Any]],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    elements_by_id = {
        normalize_id(first_non_empty(e.get("id"), e.get("element_id"), e.get("name"))): e
        for e in elements
        if normalize_id(first_non_empty(e.get("id"), e.get("element_id"), e.get("name")))
    }

    pipeline: Dict[str, Any] = {
        "$schema": "autotaskstudio.p2_0a.maa_pipeline_draft.v1",
        "$meta": {
            "tool": VERSION,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "trace": str(trace),
            "scope": "P2-0a Pipeline draft export only. Does not run Maa.",
            "supported_in_this_version": ["click"],
            "unsupported_in_this_version": ["gesture", "swipe", "wait", "input", "condition", "confirm", "on_error"],
        },
        "ATS_Start": {
            "next": []
        },
    }

    report: Dict[str, Any] = {
        "version": VERSION,
        "trace": str(trace),
        "element_count": len(elements),
        "action_count": len(actions),
        "step_count": len(steps),
        "supported_click_steps": 0,
        "unsupported_steps": [],
        "missing_element_refs": [],
        "node_mappings": [],
        "warnings": [],
        "recognition_counter": Counter(),
    }

    click_nodes: List[str] = []

    for index, step in enumerate(steps, start=1):
        step_id = normalize_id(first_non_empty(step.get("id"), step.get("step_id"), f"step_{index:03d}"))
        element_id = normalize_id(first_non_empty(step.get("element_id"), step.get("target_element_id"), step.get("element")))
        element = elements_by_id.get(element_id) if element_id else None

        classification, reason = classify_step(step, element)
        if classification != "click":
            report["unsupported_steps"].append({
                "step_index": index,
                "step_id": step_id,
                "element_id": element_id,
                "reason": reason,
            })
            continue

        if not element:
            report["missing_element_refs"].append({
                "step_index": index,
                "step_id": step_id,
                "element_id": element_id or "(empty)",
            })
            continue

        raw_name = first_non_empty(step.get("name"), element.get("name"), step_id, element_id)
        node_name = safe_node_name(raw_name, index)
        # Ensure unique node name.
        while node_name in pipeline:
            node_name = f"{node_name}_dup"

        recognition_type, node, locator_warnings = pick_locator(element)
        node["next"] = []
        node["post_delay"] = 300
        pipeline[node_name] = node
        click_nodes.append(node_name)

        report["supported_click_steps"] += 1
        report["recognition_counter"][recognition_type] += 1
        for warning in locator_warnings:
            report["warnings"].append(f"{node_name}: {warning}")

        report["node_mappings"].append({
            "step_index": index,
            "step_id": step_id,
            "step_name": str(first_non_empty(step.get("name"), "")),
            "element_id": element_id,
            "element_name": str(first_non_empty(element.get("name"), "")),
            "node_name": node_name,
            "recognition": recognition_type,
            "action": "Click",
        })

    if click_nodes:
        pipeline["ATS_Start"]["next"] = [click_nodes[0]]
        for current_name, next_name in zip(click_nodes, click_nodes[1:]):
            pipeline[current_name]["next"] = [next_name]

    report["recognition_counter"] = dict(report["recognition_counter"])
    report["can_use_as_p2_0a_draft"] = bool(click_nodes) and not report["missing_element_refs"]
    if not click_nodes:
        report["warnings"].append("No supported click step was exported.")
    if report["unsupported_steps"]:
        report["warnings"].append("Some steps were skipped because P2-0a v1 supports click only.")
    if report["missing_element_refs"]:
        report["warnings"].append("Some click steps referenced missing elements and were skipped.")

    return pipeline, report


def render_report(report: Dict[str, Any], pipeline_path: Path) -> str:
    lines: List[str] = []
    lines.append("# P2-0a Maa Pipeline 草稿导出报告")
    lines.append("")
    lines.append("## 人话说明")
    lines.append("")
    lines.append("这一版只把 P1-B 的 elements/actions/steps 转成一个给人检查的 Maa Pipeline 草稿。")
    lines.append("它不运行 Maa，不生成完整 Maa 项目，不点击真实窗口。")
    lines.append("")
    lines.append("## 版本与范围")
    lines.append("")
    lines.append(f"- 工具版本：`{report['version']}`")
    lines.append(f"- trace：`{report['trace']}`")
    lines.append(f"- 输出 Pipeline 草稿：`{pipeline_path}`")
    lines.append("- 当前只支持：`click`")
    lines.append("- 暂不支持：`gesture` / `swipe` / `wait` / `input` / `condition` / `confirm` / `on_error`")
    lines.append("")
    lines.append("## 统计")
    lines.append("")
    lines.append(f"- elements 数量：{report['element_count']}")
    lines.append(f"- actions 数量：{report['action_count']}")
    lines.append(f"- steps 数量：{report['step_count']}")
    lines.append(f"- 已导出 click steps：{report['supported_click_steps']}")
    lines.append(f"- unsupported steps：{len(report['unsupported_steps'])}")
    lines.append(f"- 缺失 element 引用：{len(report['missing_element_refs'])}")
    lines.append(f"- 识别方式统计：`{json.dumps(report['recognition_counter'], ensure_ascii=False)}`")
    lines.append(f"- 是否可作为 P2-0a 草稿：{'是' if report['can_use_as_p2_0a_draft'] else '否'}")
    lines.append("")
    lines.append("## 节点映射")
    lines.append("")
    if report["node_mappings"]:
        lines.append("| step | step_id | element_id | Maa node | recognition | action |")
        lines.append("|---:|---|---|---|---|---|")
        for item in report["node_mappings"]:
            lines.append(
                f"| {item['step_index']} | `{item['step_id']}` | `{item['element_id']}` | "
                f"`{item['node_name']}` | `{item['recognition']}` | `{item['action']}` |"
            )
    else:
        lines.append("没有导出任何节点。")
    lines.append("")
    lines.append("## Unsupported steps")
    lines.append("")
    if report["unsupported_steps"]:
        lines.append("| step | step_id | element_id | reason |")
        lines.append("|---:|---|---|---|")
        for item in report["unsupported_steps"]:
            lines.append(
                f"| {item['step_index']} | `{item['step_id']}` | `{item['element_id']}` | `{item['reason']}` |"
            )
    else:
        lines.append("无。")
    lines.append("")
    lines.append("## 缺失 element 引用")
    lines.append("")
    if report["missing_element_refs"]:
        lines.append("| step | step_id | element_id |")
        lines.append("|---:|---|---|")
        for item in report["missing_element_refs"]:
            lines.append(f"| {item['step_index']} | `{item['step_id']}` | `{item['element_id']}` |")
    else:
        lines.append("无。")
    lines.append("")
    lines.append("## Warnings")
    lines.append("")
    if report["warnings"]:
        for warning in report["warnings"]:
            lines.append(f"- {warning}")
    else:
        lines.append("无。")
    lines.append("")
    lines.append("## 下一步")
    lines.append("")
    lines.append("- 如果报告显示 click 节点导出正常，可以进入 P2-0b：Maa 项目骨架导出。")
    lines.append("- 如果 unsupported steps 很多，不要强行进入 P2-0b，先决定 P2-0a v2 是否要支持 swipe/gesture。")
    lines.append("- 本报告不能证明 Maa 能真实运行，因为本轮没有运行 MaaPiCli。")
    lines.append("")
    return "\n".join(lines)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export P1-B output to a P2-0a Maa Pipeline draft.")
    parser.add_argument("--trace", type=Path, help="Trace directory, e.g. .\\traces\\trace_20260602_215943")
    parser.add_argument("--p1b-dir", type=Path, help="P1-B output directory. Defaults to <trace>\\p1b.")
    parser.add_argument("--out-dir", type=Path, help="Output directory. Defaults to <trace>\\p2_0a.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output files.")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    if not args.trace and not args.p1b_dir:
        print("[ERROR] Please pass --trace or --p1b-dir.", file=sys.stderr)
        return 2

    trace = args.trace.resolve() if args.trace else args.p1b_dir.resolve().parent
    p1b_dir = args.p1b_dir.resolve() if args.p1b_dir else (trace / "p1b")
    out_dir = args.out_dir.resolve() if args.out_dir else (trace / "p2_0a")

    elements_path = p1b_dir / "elements.json"
    actions_path = p1b_dir / "actions.json"
    steps_path = p1b_dir / "steps_p1b.json"

    try:
        elements = unwrap_list(read_json(elements_path), ["elements", "items"])
        actions = unwrap_list(read_json(actions_path), ["actions", "gestures", "items"])
        steps = unwrap_list(read_json(steps_path), ["steps", "items"])

        if not elements:
            raise ExportError(f"No elements found in {elements_path}")
        if not steps:
            raise ExportError(f"No steps found in {steps_path}")

        pipeline, report = build_pipeline(trace=trace, elements=elements, actions=actions, steps=steps)

        pipeline_path = out_dir / "maa_pipeline_draft.json"
        report_path = out_dir / "maa_export_report.md"

        write_json(pipeline_path, pipeline, overwrite=args.overwrite)
        write_text(report_path, render_report(report, pipeline_path), overwrite=args.overwrite)

    except ExportError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print("[OK] P2-0a Maa Pipeline draft exported")
    print(f"     trace: {trace}")
    print(f"     p1b:   {p1b_dir}")
    print(f"     out:   {out_dir}")
    print(f"     file:  {pipeline_path}")
    print(f"     file:  {report_path}")
    print(f"     click nodes: {report['supported_click_steps']}")
    print(f"     unsupported: {len(report['unsupported_steps'])}")
    print("     real Maa/UI run: no")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
