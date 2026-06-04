#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoTaskStudio P2-0b: Maa project skeleton exporter.

Current stage: P2
Current work package: P2-0 - Maa Pipeline draft export / minimal replay route
Current subsection: P2-0b - Maa project skeleton export
Code package version: v0.1.1

Plain-language purpose:
    Put the P2-0a Maa Pipeline draft into a minimal Maa-like project folder:
      interface.json
      resource/pipeline/main.json
      resource/image/
      maa_project_export_report.md

Important boundaries:
    - Does NOT run MaaPiCli.
    - Does NOT click real windows.
    - Does NOT do UI validation.
    - Does NOT try to prove the exported project can run.
    - This is a file-level skeleton exporter only.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple


VERSION = "0.1.1"
TOOL_NAME = "p2_0b_project_skeleton_exporter"


class ExportError(RuntimeError):
    """Raised when a file-level export cannot continue."""


def _read_json(path: Path) -> Any:
    if not path.exists():
        raise ExportError(f"Missing required JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ExportError(f"Invalid JSON in {path}: {exc}") from exc


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _safe_name(value: str, fallback: str) -> str:
    raw = (value or "").strip() or fallback
    # Keep names readable but filesystem/Maa-friendly.
    raw = re.sub(r"\s+", "_", raw)
    raw = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff]", "_", raw)
    raw = re.sub(r"_+", "_", raw).strip("_")
    return raw or fallback


def _looks_like_pipeline_dict(data: Any) -> bool:
    return isinstance(data, dict) and bool(data) and all(isinstance(k, str) for k in data.keys())


