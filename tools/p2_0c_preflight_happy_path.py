#!/usr/bin/env python3
"""
AutoTaskStudio P2-0c preflight helper.

Purpose:
- Inspect the P2-0b exported minimal Maa project skeleton.
- Generate a P2-0c risk-boundary / happy-path replay plan.
- Produce machine-readable and human-readable reports.

Safety boundary:
- This script does NOT run MaaPiCli.
- This script does NOT click any real window.
- This script does NOT perform UI validation.
- This script only reads files and writes reports under the trace output directory.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

METADATA_KEYS = {"$schema", "schema", "metadata", "meta", "_meta", "__meta", "version", "comment", "comments"}
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str


@dataclass
class PreflightSummary:
    current_phase: str
    current_work_package: str
    current_subsection: str
    tool_version: str
    ran_maapicli: bool
    ran_real_maa: bool
    did_ui_validation: bool
    project_root: str
    trace_dir: str
    p2_0b_dir: str
    maa_project_dir: str
    output_dir: str
    status: str
    blocking_errors: List[str]
    warnings: List[str]
    pipeline_nodes: List[str]
    image_references: List[str]
    existing_image_references: List[str]
    missing_image_references: List[str]
    checks: List[CheckResult]


def load_json(path: Path) -> Tuple[Optional[Any], Optional[str]]:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f), None
    except Exception as exc:  # noqa: BLE001 - report user-facing error
        return None, f"{type(exc).__name__}: {exc}"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def add_check(checks: List[CheckResult], name: str, ok: bool, detail: str, warnings: List[str], errors: List[str], *, warning: bool = False) -> None:
    if ok:
        checks.append(CheckResult(name=name, status="pass", detail=detail))
    elif warning:
        checks.append(CheckResult(name=name, status="warning", detail=detail))
        warnings.append(f"{name}: {detail}")
    else:
        checks.append(CheckResult(name=name, status="fail", detail=detail))
        errors.append(f"{name}: {detail}")


def iter_strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from iter_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from iter_strings(v)


def normalize_image_reference(s: str) -> Optional[str]:
    text = s.strip().replace("\\", "/")
    lower = text.lower()
    if not lower.endswith(IMAGE_EXTS):
        return None

    # Common Maa-style values can be either "ats_templates/x.png" or
    # "resource/image/ats_templates/x.png". Normalize to a path relative to resource/image.
    marker = "resource/image/"
    if marker in lower:
        idx = lower.index(marker) + len(marker)
        return text[idx:]

    marker2 = "image/"
    if marker2 in lower:
        idx = lower.index(marker2) + len(marker2)
        return text[idx:]

    return text.lstrip("/")


def collect_image_refs(pipeline: Dict[str, Any]) -> List[str]:
    refs: List[str] = []
    for s in iter_strings(pipeline):
        ref = normalize_image_reference(s)
        if ref and ref not in refs:
            refs.append(ref)
    return refs


def pipeline_nodes(pipeline: Any) -> Tuple[List[str], List[str]]:
    if not isinstance(pipeline, dict):
        return [], ["pipeline root is not a JSON object"]
    nodes: List[str] = []
    bad: List[str] = []
    for key, value in pipeline.items():
        if key in METADATA_KEYS or str(key).startswith("_"):
            continue
        if isinstance(value, dict):
            nodes.append(str(key))
        else:
            bad.append(str(key))
    return nodes, bad


def contains_value(obj: Any, target: str) -> bool:
    if obj == target:
        return True
    if isinstance(obj, dict):
        return any(contains_value(v, target) for v in obj.values())
    if isinstance(obj, list):
        return any(contains_value(v, target) for v in obj)
    return False


def find_probable_resource_path(interface: Any) -> Optional[str]:
    candidates: List[str] = []
    for s in iter_strings(interface):
        normalized = s.replace("\\", "/").strip("/")
        if normalized == "resource" or normalized.endswith("/resource"):
            candidates.append(s)
    return candidates[0] if candidates else None


def write_json(path: Path, data: Any) -> None:
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def write_markdown(path: Path, summary: PreflightSummary) -> None:
    ensure_dir(path.parent)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    checks_md = "\n".join(f"- `{c.status}` **{c.name}**：{c.detail}" for c in summary.checks)
    errors_md = "\n".join(f"- {e}" for e in summary.blocking_errors) or "- none"
    warnings_md = "\n".join(f"- {w}" for w in summary.warnings) or "- none"
    nodes_md = "\n".join(f"- `{n}`" for n in summary.pipeline_nodes) or "- none"
    images_md = "\n".join(f"- `{r}`" for r in summary.image_references) or "- none"
    missing_md = "\n".join(f"- `{r}`" for r in summary.missing_image_references) or "- none"

    text = f"""# P2-0c Happy Path Replay Preflight Report

