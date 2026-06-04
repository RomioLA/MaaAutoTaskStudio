#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
P1-B Labeler Lite UX v1

Scope:
- Open a trace folder and read p1b candidates.
- Edit name/kind/action for click elements and gesture actions.
- Save p1b/elements_annotated.json and p1b/actions_annotated.json.
- No real-window clicking. No UI automation. Not a Maa Pipeline exporter.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


KIND_OPTIONS = [
    "button",
    "icon",
    "tab",
    "menu",
    "input",
    "text",
    "gesture",
    "wait",
    "unknown",
]

ACTION_OPTIONS = [
    "click",
    "swipe_left",
    "swipe_right",
    "swipe_up",
    "swipe_down",
    "wait",
]


def read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def normalize_trace_path(raw: str) -> Path:
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    return p.resolve()


def is_swipe_action(action: str) -> bool:
    return action.startswith("swipe_")


def action_to_direction(action: str) -> str:
    if action.startswith("swipe_"):
        return action.split("_", 1)[1]
    return ""


class LabelerLiteApp(tk.Tk):
    def __init__(self, trace_dir: Path) -> None:
        super().__init__()
        self.title("AutoTaskStudio P1-B Labeler Lite UX v1")
        self.geometry("1280x820")
        self.minsize(1080, 700)

        self.trace_dir = trace_dir
        self.p1b_dir = self.trace_dir / "p1b"

        self.manifest_path = self.p1b_dir / "candidates_manifest.json"
        self.elements_candidates_path = self.p1b_dir / "elements_candidates.json"
        self.actions_candidates_path = self.p1b_dir / "actions_candidates.json"
        self.elements_annotated_path = self.p1b_dir / "elements_annotated.json"
        self.actions_annotated_path = self.p1b_dir / "actions_annotated.json"

        self.manifest_doc: Dict[str, Any] = {}
        self.elements_doc: Dict[str, Any] = {}
        self.actions_doc: Dict[str, Any] = {}
        self.steps: List[Dict[str, Any]] = []
        self.elements_by_id: Dict[str, Dict[str, Any]] = {}
        self.actions_by_id: Dict[str, Dict[str, Any]] = {}
        self.element_order: List[str] = []
        self.action_order: List[str] = []

        self.current_index: Optional[int] = None
        self.photo_refs: List[tk.PhotoImage] = []

        self.name_var = tk.StringVar()
        self.kind_var = tk.StringVar()
        self.action_var = tk.StringVar()

        self._load_documents()
        self._build_ui()
        self._populate_steps()

        if self.steps:
            self.step_list.selection_set(0)
            self._on_step_selected(None)

    def _load_documents(self) -> None:
        missing = [
            str(p)
            for p in [
                self.manifest_path,
                self.elements_candidates_path,
                self.actions_candidates_path,
            ]
            if not p.exists()
        ]
        if missing:
            raise FileNotFoundError(
                "缺少 P1-B 候选文件：\n" + "\n".join(missing)
            )

        self.manifest_doc = read_json(self.manifest_path)

        # Prefer existing annotated files so repeated GUI edits do not lose previous work.
        self.elements_doc = read_json(
            self.elements_annotated_path
            if self.elements_annotated_path.exists()
            else self.elements_candidates_path
        )
        self.actions_doc = read_json(
            self.actions_annotated_path
            if self.actions_annotated_path.exists()
            else self.actions_candidates_path
        )

        self.steps = list(self.manifest_doc.get("steps", []))

        elements = list(self.elements_doc.get("elements", []))
        actions = list(self.actions_doc.get("actions", []))

        self.element_order = [str(x.get("id", "")) for x in elements if x.get("id")]
        self.action_order = [str(x.get("id", "")) for x in actions if x.get("id")]

        self.elements_by_id = {
            str(x.get("id")): copy.deepcopy(x)
            for x in elements
            if x.get("id")
        }
        self.actions_by_id = {
            str(x.get("id")): copy.deepcopy(x)
            for x in actions
            if x.get("id")
        }

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=8)
        root.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(root)
        left.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left, text="Steps").pack(anchor=tk.W)
        self.step_list = tk.Listbox(left, width=42, exportselection=False)
        self.step_list.pack(side=tk.LEFT, fill=tk.Y, expand=False)
        step_scroll = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.step_list.yview)
        step_scroll.pack(side=tk.LEFT, fill=tk.Y)
        self.step_list.configure(yscrollcommand=step_scroll.set)
        self.step_list.bind("<<ListboxSelect>>", self._on_step_selected)

        right = ttk.Frame(root)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        top_bar = ttk.Frame(right)
        top_bar.pack(fill=tk.X)

        ttk.Label(top_bar, text=f"trace: {self.trace_dir}").pack(side=tk.LEFT, anchor=tk.W)

        button_bar = ttk.Frame(right)
        button_bar.pack(fill=tk.X, pady=(8, 8))

        ttk.Button(button_bar, text="保存 annotated", command=self._save_annotated).pack(side=tk.LEFT)
        ttk.Button(button_bar, text="打开 p1b 文件夹", command=self._open_p1b_folder).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(button_bar, text="刷新当前 step", command=self._refresh_current_view).pack(side=tk.LEFT, padx=(8, 0))

        form = ttk.LabelFrame(right, text="标注字段")
        form.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form, text="id").grid(row=0, column=0, sticky=tk.W, padx=6, pady=4)
        self.id_label = ttk.Label(form, text="-")
        self.id_label.grid(row=0, column=1, sticky=tk.W, padx=6, pady=4)

        ttk.Label(form, text="type").grid(row=0, column=2, sticky=tk.W, padx=6, pady=4)
        self.type_label = ttk.Label(form, text="-")
        self.type_label.grid(row=0, column=3, sticky=tk.W, padx=6, pady=4)

        ttk.Label(form, text="name").grid(row=1, column=0, sticky=tk.W, padx=6, pady=4)
        self.name_entry = ttk.Entry(form, textvariable=self.name_var, width=54)
        self.name_entry.grid(row=1, column=1, columnspan=3, sticky=tk.EW, padx=6, pady=4)

        ttk.Label(form, text="kind").grid(row=2, column=0, sticky=tk.W, padx=6, pady=4)
        self.kind_combo = ttk.Combobox(
            form,
            textvariable=self.kind_var,
            values=KIND_OPTIONS,
            width=22,
            state="readonly",
        )
        self.kind_combo.grid(row=2, column=1, sticky=tk.W, padx=6, pady=4)

        ttk.Label(form, text="action").grid(row=2, column=2, sticky=tk.W, padx=6, pady=4)
        self.action_combo = ttk.Combobox(
            form,
            textvariable=self.action_var,
            values=ACTION_OPTIONS,
            width=22,
            state="readonly",
        )
        self.action_combo.grid(row=2, column=3, sticky=tk.W, padx=6, pady=4)

        self.direction_label = ttk.Label(form, text="direction: -")
        self.direction_label.grid(row=3, column=0, columnspan=4, sticky=tk.W, padx=6, pady=4)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        help_box = ttk.LabelFrame(right, text="简单说明")
        help_box.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(
            help_box,
            text=(
                "kind = 它是什么，例如 button/icon/gesture；"
                "action = 对它做什么，例如 click/swipe_left/wait。"
                "保存前会提示空 name 和明显冲突。"
            ),
            wraplength=900,
        ).pack(anchor=tk.W, padx=6, pady=4)

        panes = ttk.Panedwindow(right, orient=tk.VERTICAL)
        panes.pack(fill=tk.BOTH, expand=True)

        image_frame = ttk.Frame(panes)
        panes.add(image_frame, weight=3)

        self.image_slots: List[Tuple[str, ttk.Label, ttk.Label]] = []
        for idx, title in enumerate(["图 A", "图 B", "截图 A", "截图 B"]):
            frame = ttk.LabelFrame(image_frame, text=title)
            frame.grid(row=idx // 2, column=idx % 2, sticky=tk.NSEW, padx=4, pady=4)
            path_label = ttk.Label(frame, text="-", wraplength=460)
            path_label.pack(anchor=tk.W, padx=4, pady=(4, 2))
            image_label = ttk.Label(frame, text="未加载")
            image_label.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
            self.image_slots.append((title, path_label, image_label))

        image_frame.columnconfigure(0, weight=1)
        image_frame.columnconfigure(1, weight=1)
        image_frame.rowconfigure(0, weight=1)
        image_frame.rowconfigure(1, weight=1)

        info_frame = ttk.LabelFrame(panes, text="候选信息")
        panes.add(info_frame, weight=2)

        self.info_text = tk.Text(info_frame, height=10, wrap=tk.NONE)
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        info_y = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.info_text.yview)
        info_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_text.configure(yscrollcommand=info_y.set)

    def _populate_steps(self) -> None:
        self.step_list.delete(0, tk.END)
        for step in self.steps:
            step_index = step.get("step_index", "?")
            step_type = step.get("type", "?")
            obj_id = step.get("element_id") or step.get("action_id") or "?"
            record = self._record_for_step(step)
            action = record.get("action", "") if record else ""
            name = record.get("name", "") if record else ""
            display = f"{step_index}. {step_type} {obj_id} {action} {name}".strip()
            self.step_list.insert(tk.END, display)

    def _record_for_step(self, step: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        step_type = step.get("type")
        if step_type == "click":
            return self.elements_by_id.get(str(step.get("element_id", "")))
        if step_type == "gesture":
            return self.actions_by_id.get(str(step.get("action_id", "")))
        return None

    def _current_step_and_record(self) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        if self.current_index is None:
            return None, None
        if self.current_index < 0 or self.current_index >= len(self.steps):
            return None, None
        step = self.steps[self.current_index]
        return step, self._record_for_step(step)

    def _on_step_selected(self, _event: Any) -> None:
        self._apply_editor_to_current()
        selected = self.step_list.curselection()
        if not selected:
            return
        self.current_index = int(selected[0])
        self._load_step_into_editor()

    def _refresh_current_view(self) -> None:
        self._apply_editor_to_current()
        self._populate_steps()
        if self.current_index is not None and self.current_index < self.step_list.size():
            self.step_list.selection_clear(0, tk.END)
            self.step_list.selection_set(self.current_index)
            self.step_list.activate(self.current_index)
        self._load_step_into_editor()

    def _load_step_into_editor(self) -> None:
        step, record = self._current_step_and_record()
        if not step or not record:
            self.id_label.configure(text="-")
            self.type_label.configure(text="-")
            self.name_var.set("")
            self.kind_var.set("unknown")
            self.action_var.set("click")
            self.direction_label.configure(text="direction: -")
            self._clear_images()
            self._set_info({"error": "No record for selected step"})
            return

        obj_id = step.get("element_id") or step.get("action_id") or record.get("id", "-")
        self.id_label.configure(text=str(obj_id))
        self.type_label.configure(text=str(step.get("type", "-")))

        self.name_var.set(str(record.get("name", "")))
        self.kind_var.set(str(record.get("kind", "unknown") or "unknown"))
        self.action_var.set(str(record.get("action", "click") or "click"))

        direction = record.get("direction")
        if not direction and isinstance(record.get("gesture"), dict):
            direction = record["gesture"].get("direction")
        self.direction_label.configure(text=f"direction: {direction or '-'}")

        self._render_images(step, record)
        self._set_info({"step": step, "record": record})

    def _apply_editor_to_current(self) -> None:
        step, record = self._current_step_and_record()
        if not step or not record:
            return

        record["name"] = self.name_var.get().strip()
        record["kind"] = self.kind_var.get().strip() or "unknown"
        record["action"] = self.action_var.get().strip() or "click"

        if record["action"].startswith("swipe_"):
            direction = action_to_direction(record["action"])
            record["direction"] = direction
            if isinstance(record.get("gesture"), dict):
                record["gesture"]["direction"] = direction

    def _asset_path(self, rel: Optional[str]) -> Optional[Path]:
        if not rel:
            return None
        p = Path(str(rel))
        if p.is_absolute():
            return p
        # Current candidate files use paths like crops/... and screenshots/... relative to trace root.
        trace_relative = self.trace_dir / p
        if trace_relative.exists():
            return trace_relative
        p1b_relative = self.p1b_dir / p
        if p1b_relative.exists():
            return p1b_relative
        return trace_relative

    def _clear_images(self) -> None:
        self.photo_refs.clear()
        for title, path_label, image_label in self.image_slots:
            path_label.configure(text="-")
            image_label.configure(image="", text="未加载")

    def _render_images(self, step: Dict[str, Any], record: Dict[str, Any]) -> None:
        self._clear_images()

        if step.get("type") == "gesture":
            specs = [
                ("start_crop", record.get("start_crop")),
                ("end_crop", record.get("end_crop")),
                ("pre_screenshot", record.get("pre_screenshot")),
                ("post_screenshot", record.get("post_screenshot")),
            ]
        else:
            specs = [
                ("crop", record.get("crop")),
                ("screenshot", record.get("screenshot")),
                ("", None),
                ("", None),
            ]

        for idx, (label, rel) in enumerate(specs):
            title, path_label, image_label = self.image_slots[idx]
            if not rel:
                path_label.configure(text=f"{title}: -")
                image_label.configure(image="", text="无")
                continue

            path = self._asset_path(str(rel))
            path_label.configure(text=f"{label}: {rel}")

            if not path or not path.exists():
                image_label.configure(image="", text=f"缺失：{path}")
                continue

            try:
                img = tk.PhotoImage(file=str(path))
                max_w, max_h = 520, 240
                factor = max(1, math.ceil(max(img.width() / max_w, img.height() / max_h)))
                if factor > 1:
                    img = img.subsample(factor, factor)
                self.photo_refs.append(img)
                image_label.configure(image=img, text="")
            except Exception as exc:
                image_label.configure(image="", text=f"无法显示图片：{exc}")

    def _set_info(self, obj: Dict[str, Any]) -> None:
        self.info_text.configure(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert(tk.END, json.dumps(obj, ensure_ascii=False, indent=2))
        self.info_text.configure(state=tk.DISABLED)

    def _collect_validation_warnings(self) -> List[str]:
        warnings: List[str] = []

        for step in self.steps:
            record = self._record_for_step(step)
            if not record:
                warnings.append(f"step {step.get('step_index')}: 找不到对应记录")
                continue

            obj_id = step.get("element_id") or step.get("action_id") or record.get("id", "?")
            name = str(record.get("name", "")).strip()
            kind = str(record.get("kind", "")).strip()
            action = str(record.get("action", "")).strip()

            if not name:
                warnings.append(f"step {step.get('step_index')} / {obj_id}: name 为空")

            if kind == "gesture" and action == "click":
                warnings.append(
                    f"step {step.get('step_index')} / {obj_id}: kind=gesture 但 action=click"
                )

            if kind in {"button", "icon", "tab", "menu", "input", "text"} and is_swipe_action(action):
                warnings.append(
                    f"step {step.get('step_index')} / {obj_id}: kind={kind} 但 action={action}"
                )

            if kind == "wait" and action != "wait":
                warnings.append(
                    f"step {step.get('step_index')} / {obj_id}: kind=wait 但 action={action}"
                )

            if action == "wait" and kind not in {"wait", "unknown"}:
                warnings.append(
                    f"step {step.get('step_index')} / {obj_id}: action=wait 但 kind={kind}"
                )

        return warnings

    def _make_elements_output(self) -> Dict[str, Any]:
        doc = copy.deepcopy(self.elements_doc)
        doc["schema"] = str(doc.get("schema", "autotaskstudio.p1b.elements")).replace(
            "candidates", "annotated"
        )
        doc["annotated_by"] = "p1b_labeler_lite_ux_v1"
        doc["elements"] = [self.elements_by_id[eid] for eid in self.element_order if eid in self.elements_by_id]
        return doc

    def _make_actions_output(self) -> Dict[str, Any]:
        doc = copy.deepcopy(self.actions_doc)
        doc["schema"] = str(doc.get("schema", "autotaskstudio.p1b.actions")).replace(
            "candidates", "annotated"
        )
        doc["annotated_by"] = "p1b_labeler_lite_ux_v1"
        doc["actions"] = [self.actions_by_id[aid] for aid in self.action_order if aid in self.actions_by_id]
        return doc

    def _save_annotated(self) -> None:
        self._apply_editor_to_current()
        self._populate_steps()
        if self.current_index is not None and self.current_index < self.step_list.size():
            self.step_list.selection_set(self.current_index)

        warnings = self._collect_validation_warnings()
        if warnings:
            preview = "\n".join(warnings[:20])
            if len(warnings) > 20:
                preview += f"\n... 还有 {len(warnings) - 20} 条"
            ok = messagebox.askyesno(
                "保存前检查",
                "发现以下提示：\n\n"
                + preview
                + "\n\n是否仍然保存 annotated 文件？",
            )
            if not ok:
                return

        write_json(self.elements_annotated_path, self._make_elements_output())
        write_json(self.actions_annotated_path, self._make_actions_output())

        messagebox.showinfo(
            "保存成功",
            "已生成：\n"
            + str(self.elements_annotated_path)
            + "\n"
            + str(self.actions_annotated_path)
            + "\n\n下一步可在项目根目录运行 finalize / validate。",
        )

    def _open_p1b_folder(self) -> None:
        self.p1b_dir.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform.startswith("win"):
                os.startfile(str(self.p1b_dir))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(self.p1b_dir)])
            else:
                subprocess.Popen(["xdg-open", str(self.p1b_dir)])
        except Exception as exc:
            messagebox.showerror("打开失败", str(exc))


def choose_trace_dir() -> Optional[Path]:
    root = tk.Tk()
    root.withdraw()
    selected = filedialog.askdirectory(title="选择 trace 文件夹")
    root.destroy()
    if not selected:
        return None
    return normalize_trace_path(selected)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AutoTaskStudio P1-B Labeler Lite UX v1")
    parser.add_argument("--trace", help="trace folder, e.g. .\\traces\\trace_20260602_215943")
    args = parser.parse_args(argv)

    if args.trace:
        trace_dir = normalize_trace_path(args.trace)
    else:
        chosen = choose_trace_dir()
        if chosen is None:
            print("No trace selected.", file=sys.stderr)
            return 1
        trace_dir = chosen

    if not trace_dir.exists():
        print(f"Trace folder does not exist: {trace_dir}", file=sys.stderr)
        return 2

    try:
        app = LabelerLiteApp(trace_dir)
    except Exception as exc:
        messagebox.showerror("P1-B Labeler Lite 启动失败", str(exc))
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3

    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