def _extract_pipeline(draft: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Accept several possible P2-0a draft shapes and return pipeline nodes + metadata.

    P2-0a may write Maa-ish drafts with metadata keys such as ``$schema`` at the
    top level. Those keys are useful for humans/tools, but they are not Maa
    pipeline nodes. P2-0b must skip them before writing resource/pipeline/main.json.
    """
    if not isinstance(draft, dict):
        raise ExportError("maa_pipeline_draft.json root must be an object.")

    metadata: Dict[str, Any] = {}
    pipeline: Any = None

    # Preferred shape if P2-0a already stores a dedicated node map.
    for key in ("pipeline", "nodes", "tasks"):
        if isinstance(draft.get(key), dict):
            pipeline = draft[key]
            metadata = {k: v for k, v in draft.items() if k != key}
            break

    # Fallback: treat the whole object as a Maa node map, but remove known
    # metadata/documentation keys first. This fixes drafts that contain top-level
    # keys such as "$schema" alongside real Maa nodes like "ATS_Start".
    if pipeline is None:
        metadata_keys = {
            "$schema",
            "schema",
            "metadata",
            "meta",
            "tool",
            "version",
            "stage",
            "work_package",
            "subsection",
            "generated_at",
            "source",
            "inputs",
            "outputs",
            "summary",
            "unsupported_steps",
            "unsupported",
            "warnings",
            "errors",
            "boundaries",
            "notes",
        }
        metadata = {k: v for k, v in draft.items() if k in metadata_keys or k.startswith("$")}
        pipeline = {k: v for k, v in draft.items() if k not in metadata and not k.startswith("$")}

    if not _looks_like_pipeline_dict(pipeline):
        raise ExportError("Cannot find a valid pipeline node map in maa_pipeline_draft.json.")

    # Ensure every remaining node value is an object; this keeps main.json structurally sane.
    bad = [name for name, node in pipeline.items() if not isinstance(node, dict)]
    if bad:
        raise ExportError(
            "Pipeline node(s) are not objects after skipping known metadata keys: "
            f"{bad[:10]}"
        )

    return dict(pipeline), metadata


def _walk_values(obj: Any) -> Iterable[Any]:
    if isinstance(obj, dict):
        for value in obj.values():
            yield value
            yield from _walk_values(value)
    elif isinstance(obj, list):
        for value in obj:
            yield value
            yield from _walk_values(value)


def _collect_template_values(obj: Any) -> List[str]:
    found: List[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "template":
                    if isinstance(value, str):
                        found.append(value)
                    elif isinstance(value, list):
                        found.extend([x for x in value if isinstance(x, str)])
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(obj)

    # Preserve order, remove duplicates.
    unique: List[str] = []
    seen = set()
    for item in found:
        normalized = item.replace("\\", "/").strip()
        if normalized and normalized not in seen:
            unique.append(normalized)
            seen.add(normalized)
    return unique


def _resolve_source_template(template: str, trace_dir: Path, project_root: Path) -> Path | None:
    """Try common trace/project-relative locations for a template path."""
    p = Path(template)

    candidates: List[Path] = []
    if p.is_absolute():
        candidates.append(p)
    else:
        candidates.extend(
            [
                trace_dir / p,
                trace_dir / "p1b" / p,
                trace_dir / "p2_0a" / p,
                trace_dir / "crops" / p.name,
                trace_dir / "screenshots" / p.name,
                project_root / p,
                project_root / "assets" / "resource" / "image" / p,
            ]
        )

    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate
    return None


def _rewrite_template_values(obj: Any, mapping: Dict[str, str]) -> Any:
    """Return a deep-ish rewritten copy with template paths mapped to resource/image paths."""
    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for key, value in obj.items():
            if key == "template":
                if isinstance(value, str):
                    out[key] = mapping.get(value.replace("\\", "/").strip(), value)
                elif isinstance(value, list):
                    out[key] = [
                        mapping.get(x.replace("\\", "/").strip(), x) if isinstance(x, str) else x
                        for x in value
                    ]
                else:
                    out[key] = value
            else:
                out[key] = _rewrite_template_values(value, mapping)
        return out
    if isinstance(obj, list):
        return [_rewrite_template_values(item, mapping) for item in obj]
    return obj


def _copy_templates_and_rewrite(
    pipeline: Dict[str, Any],
    trace_dir: Path,
    project_root: Path,
    image_dir: Path,
) -> Tuple[Dict[str, Any], List[Dict[str, str]], List[str]]:
    template_values = _collect_template_values(pipeline)
    copied: List[Dict[str, str]] = []
    warnings: List[str] = []
    mapping: Dict[str, str] = {}

    target_subdir = image_dir / "ats_templates"
    target_subdir.mkdir(parents=True, exist_ok=True)

    for idx, template in enumerate(template_values, start=1):
        src = _resolve_source_template(template, trace_dir, project_root)
        original_key = template.replace("\\", "/").strip()

        if src is None:
            warnings.append(f"Template source not found; kept original path: {template}")
            continue

        suffix = src.suffix or ".png"
        safe_stem = _safe_name(src.stem, f"template_{idx:03d}")
        target_name = f"{idx:03d}_{safe_stem}{suffix}"
        dst = target_subdir / target_name

        # Avoid accidental overwrite in rare duplicate-name cases.
        counter = 2
        while dst.exists():
            dst = target_subdir / f"{idx:03d}_{safe_stem}_{counter}{suffix}"
            counter += 1

        shutil.copy2(src, dst)
        maa_relative = f"ats_templates/{dst.name}"
        mapping[original_key] = maa_relative
        copied.append(
            {
                "original_template": template,
                "source": str(src),
                "target": str(dst),
                "maa_template": maa_relative,
            }
        )

    rewritten = _rewrite_template_values(pipeline, mapping)
    return rewritten, copied, warnings


def _build_interface_json(
    project_name: str,
    project_label: str,
    task_entry: str,
    github: str | None,
) -> Dict[str, Any]:
    interface: Dict[str, Any] = {
        "interface_version": 2,
        "name": project_name,
        "label": project_label,
        "title": project_label,
        "version": f"0.1.0-p2-0b",
        "description": (
            "AutoTaskStudio P2-0b generated Maa project skeleton. "
            "File-level export only; not validated by MaaPiCli yet."
        ),
        "controller": [
            {
                "name": "Win32_Window_Placeholder",
                "label": "Win32 Window Placeholder",
                "description": (
                    "Placeholder controller for the generated skeleton. "
                    "Review window_regex and permissions before any real run."
                ),
                "type": "Win32",
                "permission_required": True,
                "win32": {
                    "window_regex": ".*",
                    "screencap": "DXGI_DesktopDup_Window",
                },
            }
        ],
        "resource": [
            {
                "name": "DefaultResource",
                "label": "Default Resource",
                "description": "Generated resource folder containing pipeline and copied template images.",
                "path": ["resource"],
                "controller": ["Win32_Window_Placeholder"],
            }
        ],
        "task": [
            {
                "name": "Main",
                "label": "AutoTaskStudio Draft Main",
                "entry": task_entry,
                "default_check": True,
                "resource": ["DefaultResource"],
                "controller": ["Win32_Window_Placeholder"],
                "description": "Generated draft entry. Do not treat as runtime-validated until P2-0c.",
            }
        ],
    }
    if github:
        interface["github"] = github
    return interface


def _pick_entry_node(pipeline: Dict[str, Any]) -> str:
    if "ATS_Start" in pipeline:
        return "ATS_Start"
    # Otherwise choose first key by insertion order.
    return next(iter(pipeline.keys()))


def _render_report(
    trace_dir: Path,
    output_root: Path,
    interface_path: Path,
    pipeline_path: Path,
    copied_templates: List[Dict[str, str]],
    warnings: List[str],
    pipeline_node_count: int,
    entry_node: str,
    p2a_draft_path: Path,
    p2a_report_path: Path,
    project_name: str,
) -> str:
    status = "pass" if pipeline_node_count > 0 else "error"
    warn_lines = "\n".join(f"- {w}" for w in warnings) if warnings else "- none"
    template_lines = (
        "\n".join(
            f"- `{item['original_template']}` -> `{Path(item['target']).relative_to(output_root)}`"
            for item in copied_templates
        )
        if copied_templates
        else "- none"
    )

    return f"""# P2-0b Maa Project Skeleton Export Report

## Status

- status: `{status}`
- stage: `P2`
- work package: `P2-0`
- subsection: `P2-0b: Maa project skeleton export`
- code package version: `v{VERSION}`
- plain language: Puts the P2-0a pipeline draft into a minimal Maa project folder. It does not run Maa.

## Inputs

- trace: `{trace_dir}`
- P2-0a pipeline draft: `{p2a_draft_path}`
- P2-0a report: `{p2a_report_path}`

## Outputs

- project root: `{output_root}`
- interface.json: `{interface_path}`
- pipeline main.json: `{pipeline_path}`
- copied template image count: `{len(copied_templates)}`

## Generated Maa Project Skeleton

```text
{output_root.name}/
  interface.json
  resource/
    pipeline/
      main.json
    image/
      ats_templates/
```

## Pipeline Summary

- project name: `{project_name}`
- entry node: `{entry_node}`
- pipeline node count: `{pipeline_node_count}`

## Template Copy Summary

{template_lines}

## Warnings

{warn_lines}

## Boundaries

- generated interface.json: yes
- generated resource/pipeline/main.json: yes
- generated resource/image folder: yes
- generated complete production-ready Maa project: no
- ran MaaPiCli: no
- ran real Maa: no
- clicked real window: no
- did UI validation: no
- handled failures / screenshots / logs: no

## Recommendation

This output is suitable for P2-0b file-level review.

Next step after review:
- P2-0b Output Review.
- If accepted, move to P2-0c planning: MaaPiCli happy path replay.
- Do not run real Maa until the user explicitly approves the P2-0c risk boundary.
"""


def export_project_skeleton(args: argparse.Namespace) -> Dict[str, Any]:
    project_root = Path(args.project_root).resolve()
    trace_dir = Path(args.trace).resolve()
    if not trace_dir.exists() or not trace_dir.is_dir():
        raise ExportError(f"Trace directory does not exist: {trace_dir}")

    p2a_dir = trace_dir / "p2_0a"
    p2a_draft_path = p2a_dir / "maa_pipeline_draft.json"
    p2a_report_path = p2a_dir / "maa_export_report.md"

    draft = _read_json(p2a_draft_path)
    pipeline, p2a_metadata = _extract_pipeline(draft)
    if not pipeline:
        raise ExportError("P2-0a pipeline draft contains no nodes.")

    entry_node = args.entry or _pick_entry_node(pipeline)

    if args.output_dir:
        p2b_project_root = Path(args.output_dir).resolve()
        p2b_dir = p2b_project_root.parent
    else:
        p2b_dir = trace_dir / "p2_0b"
        p2b_project_root = p2b_dir / "maa_project"

    if p2b_project_root.exists():
        if not args.overwrite:
            raise ExportError(
                f"Output project already exists: {p2b_project_root}\n"
                f"Use --overwrite to replace it, or pass --output-dir."
            )
        backup_parent = p2b_dir / "backup"
        backup_parent.mkdir(parents=True, exist_ok=True)
        ts = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = backup_parent / f"maa_project.bak_{ts}"
        shutil.move(str(p2b_project_root), str(backup_dir))

    pipeline_dir = p2b_project_root / "resource" / "pipeline"
    image_dir = p2b_project_root / "resource" / "image"
    pipeline_dir.mkdir(parents=True, exist_ok=True)
    image_dir.mkdir(parents=True, exist_ok=True)

    rewritten_pipeline, copied_templates, warnings = _copy_templates_and_rewrite(
        pipeline=pipeline,
        trace_dir=trace_dir,
        project_root=project_root,
        image_dir=image_dir,
    )

    main_json_path = pipeline_dir / "main.json"
    _write_json(main_json_path, rewritten_pipeline)

    project_name = _safe_name(args.project_name, "AutoTaskStudioExport")
    project_label = args.project_label or "AutoTaskStudio Exported Draft"
    interface = _build_interface_json(
        project_name=project_name,
        project_label=project_label,
        task_entry=entry_node,
        github=args.github,
    )
    interface_path = p2b_project_root / "interface.json"
    _write_json(interface_path, interface)

    manifest = {
        "tool": TOOL_NAME,
        "version": VERSION,
        "stage": "P2",
        "work_package": "P2-0",
        "subsection": "P2-0b",
        "trace": str(trace_dir),
        "inputs": {
            "p2_0a_pipeline_draft": str(p2a_draft_path),
            "p2_0a_report": str(p2a_report_path),
        },
        "outputs": {
            "project_root": str(p2b_project_root),
            "interface_json": str(interface_path),
            "pipeline_main_json": str(main_json_path),
            "report": str(p2b_dir / "maa_project_export_report.md"),
        },
        "entry_node": entry_node,
        "pipeline_node_count": len(rewritten_pipeline),
        "copied_templates": copied_templates,
        "warnings": warnings,
        "boundaries": {
            "ran_maa_picli": False,
            "ran_real_maa": False,
            "clicked_real_window": False,
            "ui_validation": False,
        },
    }
    _write_json(p2b_dir / "p2_0b_export_manifest.json", manifest)

    report = _render_report(
        trace_dir=trace_dir,
        output_root=p2b_project_root,
        interface_path=interface_path,
        pipeline_path=main_json_path,
        copied_templates=copied_templates,
        warnings=warnings,
        pipeline_node_count=len(rewritten_pipeline),
        entry_node=entry_node,
        p2a_draft_path=p2a_draft_path,
        p2a_report_path=p2a_report_path,
        project_name=project_name,
    )
    report_path = p2b_dir / "maa_project_export_report.md"
    report_path.write_text(report, encoding="utf-8")

    return manifest


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "P2-0b file-level exporter: put P2-0a Maa Pipeline draft into a minimal Maa project skeleton. "
            "Does not run Maa or click real windows."
        )
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="AutoTaskStudio project root. Default: current directory.",
    )
    parser.add_argument(
        "--trace",
        required=True,
        help="Trace directory containing p2_0a/maa_pipeline_draft.json.",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Optional output Maa project directory. Default: <trace>/p2_0b/maa_project.",
    )
    parser.add_argument(
        "--project-name",
        default="AutoTaskStudioExport",
        help="interface.json project name. Default: AutoTaskStudioExport.",
    )
    parser.add_argument(
        "--project-label",
        default="AutoTaskStudio Exported Draft",
        help="interface.json project label.",
    )
    parser.add_argument(
        "--github",
        default="https://github.com/RomioLA/MaaAutoTaskStudio",
        help="Optional GitHub URL written to interface.json.",
    )
    parser.add_argument(
        "--entry",
        default="",
        help="Override task entry node. Default: ATS_Start if present, otherwise first pipeline node.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing output by moving it to <trace>/p2_0b/backup first.",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        manifest = export_project_skeleton(args)
    except ExportError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # Defensive: produce a readable failure for non-programmer users.
        print(f"[ERROR] Unexpected failure: {exc}", file=sys.stderr)
        return 3

    print("[OK] P2-0b Maa project skeleton exported")
    print(f"stage: {manifest['stage']}")
    print(f"work package: {manifest['work_package']}")
    print(f"subsection: {manifest['subsection']}")
    print(f"project root: {manifest['outputs']['project_root']}")
    print(f"interface.json: {manifest['outputs']['interface_json']}")
    print(f"pipeline main.json: {manifest['outputs']['pipeline_main_json']}")
    print(f"report: {manifest['outputs']['report']}")
    print("ran MaaPiCli: no")
    print("ran real Maa/UI: no")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

