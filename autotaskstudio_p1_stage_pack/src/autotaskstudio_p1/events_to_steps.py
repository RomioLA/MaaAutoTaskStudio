# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
from pathlib import Path

from .trace_io import read_jsonl, write_json


def event_to_step(event: dict) -> dict:
    idx = int(event.get("index", 0))
    rel_xy = event.get("window_relative_xy", [0, 0])
    crop = event.get("crop", "")
    crop_box = event.get("crop_box_in_window", None)

    step = {
        "id": f"step_{idx:04d}",
        "type": "click",
        "name": f"Click recorded point {idx}",
        "target": {
            "suggested_element_id": f"element_click_{idx:04d}",
            "window_relative_xy": rel_xy,
            "crop": crop,
            "recognition_candidates": [
                {
                    "type": "template",
                    "image": crop,
                    "threshold": 0.82,
                    "note": "P1 draft only. Need later verification.",
                },
                {
                    "type": "fixed_point",
                    "window_relative_xy": rel_xy,
                    "note": "Fallback only. Prefer template/OCR after validation.",
                },
            ],
        },
        "source_event_index": idx,
        "source_event_time": event.get("time"),
        "notes": [
            "Generated from events.jsonl by P1 draft converter.",
            "Human should rename this step and confirm recognizer.",
        ],
    }

    if crop_box:
        step["target"]["crop_box_in_window"] = crop_box

    return step


def generate_steps(trace_dir: Path) -> dict:
    events_path = trace_dir / "events.jsonl"
    events = read_jsonl(events_path)
    click_events = [e for e in events if e.get("type") == "mouse_click"]

    steps = [event_to_step(e) for e in click_events]

    return {
        "version": 1,
        "kind": "autotaskstudio.steps",
        "source_trace": trace_dir.name,
        "generated_by": "autotaskstudio_p1.events_to_steps",
        "steps": steps,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace-dir", required=True)
    parser.add_argument("--output", default="steps.json")
    args = parser.parse_args()

    trace_dir = Path(args.trace_dir)
    out = trace_dir / args.output
    steps_doc = generate_steps(trace_dir)
    write_json(out, steps_doc)
    print(f"[OK] steps written: {out}")
    print(f"[OK] step count: {len(steps_doc['steps'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
