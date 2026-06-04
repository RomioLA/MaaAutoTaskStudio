#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate P1-B outputs.

Usage from project root:
  python .\tools\p1b_validate.py --trace ".\traces\trace_20260602_201145"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

from p1b_common import normalize_elements_payload, read_json, validate_roi


def fail(errors: List[str], warnings: List[str]) -> int:
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}", file=sys.stderr)
    print(f"[FAIL] P1-B validation failed: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1


def validate(trace: Path) -> int:
    errors: List[str] = []
    warnings: List[str] = []

    p1b = trace / "p1b"
    elements_path = p1b / "elements.json"
    steps_path = p1b / "steps_p1b.json"

    if not trace.exists():
        errors.append(f"trace folder does not exist: {trace}")
        return fail(errors, warnings)

    if not elements_path.exists():
        errors.append(f"elements.json does not exist: {elements_path}")
    if not steps_path.exists():
        errors.append(f"steps_p1b.json does not exist: {steps_path}")

    if errors:
        return fail(errors, warnings)

    elements_payload = read_json(elements_path)
    steps_payload = read_json(steps_path)
    elements = normalize_elements_payload(elements_payload)

    ids: Set[str] = set()
    for idx, element in enumerate(elements, 1):
        prefix = f"element #{idx}"
        element_id = element.get("id")
        if not isinstance(element_id, str) or not element_id.strip():
            errors.append(f"{prefix}: missing id")
        elif element_id in ids:
            errors.append(f"{prefix}: duplicate id '{element_id}'")
        else:
            ids.add(element_id)

        for key in ("name", "kind", "action"):
            if key not in element:
                errors.append(f"{prefix} {element_id}: missing {key}")
            elif key == "name" and not str(element.get(key, "")).strip():
                warnings.append(f"{prefix} {element_id}: name is empty; better fill it manually")

        roi = element.get("roi")
        if not validate_roi(roi):
            errors.append(f"{prefix} {element_id}: roi must be [x, y, w, h] with positive w/h")

        recognizers = element.get("recognizers")
        if not isinstance(recognizers, list) or not recognizers:
            errors.append(f"{prefix} {element_id}: recognizers must be a non-empty list")
        else:
            has_template = False
            has_fixed = False
            for ridx, rec in enumerate(recognizers, 1):
                if not isinstance(rec, dict):
                    errors.append(f"{prefix} {element_id}: recognizer #{ridx} is not an object")
                    continue
                rtype = rec.get("type")
                if rtype == "template":
                    has_template = True
                    image = rec.get("image")
                    if not isinstance(image, str) or not image:
                        errors.append(f"{prefix} {element_id}: template recognizer missing image")
                    else:
                        image_path = trace / image
                        if not image_path.exists():
                            errors.append(f"{prefix} {element_id}: template image does not exist: {image}")
                if rtype == "fixed_point":
                    has_fixed = True
                    if not isinstance(rec.get("x"), int) or not isinstance(rec.get("y"), int):
                        warnings.append(f"{prefix} {element_id}: fixed_point has no integer x/y")
            if not (has_template or has_fixed):
                errors.append(f"{prefix} {element_id}: must have at least template or fixed_point recognizer")

        crop = element.get("crop")
        if isinstance(crop, str) and crop:
            if not (trace / crop).exists():
                errors.append(f"{prefix} {element_id}: crop path does not exist: {crop}")
        else:
            warnings.append(f"{prefix} {element_id}: crop is empty")

    if isinstance(steps_payload, dict) and isinstance(steps_payload.get("steps"), list):
        steps = steps_payload["steps"]
    elif isinstance(steps_payload, list):
        steps = steps_payload
    else:
        errors.append("steps_p1b.json must be a list or an object with a 'steps' list")
        steps = []

    for idx, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            errors.append(f"step #{idx}: step is not an object")
            continue
        element_id = step.get("element_id")
        if not isinstance(element_id, str) or not element_id:
            errors.append(f"step #{idx}: missing element_id")
        elif element_id not in ids:
            errors.append(f"step #{idx}: unknown element_id '{element_id}'")

    if errors:
        return fail(errors, warnings)

    for w in warnings:
        print(f"[WARN] {w}")
    print("[OK] elements.json exists")
    print("[OK] steps_p1b.json exists")
    print("[OK] every step has a valid element_id")
    print("[OK] every element has template or fixed_point")
    print("[OK] crop/template paths checked")
    print("[OK] roi format valid")
    print(f"[OK] P1-B validation passed: {len(elements)} element(s), {len(steps)} step(s), {len(warnings)} warning(s)")
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate P1-B outputs.")
    parser.add_argument("--trace", required=True, help="Path to trace folder")
    args = parser.parse_args(argv)
    return validate(Path(args.trace).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
