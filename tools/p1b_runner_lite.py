# -*- coding: utf-8 -*-
"""P1 Runner Lite for AutoTaskStudio MaaLab experiment.

This file is only a launcher/menu. It does not automate real target windows by itself.
Real UI recording still happens through autotaskstudio_p1_stage_pack/run_recorder.ps1
when the user explicitly launches it.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Optional


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def run_cmd(args: list[str], cwd: Optional[Path] = None) -> int:
    print("\n[RUN] " + " ".join(str(a) for a in args))
    return subprocess.call(args, cwd=str(cwd or project_root()))


def require_file(path: Path, label: str) -> bool:
    if path.exists():
        return True
    print(f"[ERROR] Missing {label}: {path}")
    return False


def list_traces(root: Path) -> list[Path]:
    traces_dir = root / "traces"
    if not traces_dir.exists():
        print(f"[ERROR] traces directory not found: {traces_dir}")
        return []
    traces = [p for p in traces_dir.iterdir() if p.is_dir() and p.name.startswith("trace_")]
    traces.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return traces


def choose_trace(root: Path, trace_arg: Optional[str] = None) -> Optional[Path]:
    if trace_arg:
        p = Path(trace_arg)
        if not p.is_absolute():
            p = root / p
        if p.exists() and p.is_dir():
            return p.resolve()
        print(f"[ERROR] trace not found: {p}")
        return None

    traces = list_traces(root)
    if not traces:
        return None

    print("\nAvailable traces, newest first:")
    for i, trace in enumerate(traces[:20], start=1):
        print(f"  {i:02d}. {trace.name}")
    raw = input("\nSelect trace number, or press Enter for newest: ").strip()
    if raw == "":
        return traces[0]
    try:
        idx = int(raw)
    except ValueError:
        print("[ERROR] Invalid number.")
        return None
    if idx < 1 or idx > len(traces[:20]):
        print("[ERROR] Number out of range.")
        return None
    return traces[idx - 1]


def powershell_script(root: Path, relative_script: str) -> int:
    script = root / relative_script
    if not require_file(script, relative_script):
        return 2
    return run_cmd(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script)], cwd=root)


def launch_recorder(root: Path) -> int:
    print("[INFO] Launching P1-A recorder.")
    print("[INFO] For Leigod/vivo recording, Administrator PowerShell is recommended.")
    return powershell_script(root, r"autotaskstudio_p1_stage_pack\run_recorder.ps1")


def probe_windows(root: Path) -> int:
    print("[INFO] Probing window titles.")
    return powershell_script(root, r"autotaskstudio_p1_stage_pack\run_probe_windows.ps1")


def build_candidates(root: Path, trace_arg: Optional[str]) -> int:
    trace = choose_trace(root, trace_arg)
    if trace is None:
        return 2
    print(f"[INFO] Selected trace: {trace}")

    p1a5 = root / "tools" / "p1a5_gesture_postprocess.py"
    build = root / "tools" / "p1b_build_candidates_swipe.py"
    ok = True
    ok = require_file(p1a5, "tools/p1a5_gesture_postprocess.py") and ok
    ok = require_file(build, "tools/p1b_build_candidates_swipe.py") and ok
    if not ok:
        return 2

    code = run_cmd([sys.executable, str(p1a5), "--trace", str(trace)], cwd=root)
    if code != 0:
        return code
    code = run_cmd([sys.executable, str(build), "--trace", str(trace)], cwd=root)
    return code


def open_labeler(root: Path, trace_arg: Optional[str]) -> int:
    trace = choose_trace(root, trace_arg)
    if trace is None:
        return 2
    labeler = root / "tools" / "p1b_labeler_lite.py"
    if not require_file(labeler, "tools/p1b_labeler_lite.py"):
        return 2
    return run_cmd([sys.executable, str(labeler), "--trace", str(trace)], cwd=root)


def finalize_validate(root: Path, trace_arg: Optional[str]) -> int:
    trace = choose_trace(root, trace_arg)
    if trace is None:
        return 2
    finalize = root / "tools" / "p1b_finalize_annotations_swipe.py"
    validate = root / "tools" / "p1b_validate_swipe.py"
    ok = True
    ok = require_file(finalize, "tools/p1b_finalize_annotations_swipe.py") and ok
    ok = require_file(validate, "tools/p1b_validate_swipe.py") and ok
    if not ok:
        return 2

    code = run_cmd([sys.executable, str(finalize), "--trace", str(trace)], cwd=root)
    if code != 0:
        return code
    code = run_cmd([sys.executable, str(validate), "--trace", str(trace)], cwd=root)
    return code


def open_p1b_folder(root: Path, trace_arg: Optional[str]) -> int:
    trace = choose_trace(root, trace_arg)
    if trace is None:
        return 2
    p1b = trace / "p1b"
    if not p1b.exists():
        print(f"[WARN] p1b folder does not exist yet: {p1b}")
        create = input("Create p1b folder now? y/N: ").strip().lower()
        if create == "y":
            p1b.mkdir(parents=True, exist_ok=True)
        else:
            return 1
    os.startfile(str(p1b))
    return 0


def open_folder(path: Path) -> int:
    if not path.exists():
        print(f"[ERROR] folder not found: {path}")
        return 2
    os.startfile(str(path))
    return 0


def menu(root: Path) -> int:
    print("AutoTaskStudio P1 Runner Lite")
    print("Project:", root)
    print("")
    print("  1. Launch P1-A recorder")
    print("  2. Probe window titles")
    print("  3. Build P1B candidates for a trace")
    print("  4. Open P1B Labeler Lite")
    print("  5. Run P1B finalize + validate")
    print("  6. Open selected trace p1b folder")
    print("  7. Open traces folder")
    print("  8. Open project folder")
    print("  0. Exit")
    choice = input("\nSelect: ").strip()
    if choice == "1":
        return launch_recorder(root)
    if choice == "2":
        return probe_windows(root)
    if choice == "3":
        return build_candidates(root, None)
    if choice == "4":
        return open_labeler(root, None)
    if choice == "5":
        return finalize_validate(root, None)
    if choice == "6":
        return open_p1b_folder(root, None)
    if choice == "7":
        return open_folder(root / "traces")
    if choice == "8":
        return open_folder(root)
    if choice == "0":
        return 0
    print("[ERROR] Unknown selection.")
    return 2


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AutoTaskStudio P1 Runner Lite")
    parser.add_argument("command", nargs="?", default="menu", choices=[
        "menu", "recorder", "probe", "build", "labeler", "validate", "open-p1b", "open-traces", "open-project"
    ])
    parser.add_argument("--trace", help="Trace directory path. If omitted, you can select from newest traces.")
    args = parser.parse_args(list(argv) if argv is not None else None)

    root = project_root()
    if args.command == "menu":
        return menu(root)
    if args.command == "recorder":
        return launch_recorder(root)
    if args.command == "probe":
        return probe_windows(root)
    if args.command == "build":
        return build_candidates(root, args.trace)
    if args.command == "labeler":
        return open_labeler(root, args.trace)
    if args.command == "validate":
        return finalize_validate(root, args.trace)
    if args.command == "open-p1b":
        return open_p1b_folder(root, args.trace)
    if args.command == "open-traces":
        return open_folder(root / "traces")
    if args.command == "open-project":
        return open_folder(root)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())