Generated at: {now}

## Current scope

- 当前阶段：{summary.current_phase}
- 当前工作包：{summary.current_work_package}
- 当前小节：{summary.current_subsection}
- 工具版本：{summary.tool_version}

## Safety boundary

- ran MaaPiCli: `{str(summary.ran_maapicli).lower()}`
- ran real Maa: `{str(summary.ran_real_maa).lower()}`
- did UI validation: `{str(summary.did_ui_validation).lower()}`

This tool only performed file-level checks and report generation. It did **not** start MaaPiCli, did **not** click any real window, and did **not** validate UI behavior.

## Paths

- Project root: `{summary.project_root}`
- Trace dir: `{summary.trace_dir}`
- P2-0b dir: `{summary.p2_0b_dir}`
- Maa project dir: `{summary.maa_project_dir}`
- Output dir: `{summary.output_dir}`

## Result

Status: **{summary.status}**

### Blocking errors

{errors_md}

### Warnings

{warnings_md}

## Checks

{checks_md}

## Pipeline nodes

{nodes_md}

## Image references

{images_md}

### Missing image references

{missing_md}

## Human-readable P2-0c risk boundary

Before any real MaaPiCli run, confirm these items manually:

1. The target window and environment are intentionally prepared by the user.
2. The replay target is a low-risk happy path, not a daily reward, purchase, account, login, ad, or irreversible action.
3. The user has approved whether the run may click a real window.
4. The timeout is short and bounded.
5. The expected log file location is known.
6. Success will be judged by MaaFramework log evidence, not only stdout.
7. Failure will not be treated as a reason to immediately add AI repair or complex state machines.

## Recommended next discussion

If this preflight report is `pass`, the next step is not automatic execution. The next step is to discuss the P2-0c run boundary:

- Which exact trace/project will be used?
- Which exact app/window will be open?
- Will the user run it manually, or explicitly permit Codex to run a command?
- What is the maximum timeout?
- What log snippet should be collected after the run?
- What counts as success for this happy path?

