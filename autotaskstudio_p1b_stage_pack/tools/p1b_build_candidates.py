#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build P1-B element candidates from an existing AutoTaskStudio trace.

Usage from project root:
  python .\tools\p1b_build_candidates.py --trace ".\traces\trace_20260602_201145"
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from p1b_common import (
    default_roi,
    extract_point,
    extract_window_rect,
    html_escape,
    image_size,
    list_images,
    looks_like_click_event,
    pick_image_for_event,
    read_jsonl,
    relpath,
    write_json,
    write_text,
)


def make_element_id(ordinal: int) -> str:
    return f"element_{ordinal:03d}"


def build_candidates(trace: Path) -> Dict[str, Any]:
    events_path = trace / "events.jsonl"
    events = read_jsonl(events_path)

    crop_files = list_images(trace / "crops")
    screenshot_files = list_images(trace / "screenshots")

    click_events = []
    for event in events:
        if looks_like_click_event(event):
            click_events.append(event)

    elements: List[Dict[str, Any]] = []
    step_links: List[Dict[str, Any]] = []
    warnings: List[str] = []

    for ordinal, event in enumerate(click_events, 1):
        point = extract_point(event)
        if point is None:
            warnings.append(f"event #{ordinal}: no recognizable click point; fixed_point will be incomplete")

        crop_path = pick_image_for_event(
            trace,
            event,
            ordinal,
            crop_files,
            ("crop", "crop_path", "crop_file", "crop_image", "image", "template"),
        )
        screenshot_path = pick_image_for_event(
            trace,
            event,
            ordinal,
            screenshot_files,
            (
                "screenshot",
                "screenshot_path",
                "before_screenshot",
                "before_image",
                "screenshot_before",
                "image_before",
            ),
        )

        element_id = make_element_id(ordinal)
        roi = default_roi(point, crop_path)
        rect = extract_window_rect(event)

        recognizers: List[Dict[str, Any]] = []
        if crop_path is not None:
            recognizers.append(
                {
                    "type": "template",
                    "image": relpath(crop_path, trace),
                    "threshold": 0.82,
                    "roi": roi,
                    "note": "P1-B auto candidate from click crop; adjust threshold/ROI manually if needed.",
                }
            )
        else:
            warnings.append(f"{element_id}: no crop image found; template recognizer skipped")

        fixed_point: Dict[str, Any] = {"type": "fixed_point"}
        if point:
            if "window_x" in point and "window_y" in point:
                fixed_point.update({"coordinate": "window", "x": point["window_x"], "y": point["window_y"]})
            elif "screen_x" in point and "screen_y" in point:
                fixed_point.update({"coordinate": "screen", "x": point["screen_x"], "y": point["screen_y"]})
            else:
                fixed_point.update({"coordinate": "unknown"})
        else:
            fixed_point.update({"coordinate": "unknown"})
        recognizers.append(fixed_point)

        element: Dict[str, Any] = {
            "id": element_id,
            "name": "",
            "kind": "button",
            "action": "click",
            "source_event_index": ordinal,
            "source_event_line": event.get("_line_no"),
            "crop": relpath(crop_path, trace),
            "screenshot": relpath(screenshot_path, trace),
            "roi": roi,
            "point": point or {},
            "window_title": event.get("window_title") or event.get("title") or "",
            "window_rect": list(rect) if rect else None,
            "recognizers": recognizers,
            "annotation_note": "请人工改 id/name/kind/action/roi；不确定时保留 fixed_point 兜底。",
        }
        elements.append(element)

        step_links.append(
            {
                "step_index": ordinal,
                "source_event_line": event.get("_line_no"),
                "suggested_element_id": element_id,
                "action": "click",
            }
        )

    payload = {
        "schema": "autotaskstudio.p1b.elements_candidates.v1",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "trace": str(trace),
        "source": {
            "events_jsonl": "events.jsonl",
            "click_event_count": len(click_events),
            "crop_count": len(crop_files),
            "screenshot_count": len(screenshot_files),
        },
        "annotation_instructions": [
            "复制 elements_candidates.json 为 elements_annotated.json。",
            "人工修改每个元素的 id/name/kind/action/roi。",
            "template 是图片模板候选；fixed_point 是固定点兜底。",
            "本阶段不要生成 Maa Pipeline，只生成 elements.json 和 steps_p1b.json。",
        ],
        "elements": elements,
        "step_links": step_links,
        "warnings": warnings,
    }
    return payload


