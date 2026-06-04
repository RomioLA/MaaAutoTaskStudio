# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import time
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime

APP_TITLE = "AutoTaskStudio Input Coverage Target v0.1.0"

class InputCoverageApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("980x720")
        self.root.minsize(900, 640)
        self.drag_start = None
        self.long_press_start = None
        self.log_path = Path.cwd() / "autotaskstudio_input_target_events.jsonl"
        self._build_ui()
        self.log("app_started", title=APP_TITLE)

    def _build_ui(self) -> None:
        root = self.root
        ttk.Label(root, text="AutoTaskStudio 输入覆盖测试靶场", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w", padx=16, pady=(12, 4))
        ttk.Label(root, text="请用 Recorder 录制：点击、输入、等待、滚轮、拖拽、双击、右键、长按。所有标签尽量 OCR 友好。", font=("Microsoft YaHei UI", 10)).pack(anchor="w", padx=16, pady=(0, 10))
        self.status_var = tk.StringVar(value="状态：等待操作")
        ttk.Label(root, textvariable=self.status_var, font=("Microsoft YaHei UI", 11, "bold")).pack(anchor="w", padx=16, pady=(0, 8))
        main = ttk.Frame(root)
        main.pack(fill="both", expand=True, padx=16, pady=8)
        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = ttk.Frame(main)
        right.pack(side="right", fill="both", expand=True, padx=(8, 0))
        self._build_basic_actions(left)
        self._build_wait_input(left)
        self._build_scroll_area(left)
        self._build_drag_area(right)
        self._build_select_area(right)
        self._build_log_area(right)

    def _section(self, parent: tk.Widget, text: str) -> ttk.LabelFrame:
        frame = ttk.LabelFrame(parent, text=text)
        frame.pack(fill="x", pady=6)
        return frame

    def _build_basic_actions(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "A. 基础鼠标动作")
        ttk.Button(frame, text="A1 普通点击按钮", command=lambda: self.set_status("A1 普通点击成功", "click_button")).grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        btn_double = ttk.Button(frame, text="A2 双击按钮")
        btn_double.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        btn_double.bind("<Double-Button-1>", lambda e: self.set_status("A2 双击成功", "double_click_button"))
        btn_right = ttk.Button(frame, text="A3 右键按钮")
        btn_right.grid(row=0, column=2, padx=8, pady=8, sticky="ew")
        btn_right.bind("<Button-3>", lambda e: self.set_status("A3 右键成功", "right_click_button"))
        long_btn = ttk.Label(frame, text="A4 长按区域 1 秒", relief="ridge", padding=12, anchor="center")
        long_btn.grid(row=1, column=0, columnspan=3, padx=8, pady=8, sticky="ew")
        long_btn.bind("<ButtonPress-1>", self.on_long_press_start)
        long_btn.bind("<ButtonRelease-1>", self.on_long_press_end)
        for c in range(3):
            frame.columnconfigure(c, weight=1)

    def _build_wait_input(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "B. 输入与等待")
        ttk.Label(frame, text="B1 文本输入框：").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.entry = ttk.Entry(frame)
        self.entry.insert(0, "请输入 AutoTaskStudio")
        self.entry.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        ttk.Button(frame, text="B2 提交输入", command=self.submit_text).grid(row=0, column=2, padx=8, pady=8)
        ttk.Button(frame, text="B3 等待 2 秒后出现文字", command=self.start_wait).grid(row=1, column=0, padx=8, pady=8, sticky="ew")
        self.wait_label_var = tk.StringVar(value="B4 等待结果：尚未出现")
        ttk.Label(frame, textvariable=self.wait_label_var, font=("Microsoft YaHei UI", 10, "bold")).grid(row=1, column=1, columnspan=2, padx=8, pady=8, sticky="w")
        frame.columnconfigure(1, weight=1)

    def _build_scroll_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "C. 滚轮 / Scroll 测试")
        ttk.Label(frame, text="在下面列表上滚轮，找到并点击：C9 目标项目：胜利女神").pack(anchor="w", padx=8, pady=(8, 4))
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill="both", expand=True, padx=8, pady=8)
        self.listbox = tk.Listbox(list_frame, height=9, font=("Microsoft YaHei UI", 10))
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        for i in range(1, 31):
            if i == 9:
                text = "C9 目标项目：胜利女神"
            elif i == 18:
                text = "C18 目标项目：开始加速"
            else:
                text = f"C{i:02d} 普通列表项目"
            self.listbox.insert("end", text)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", self.on_list_select)
        self.listbox.bind("<MouseWheel>", self.on_wheel)

    def _build_drag_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "D. 拖拽 / Drag 测试")
        ttk.Label(frame, text="把蓝色方块拖到右侧目标框。").pack(anchor="w", padx=8, pady=(8, 4))
        self.canvas = tk.Canvas(frame, height=180, bg="#f5f5f5")
        self.canvas.pack(fill="x", padx=8, pady=8)
        self.drag_rect = self.canvas.create_rectangle(30, 60, 90, 120, fill="#4A90E2", outline="#1F4E79")
        self.canvas.create_text(60, 90, text="拖我", fill="white", font=("Microsoft YaHei UI", 10, "bold"))
        self.drop_rect = self.canvas.create_rectangle(310, 45, 470, 135, outline="#4CAF50", width=3)
        self.canvas.create_text(390, 90, text="D1 拖拽目标区", fill="#2E7D32", font=("Microsoft YaHei UI", 11, "bold"))
        self.canvas.tag_bind(self.drag_rect, "<ButtonPress-1>", self.drag_press)
        self.canvas.tag_bind(self.drag_rect, "<B1-Motion>", self.drag_motion)
        self.canvas.tag_bind(self.drag_rect, "<ButtonRelease-1>", self.drag_release)

    def _build_select_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "E. 表单控件")
        self.check_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="E1 勾选确认框", variable=self.check_var, command=self.on_check).grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.radio_var = tk.StringVar(value="A")
        ttk.Radiobutton(frame, text="E2 选项 A", value="A", variable=self.radio_var, command=self.on_radio).grid(row=1, column=0, padx=8, pady=4, sticky="w")
        ttk.Radiobutton(frame, text="E3 选项 B", value="B", variable=self.radio_var, command=self.on_radio).grid(row=1, column=1, padx=8, pady=4, sticky="w")
        ttk.Label(frame, text="E4 下拉选择：").grid(row=2, column=0, padx=8, pady=8, sticky="w")
        self.combo = ttk.Combobox(frame, values=["普通模式", "OCR 模式", "TemplateMatch 模式", "FixedPoint 模式"], state="readonly")
        self.combo.set("普通模式")
        self.combo.grid(row=2, column=1, padx=8, pady=8, sticky="ew")
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.set_status(f"E4 下拉选择：{self.combo.get()}", "combobox_selected", value=self.combo.get()))
        frame.columnconfigure(1, weight=1)

    def _build_log_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "F. 本地事件日志")
        ttk.Label(frame, text="此日志只是给人看，不替代 Recorder 的 events.jsonl。").pack(anchor="w", padx=8, pady=(8, 4))
        self.log_text = tk.Text(frame, height=10, wrap="word", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Button(frame, text="F1 清空显示日志", command=self.clear_log_display).pack(anchor="e", padx=8, pady=(0, 8))

    def set_status(self, text: str, event_type: str, **extra) -> None:
        self.status_var.set(f"状态：{text}")
        self.log(event_type, status=text, **extra)

    def submit_text(self) -> None:
        self.set_status(f"B2 输入提交：{self.entry.get()}", "submit_text", text=self.entry.get())

    def start_wait(self) -> None:
        self.wait_label_var.set("B4 等待结果：计时中")
        self.set_status("B3 开始等待 2 秒", "wait_started")
        self.root.after(2000, self.finish_wait)

    def finish_wait(self) -> None:
        self.wait_label_var.set("B4 等待结果：等待完成")
        self.set_status("B4 等待完成文字已出现", "wait_finished")

    def on_list_select(self, _event=None) -> None:
        sel = self.listbox.curselection()
        if sel:
            self.set_status(f"C 列表选择：{self.listbox.get(sel[0])}", "list_select", value=self.listbox.get(sel[0]))

    def on_wheel(self, event) -> None:
        self.log("wheel", delta=getattr(event, "delta", 0))

    def on_check(self) -> None:
        self.set_status(f"E1 勾选状态：{self.check_var.get()}", "checkbox", checked=self.check_var.get())

    def on_radio(self) -> None:
        self.set_status(f"单选：{self.radio_var.get()}", "radio", value=self.radio_var.get())

    def on_long_press_start(self, _event=None) -> None:
        self.long_press_start = time.time()
        self.log("long_press_start")

    def on_long_press_end(self, _event=None) -> None:
        if self.long_press_start is None:
            return
        duration = time.time() - self.long_press_start
        self.long_press_start = None
        if duration >= 1.0:
            self.set_status(f"A4 长按成功：{duration:.2f}s", "long_press_success", duration=duration)
        else:
            self.set_status(f"A4 按住时间太短：{duration:.2f}s", "long_press_short", duration=duration)

    def drag_press(self, event) -> None:
        self.drag_start = (event.x, event.y)
        self.log("drag_start", x=event.x, y=event.y)

    def drag_motion(self, event) -> None:
        if self.drag_start is None:
            return
        x0, y0 = self.drag_start
        dx, dy = event.x - x0, event.y - y0
        self.canvas.move(self.drag_rect, dx, dy)
        self.drag_start = (event.x, event.y)

    def drag_release(self, event) -> None:
        coords = self.canvas.coords(self.drag_rect)
        cx = (coords[0] + coords[2]) / 2
        cy = (coords[1] + coords[3]) / 2
        drop = self.canvas.coords(self.drop_rect)
        inside = drop[0] <= cx <= drop[2] and drop[1] <= cy <= drop[3]
        self.set_status("D1 拖拽成功" if inside else "D1 拖拽未到目标区", "drag_success" if inside else "drag_miss", center_x=cx, center_y=cy)
        self.drag_start = None

    def clear_log_display(self) -> None:
        self.log_text.delete("1.0", "end")
        self.set_status("F1 显示日志已清空", "clear_log_display")

    def log(self, event_type: str, **payload) -> None:
        row = {"ts": datetime.now().isoformat(timespec="milliseconds"), "event_type": event_type, **payload}
        line = json.dumps(row, ensure_ascii=False)
        try:
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass
        if hasattr(self, "log_text"):
            self.log_text.insert("end", line + "\n")
            self.log_text.see("end")

def main() -> int:
    root = tk.Tk()
    InputCoverageApp(root)
    root.mainloop()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