"""
    path.write_text(text, encoding="utf-8", newline="\n")


def resolve_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="P2-0c happy path replay preflight report generator. Does not run MaaPiCli or UI.")
    parser.add_argument("--project-root", default=".", help="AutoTaskStudio project root. Default: current directory.")
    parser.add_argument("--trace-dir", default=str(Path("traces") / "trace_20260602_215943"), help="Trace directory. Default: traces/trace_20260602_215943")
    parser.add_argument("--p2-0b-dir", default=None, help="Optional explicit P2-0b output directory. Default: <trace-dir>/p2_0b")
    parser.add_argument("--output-dir", default=None, help="Optional output directory. Default: <trace-dir>/p2_0c")
    parser.add_argument("--expected-entry", default="ATS_Start", help="Expected Maa task/pipeline entry. Default: ATS_Start")
    return parser.parse_args()


def main() -> int:
    args = resolve_args()
    project_root = Path(args.project_root).resolve()
    trace_dir = (project_root / args.trace_dir).resolve() if not Path(args.trace_dir).is_absolute() else Path(args.trace_dir).resolve()
    p2_0b_dir = (Path(args.p2_0b_dir).resolve() if args.p2_0b_dir else trace_dir / "p2_0b")
    output_dir = (Path(args.output_dir).resolve() if args.output_dir else trace_dir / "p2_0c")
    maa_project_dir = p2_0b_dir / "maa_project"
    interface_path = maa_project_dir / "interface.json"
    main_path = maa_project_dir / "resource" / "pipeline" / "main.json"
    image_dir = maa_project_dir / "resource" / "image"
    export_report_path = p2_0b_dir / "maa_project_export_report.md"

    checks: List[CheckResult] = []
    errors: List[str] = []
    warnings: List[str] = []

    add_check(checks, "project_root_exists", project_root.exists(), str(project_root), warnings, errors)
    add_check(checks, "trace_dir_exists", trace_dir.exists(), str(trace_dir), warnings, errors)
    add_check(checks, "p2_0b_dir_exists", p2_0b_dir.exists(), str(p2_0b_dir), warnings, errors)
    add_check(checks, "maa_project_dir_exists", maa_project_dir.exists(), str(maa_project_dir), warnings, errors)
    add_check(checks, "interface_json_exists", interface_path.exists(), str(interface_path), warnings, errors)
    add_check(checks, "main_json_exists", main_path.exists(), str(main_path), warnings, errors)
    add_check(checks, "resource_image_dir_exists", image_dir.exists(), str(image_dir), warnings, errors)
    add_check(checks, "p2_0b_export_report_exists", export_report_path.exists(), str(export_report_path), warnings, errors, warning=True)

    interface_data: Any = None
    main_data: Any = None

    if interface_path.exists():
        interface_data, err = load_json(interface_path)
        add_check(checks, "interface_json_valid", err is None, "valid JSON" if err is None else err, warnings, errors)
    if main_path.exists():
        main_data, err = load_json(main_path)
        add_check(checks, "main_json_valid", err is None, "valid JSON" if err is None else err, warnings, errors)

    if interface_data is not None:
        resource_path = find_probable_resource_path(interface_data)
        add_check(
            checks,
            "interface_resource_path_mentions_resource",
            resource_path is not None,
            f"found {resource_path!r}" if resource_path else "could not find a resource path string",
            warnings,
            errors,
            warning=True,
        )
        add_check(
            checks,
            "interface_mentions_expected_entry",
            contains_value(interface_data, args.expected_entry),
            f"found {args.expected_entry!r}" if contains_value(interface_data, args.expected_entry) else f"did not find {args.expected_entry!r}",
            warnings,
            errors,
        )

    nodes: List[str] = []
    bad_nodes: List[str] = []
    refs: List[str] = []
    existing_refs: List[str] = []
    missing_refs: List[str] = []

    if main_data is not None:
        nodes, bad_nodes = pipeline_nodes(main_data)
        add_check(
            checks,
            "pipeline_nodes_are_objects",
            not bad_nodes,
            "all non-metadata top-level nodes are objects" if not bad_nodes else f"non-object node candidates: {bad_nodes}",
            warnings,
            errors,
        )
        add_check(
            checks,
            "pipeline_contains_expected_entry",
            args.expected_entry in nodes,
            f"found {args.expected_entry!r}" if args.expected_entry in nodes else f"nodes: {nodes}",
            warnings,
            errors,
        )
        refs = collect_image_refs(main_data)
        if image_dir.exists():
            for ref in refs:
                if (image_dir / ref).exists():
                    existing_refs.append(ref)
                else:
                    missing_refs.append(ref)
        add_check(
            checks,
            "pipeline_image_references_exist",
            not missing_refs,
            "all image refs exist" if not missing_refs else f"missing: {missing_refs}",
            warnings,
            errors,
        )

    if export_report_path.exists():
        report_text = export_report_path.read_text(encoding="utf-8", errors="replace")
        lower = report_text.lower()
        for needle in ["ran maapicli", "ran real maa", "did ui validation"]:
            add_check(
                checks,
                f"export_report_mentions_{needle.replace(' ', '_')}",
                needle in lower,
                f"mentions {needle}" if needle in lower else f"does not mention {needle}",
                warnings,
                errors,
                warning=True,
            )

    status = "pass" if not errors else "fail"
    summary = PreflightSummary(
        current_phase="P2",
        current_work_package="P2-0",
        current_subsection="P2-0c preflight / risk-boundary planning",
        tool_version="p2_0c_preflight_happy_path v0.1.0",
        ran_maapicli=False,
        ran_real_maa=False,
        did_ui_validation=False,
        project_root=str(project_root),
        trace_dir=str(trace_dir),
        p2_0b_dir=str(p2_0b_dir),
        maa_project_dir=str(maa_project_dir),
        output_dir=str(output_dir),
        status=status,
        blocking_errors=errors,
        warnings=warnings,
        pipeline_nodes=nodes,
        image_references=refs,
        existing_image_references=existing_refs,
        missing_image_references=missing_refs,
        checks=checks,
    )

    ensure_dir(output_dir)
    write_json(output_dir / "p2_0c_preflight_report.json", asdict(summary))
    write_markdown(output_dir / "p2_0c_replay_plan.md", summary)

    print(f"[P2-0c preflight] status: {status}")
    print(f"[P2-0c preflight] ran MaaPiCli: no")
    print(f"[P2-0c preflight] ran real Maa: no")
    print(f"[P2-0c preflight] did UI validation: no")
    print(f"[P2-0c preflight] report: {output_dir / 'p2_0c_preflight_report.json'}")
    print(f"[P2-0c preflight] plan:   {output_dir / 'p2_0c_replay_plan.md'}")
    if errors:
        print("[P2-0c preflight] blocking errors:")
        for err in errors:
            print(f"  - {err}")
    if warnings:
        print("[P2-0c preflight] warnings:")
        for warn in warnings:
            print(f"  - {warn}")
    return 0 if status == "pass" else 2


if __name__ == "__main__":
    sys.exit(main())
