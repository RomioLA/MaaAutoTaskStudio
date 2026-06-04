# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

from .trace_io import read_jsonl, write_json, read_json


KIND_OPTIONS = ["button", "text", "icon", "page_marker", "popup_close", "state_marker", "unknown"]
ACTION_OPTIONS = ["click", "wait_exists", "assert_exists", "none"]


class AnnotateApp:
    def __init__(self, root: tk.Tk, trace_dir: Path) -> None:
        self.root = root
        self.trace_dir = trace_dir
        self.root.title(f"AutoTaskStudio P1 Element Annotator - {trace_dir.name}")
        self.root.geometry("900x620")

        self.events = [e for e in read_jsonl(trace_dir / "events.jsonl") if e.get("type") == "mouse_click"]
        self.index = 0
        self.photo = None

        self.element_id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.kind_var = tk.StringVar(value="button")
        self.action_var = tk.StringVar(value="click")
        self.use_template_var = tk.BooleanVar(value=True)
        self.use_fixed_point_var = tk.BooleanVar(value=True)
        self.threshold_var = tk.StringVar(value="0.82")

        self.elements_path = trace_dir / "elements.json"
        self.elements_doc = self._load_or_init_elements()

        self._build_ui()
        self._load_event(0)

    def _load_or_init_elements(self) -> dict:
        if self.elements_path.exists():
            try:
                return read_json(self.elements_path)
            except Exception:
                pass
        return {
            "version": 1,
            "kind": "autotaskstudio.elements",
            "source_trace": self.trace_dir.name,
            "elements": [],
        }

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(main)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right = ttk.Frame(main, width=320)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))

        self.info_label = ttk.Label(left, text="")
        self.info_label.pack(fill=tk.X)

        self.canvas = tk.Canvas(left, width=520, height=420, bg="#222")
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        nav = ttk.Frame(left)
        nav.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(nav, text="上一个", command=self.prev_event).pack(side=tk.LEFT)
        ttk.Button(nav, text="下一个", command=self.next_event).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(nav, text="打开 trace 目录", command=self.open_trace_dir).pack(side=tk.LEFT, padx=(8, 0))

        form = ttk.LabelFrame(right, text="元素标注", padding=8)
        form.pack(fill=tk.X)

        self._field(form, "element id", self.element_id_var)
        self._field(form, "name", self.name_var)

        ttk.Label(form, text="kind").pack(anchor=tk.W, pady=(8, 0))
        ttk.Combobox(form, textvariable=self.kind_var, values=KIND_OPTIONS, state="readonly").pack(fill=tk.X)

        ttk.Label(form, text="action").pack(anchor=tk.W, pady=(8, 0))
        ttk.Combobox(form, textvariable=self.action_var, values=ACTION_OPTIONS, state="readonly").pack(fill=tk.X)

        ttk.Checkbutton(form, text="生成 template 候选", variable=self.use_template_var).pack(anchor=tk.W, pady=(8, 0))
        ttk.Checkbutton(form, text="生成 fixed_point 兜底", variable=self.use_fixed_point_var).pack(anchor=tk.W)

        self._field(form, "template threshold", self.threshold_var)

        ttk.Button(form, text="保存/更新当前元素", command=self.save_current_element).pack(fill=tk.X, pady=(12, 0))
        ttk.Button(form, text="保存 elements.json", command=self.save_elements_file).pack(fill=tk.X, pady=(8, 0))

        self.status_label = ttk.Label(right, text="")
        self.status_label.pack(fill=tk.X, pady=(12, 0))

    def _field(self, parent: ttk.Frame, label: str, var: tk.StringVar) -> None:
        ttk.Label(parent, text=label).pack(anchor=tk.W, pady=(8, 0))
        ttk.Entry(parent, textvariable=var).pack(fill=tk.X)

    def open_trace_dir(self) -> None:
        import os
        os.startfile(str(self.trace_dir))  # type: ignore[attr-defined]

    def _load_event(self, index: int) -> None:
        if not self.events:
            self.info_label.configure(text="没有 mouse_click 事件")
            return

        self.index = max(0, min(index, len(self.events) - 1))
        event = self.events[self.index]
        idx = int(event.get("index", self.index + 1))

        default_id = f"element_click_{idx:04d}"
        self.element_id_var.set(default_id)
        self.name_var.set(f"待命名元素 {idx}")

        crop_rel = event.get("crop", "")
        crop_path = self.trace_dir / crop_rel
        self.info_label.configure(
            text=f"{self.index + 1}/{len(self.events)}  event_index={idx}  rel={event.get('window_relative_xy')}  crop={crop_rel}"
        )

        self.canvas.delete("all")
        if crop_path.exists():
            img = Image.open(crop_path).convert("RGB")
            img.thumbnail((520, 420))
            self.photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(260, 210, image=self.photo)
        else:
            self.canvas.create_text(260, 210, text=f"crop 不存在：{crop_path}", fill="white")

        self.status_label.configure(text=f"当前 elements 数量：{len(self.elements_doc.get('elements', []))}")

    def prev_event(self) -> None:
        self._load_event(self.index - 1)

    def next_event(self) -> None:
        self._load_event(self.index + 1)

    def save_current_element(self) -> None:
        if not self.events:
            return

        event = self.events[self.index]
        element_id = self.element_id_var.get().strip()
        if not element_id:
            messagebox.showwarning("缺少 element id", "请填写 element id")
            return

        rel_xy = event.get("window_relative_xy", [0, 0])
        crop = event.get("crop", "")
        crop_box = event.get("crop_box_in_window", None)

        recognizers = []
        if self.use_template_var.get():
            try:
                threshold = float(self.threshold_var.get())
            except ValueError:
                threshold = 0.82
            recognizers.append({
                "type": "template",
                "image": crop,
                "threshold": threshold,
                "note": "P1 manual candidate. Need later test.",
            })
        if self.use_fixed_point_var.get():
            recognizers.append({
                "type": "fixed_point",
                "window_relative_xy": rel_xy,
                "note": "Fallback only.",
            })

        roi = None
        if isinstance(crop_box, list) and len(crop_box) == 4:
            left, top, right, bottom = crop_box
            roi = [left, top, right - left, bottom - top]

        element = {
            "id": element_id,
            "name": self.name_var.get().strip() or element_id,
            "kind": self.kind_var.get(),
            "action": self.action_var.get(),
            "roi": roi,
            "source_event_index": event.get("index"),
            "source_crop": crop,
            "recognizers": recognizers,
            "action_point": {
                "type": "recorded_click",
                "window_relative_xy": rel_xy,
            },
            "notes": [
                "Generated by P1 manual annotator.",
                "Not final recognition config.",
            ],
        }

        elements = self.elements_doc.setdefault("elements", [])
        replaced = False
        for i, old in enumerate(elements):
            if old.get("id") == element_id:
                elements[i] = element
                replaced = True
                break
        if not replaced:
            elements.append(element)

        self.save_elements_file()
        self.status_label.configure(text=f"已保存 {element_id}；elements 数量：{len(elements)}")

    def save_elements_file(self) -> None:
        write_json(self.elements_path, self.elements_doc)
        self.status_label.configure(text=f"已写入：{self.elements_path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace-dir", required=True)
    args = parser.parse_args()

    trace_dir = Path(args.trace_dir)
    root = tk.Tk()
    _ = AnnotateApp(root, trace_dir)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