def render_review_html(trace: Path, payload: Dict[str, Any]) -> str:
    rows = []
    for el in payload.get("elements", []):
        crop = el.get("crop")
        screenshot = el.get("screenshot")
        recognizers = json.dumps(el.get("recognizers", []), ensure_ascii=False, indent=2)
        point = json.dumps(el.get("point", {}), ensure_ascii=False)
        roi = json.dumps(el.get("roi", []), ensure_ascii=False)
        crop_html = (
            f'<a href="../{html_escape(crop)}" target="_blank">'
            f'<img class="crop" src="../{html_escape(crop)}" alt="crop"></a>'
            if crop else '<span class="missing">No crop</span>'
        )
        screenshot_html = (
            f'<a href="../{html_escape(screenshot)}" target="_blank">{html_escape(screenshot)}</a>'
            if screenshot else '<span class="missing">No screenshot</span>'
        )
        rows.append(f"""
        <section class="card">
          <div class="left">{crop_html}</div>
          <div class="right">
            <h2>{html_escape(el.get("id"))}</h2>
            <p><b>name:</b> {html_escape(el.get("name")) or "<span class='todo'>待填写</span>"}</p>
            <p><b>kind/action:</b> {html_escape(el.get("kind"))} / {html_escape(el.get("action"))}</p>
            <p><b>source_event_index:</b> {html_escape(el.get("source_event_index"))}</p>
            <p><b>point:</b> <code>{html_escape(point)}</code></p>
            <p><b>roi:</b> <code>{html_escape(roi)}</code></p>
            <p><b>screenshot:</b> {screenshot_html}</p>
            <details>
              <summary>recognizers</summary>
              <pre>{html_escape(recognizers)}</pre>
            </details>
          </div>
        </section>
        """)

    warnings = payload.get("warnings") or []
    warnings_html = ""
    if warnings:
        warnings_html = "<h2>Warnings</h2><ul>" + "".join(f"<li>{html_escape(w)}</li>" for w in warnings) + "</ul>"

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>P1-B Review - {html_escape(trace.name)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 24px; line-height: 1.45; }}
    code, pre {{ font-family: Consolas, Menlo, monospace; }}
    .card {{ display: flex; gap: 18px; border: 1px solid #ddd; border-radius: 10px; padding: 14px; margin: 16px 0; }}
    .left {{ width: 240px; flex: 0 0 240px; }}
    .right {{ flex: 1; min-width: 0; }}
    .crop {{ max-width: 220px; max-height: 180px; border: 1px solid #aaa; image-rendering: auto; }}
    .missing {{ color: #a00; }}
    .todo {{ color: #b06b00; }}
    pre {{ background: #f7f7f7; padding: 10px; overflow: auto; }}
  </style>
</head>
<body>
  <h1>P1-B Review: {html_escape(trace.name)}</h1>
  <p>这个页面只用于人工查看 crop 和候选元素。请复制 <code>elements_candidates.json</code> 为 <code>elements_annotated.json</code> 后再手动改标注。</p>
  <p><b>Trace:</b> {html_escape(str(trace))}</p>
  <p><b>Click events:</b> {html_escape(payload.get("source", {}).get("click_event_count"))}</p>
  {warnings_html}
  {''.join(rows)}
</body>
</html>
"""


def render_report(payload: Dict[str, Any]) -> str:
    source = payload.get("source", {})
    lines = [
        "# P1-B Candidate Report",
        "",
        f"- Generated at: {payload.get('generated_at')}",
        f"- Trace: `{payload.get('trace')}`",
        f"- Click events: {source.get('click_event_count')}",
        f"- Crops: {source.get('crop_count')}",
        f"- Screenshots: {source.get('screenshot_count')}",
        "",
        "## Next",
        "",
        "1. Copy `elements_candidates.json` to `elements_annotated.json`.",
        "2. Edit `id`, `name`, `kind`, `action`, and `roi` manually.",
        "3. Run `p1b_finalize_annotations.py`.",
        "4. Run `p1b_validate.py`.",
        "",
    ]
    warnings = payload.get("warnings") or []
    if warnings:
        lines += ["## Warnings", ""]
        lines += [f"- {w}" for w in warnings]
        lines += [""]
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build P1-B element candidates from an existing trace.")
    parser.add_argument("--trace", required=True, help="Path to trace folder, for example .\\traces\\trace_20260602_201145")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing P1-B generated files.")
    args = parser.parse_args(argv)

    trace = Path(args.trace).resolve()
    if not trace.exists():
        print(f"[ERROR] Trace folder does not exist: {trace}", file=sys.stderr)
        return 2
    if not (trace / "events.jsonl").exists():
        print(f"[ERROR] events.jsonl not found in trace: {trace}", file=sys.stderr)
        return 2

    out_dir = trace / "p1b"
    out_dir.mkdir(parents=True, exist_ok=True)

    candidates_path = out_dir / "elements_candidates.json"
    review_path = out_dir / "review.html"
    report_path = out_dir / "p1b_report.md"

    if not args.overwrite:
        for path in (candidates_path, review_path, report_path):
            if path.exists():
                print(f"[ERROR] Refusing to overwrite existing file: {path}")
                print("        Re-run with --overwrite if you intentionally want to regenerate.")
                return 3

    payload = build_candidates(trace)
    write_json(candidates_path, payload)
    write_text(review_path, render_review_html(trace, payload))
    write_text(report_path, render_report(payload))

    print("[OK] P1-B candidates generated")
    print(f"Trace: {trace}")
    print(f"Candidates: {candidates_path}")
    print(f"Review HTML: {review_path}")
    print(f"Report: {report_path}")
    print("")
    print("Next:")
    print(f"  Copy {candidates_path.name} to elements_annotated.json")
    print("  Edit id/name/kind/action/roi manually")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
