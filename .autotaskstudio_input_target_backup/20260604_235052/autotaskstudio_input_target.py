# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import time
import math
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime

APP_TITLE = "AutoTaskStudio Input Coverage Target v0.1.2"


class InputCoverageApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1120x800")
        self.root.minsize(980, 700)

        self.drag_last = None
        self.long_press_start = None
        self.small_counter = 0
        self.layout_shifted = False
        self.dynamic_button_visible = False
        self.log_path = Path.cwd() / "autotaskstudio_input_target_events.jsonl"

        self._build_ui()
        self.log("app_started", title=APP_TITLE)

    def _build_ui(self) -> None:
        ttk.Label(
            self.root,
            text="AutoTaskStudio 输入覆盖测试靶场",
            font=("Microsoft YaHei UI", 18, "bold"),
        ).pack(anchor="w", padx=16, pady=(12, 4))

        ttk.Label(
            self.root,
            text="用于测试 Recorder：动作录入、控件识别、图标匹配、页面变化幅度、确认节点候选。",
            font=("Microsoft YaHei UI", 10),
        ).pack(anchor="w", padx=16, pady=(0, 8))

        self.status_var = tk.StringVar(value="状态：等待操作")
        ttk.Label(self.root, textvariable=self.status_var, font=("Microsoft YaHei UI", 11, "bold")).pack(anchor="w", padx=16, pady=(0, 8))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=8)

        self.tab_actions = ttk.Frame(self.notebook)
        self.tab_visual = ttk.Frame(self.notebook)
        self.tab_dynamic = ttk.Frame(self.notebook)
        self.tab_log = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_actions, text="动作录入")
        self.notebook.add(self.tab_visual, text="视觉识别")
        self.notebook.add(self.tab_dynamic, text="页面变化")
        self.notebook.add(self.tab_log, text="日志")

        self._build_actions_tab(self.tab_actions)
        self._build_visual_tab(self.tab_visual)
        self._build_dynamic_tab(self.tab_dynamic)
        self._build_log_tab(self.tab_log)

    def _section(self, parent: tk.Widget, text: str) -> ttk.LabelFrame:
        frame = ttk.LabelFrame(parent, text=text)
        frame.pack(fill="x", padx=10, pady=8)
        return frame

    def _two_cols(self, parent: tk.Widget):
        left = ttk.Frame(parent)
        right = ttk.Frame(parent)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        right.pack(side="right", fill="both", expand=True, padx=(6, 0))
        return left, right

    # Tab 1
    def _build_actions_tab(self, tab: ttk.Frame) -> None:
        left, right = self._two_cols(tab)
        self._build_basic_actions(left)
        self._build_wait_input(left)
        self._build_scroll_area(left)
        self._build_drag_area(right)
        self._build_select_area(right)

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
        self.listbox = tk.Listbox(list_frame, height=8, font=("Microsoft YaHei UI", 10))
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
        ttk.Label(frame, text="把蓝色方块拖到右侧目标框。点“拖我”文字也可以拖。").pack(anchor="w", padx=8, pady=(8, 4))
        self.canvas = tk.Canvas(frame, height=190, bg="#f5f5f5")
        self.canvas.pack(fill="x", padx=8, pady=8)
        self.drag_rect = self.canvas.create_rectangle(30, 65, 95, 130, fill="#4A90E2", outline="#1F4E79", tags=("drag_source",))
        self.drag_text = self.canvas.create_text(62, 98, text="拖我", fill="white", font=("Microsoft YaHei UI", 10, "bold"), tags=("drag_source",))
        self.drop_rect = self.canvas.create_rectangle(310, 50, 480, 140, outline="#4CAF50", width=3)
        self.canvas.create_text(395, 95, text="D1 拖拽目标区", fill="#2E7D32", font=("Microsoft YaHei UI", 11, "bold"))
        self.canvas.tag_bind("drag_source", "<ButtonPress-1>", self.drag_press)
        self.canvas.tag_bind("drag_source", "<B1-Motion>", self.drag_motion)
        self.canvas.tag_bind("drag_source", "<ButtonRelease-1>", self.drag_release)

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

        ttk.Label(frame, text="E5 滑块：").grid(row=3, column=0, padx=8, pady=8, sticky="w")
        self.scale = ttk.Scale(frame, from_=0, to=100, orient="horizontal", command=self.on_slider)
        self.scale.grid(row=3, column=1, padx=8, pady=8, sticky="ew")
        frame.columnconfigure(1, weight=1)

    # Tab 2
    def _build_visual_tab(self, tab: ttk.Frame) -> None:
        left, right = self._two_cols(tab)
        self._build_icon_match_area(left)
        self._build_ocr_area(left)
        self._build_color_area(right)
        self._build_roi_area(right)

    def _build_icon_match_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "G. 图标 / TemplateMatch 测试")
        ttk.Label(frame, text="纯图形目标，用来测试 crop/template/icon 匹配。").pack(anchor="w", padx=8, pady=(8, 4))
        c = tk.Canvas(frame, height=140, bg="#ffffff")
        c.pack(fill="x", padx=8, pady=8)
        self.icon_canvas = c

        star_pts = self._star_points(65, 60, 30, 13, 5)
        c.create_polygon(star_pts, fill="#2D7FF9", outline="#0B3D91", width=2, tags=("icon_star", "icon_clickable"))
        c.create_text(65, 110, text="G1 星形图标", font=("Microsoft YaHei UI", 9))

        c.create_polygon([175, 32, 175, 88, 228, 60], fill="#26A65B", outline="#0B6B33", width=2, tags=("icon_play", "icon_clickable"))
        c.create_text(200, 110, text="G2 播放图标", font=("Microsoft YaHei UI", 9))

        c.create_oval(300, 35, 355, 90, fill="#E94B5F", outline="#8E1D2C", width=2, tags=("icon_circle", "icon_clickable"))
        c.create_text(328, 110, text="G3 圆形图标", font=("Microsoft YaHei UI", 9))

        c.create_rectangle(410, 35, 470, 90, fill="#FFB000", outline="#8A5A00", width=2, tags=("icon_square", "icon_clickable"))
        c.create_text(440, 110, text="G4 色块图标", font=("Microsoft YaHei UI", 9))

        c.tag_bind("icon_star", "<Button-1>", lambda e: self.set_status("G1 星形图标点击成功", "icon_star_click"))
        c.tag_bind("icon_play", "<Button-1>", lambda e: self.set_status("G2 播放图标点击成功", "icon_play_click"))
        c.tag_bind("icon_circle", "<Button-1>", lambda e: self.set_status("G3 圆形图标点击成功", "icon_circle_click"))
        c.tag_bind("icon_square", "<Button-1>", lambda e: self.set_status("G4 色块图标点击成功", "icon_square_click"))

    def _build_ocr_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "O. OCR 文本测试")
        ttk.Label(frame, text="O1 游戏名称：妮姬：胜利女神", font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        ttk.Label(frame, text="O2 按钮文字：开始加速", font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        ttk.Label(frame, text="O3 状态文字：已加速 / 加速中 / 暂停时长", font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", padx=8, pady=8)
        ttk.Button(frame, text="O4 点击 OCR 文字旁按钮", command=lambda: self.set_status("O4 OCR 文字旁按钮点击成功", "ocr_button_click")).pack(anchor="w", padx=8, pady=8)

    def _build_color_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "K. 颜色 / 状态块测试")
        c = tk.Canvas(frame, height=110, bg="#ffffff")
        c.pack(fill="x", padx=8, pady=8)
        c.create_rectangle(30, 25, 110, 85, fill="#22C55E", outline="#166534", tags=("green_status",))
        c.create_text(70, 95, text="K1 绿色可用")
        c.create_rectangle(160, 25, 240, 85, fill="#EF4444", outline="#7F1D1D", tags=("red_status",))
        c.create_text(200, 95, text="K2 红色失败")
        c.tag_bind("green_status", "<Button-1>", lambda e: self.set_status("K1 绿色状态点击", "green_status_click"))
        c.tag_bind("red_status", "<Button-1>", lambda e: self.set_status("K2 红色状态点击", "red_status_click"))

    def _build_roi_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "R. ROI 局部区域测试")
        ttk.Label(frame, text="R1 左侧区域：目标文字 A").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(frame, text="R2 右侧区域：目标文字 A").grid(row=0, column=1, padx=8, pady=8, sticky="w")
        ttk.Label(frame, text="同样文字出现在两个位置，测试是否需要 ROI。").grid(row=1, column=0, columnspan=2, padx=8, pady=8, sticky="w")

    # Tab 3
    def _build_dynamic_tab(self, tab: ttk.Frame) -> None:
        left, right = self._two_cols(tab)
        self._build_page_change_area(left)
        self._build_dynamic_element_area(left)
        self._build_popup_area(right)
        self._build_table_area(right)

    def _build_page_change_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "I. 页面变化幅度测试")
        ttk.Label(frame, text="用于测试：小变化不要误判成新页面；大变化应识别为新节点/新状态。").pack(anchor="w", padx=8, pady=(8, 4))

        ttk.Button(frame, text="I1 小变化：只改状态文字/计数", command=self.small_change).pack(anchor="w", padx=8, pady=4)
        ttk.Button(frame, text="I2 中变化：展开/收起局部面板", command=self.medium_change).pack(anchor="w", padx=8, pady=4)
        ttk.Button(frame, text="I3 大变化：切换到详情页", command=lambda: self.large_page_change("detail")).pack(anchor="w", padx=8, pady=4)
        ttk.Button(frame, text="I4 大变化：切换回首页", command=lambda: self.large_page_change("home")).pack(anchor="w", padx=8, pady=4)
        ttk.Button(frame, text="I5 位置变化：同一目标移动位置", command=self.layout_shift).pack(anchor="w", padx=8, pady=4)
        ttk.Button(frame, text="I6 列表内容刷新：文本大量变化", command=self.refresh_content).pack(anchor="w", padx=8, pady=4)

        self.change_counter_var = tk.StringVar(value="I1 小变化计数：0")
        ttk.Label(frame, textvariable=self.change_counter_var, font=("Microsoft YaHei UI", 10, "bold")).pack(anchor="w", padx=8, pady=6)

        self.medium_panel = ttk.Label(frame, text="I2 局部面板：当前隐藏/未展开", relief="ridge", padding=8)
        self.medium_panel.pack(anchor="w", padx=8, pady=6)

        self.page_canvas = tk.Canvas(frame, height=170, bg="#F8FAFC")
        self.page_canvas.pack(fill="x", padx=8, pady=8)
        self._draw_home_page()

    def _build_dynamic_element_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "J. 动态出现 / Enable 测试")
        ttk.Button(frame, text="J1 显示隐藏按钮", command=self.show_dynamic_button).grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        self.dynamic_btn_holder = ttk.Frame(frame)
        self.dynamic_btn_holder.grid(row=1, column=0, padx=8, pady=4, sticky="ew")

        ttk.Button(frame, text="J2 2 秒后启用按钮", command=self.enable_delayed_button_later).grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        self.delayed_button = ttk.Button(frame, text="J3 延迟启用目标", command=lambda: self.set_status("J3 延迟按钮点击成功", "delayed_button_click"))
        self.delayed_button.state(["disabled"])
        self.delayed_button.grid(row=1, column=1, padx=8, pady=4, sticky="ew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

    def _build_popup_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "P. 弹窗 / Overlay 测试")
        ttk.Button(frame, text="P1 显示简单弹窗", command=self.show_fake_popup).pack(anchor="w", padx=8, pady=8)
        ttk.Button(frame, text="P2 显示遮挡面板", command=self.show_overlay).pack(anchor="w", padx=8, pady=8)

    def _build_table_area(self, parent: tk.Widget) -> None:
        frame = self._section(parent, "T. 表格 / 列表行测试")
        self.table = ttk.Treeview(frame, columns=("name", "state"), show="headings", height=7)
        self.table.heading("name", text="任务名称")
        self.table.heading("state", text="状态")
        self.table.column("name", width=180)
        self.table.column("state", width=120)
        rows = [
            ("T1 每日签到", "未完成"),
            ("T2 胜利女神", "可执行"),
            ("T3 开始加速", "等待"),
            ("T4 领取奖励", "已完成"),
        ]
        for row in rows:
            self.table.insert("", "end", values=row)
        self.table.pack(fill="x", padx=8, pady=8)
        self.table.bind("<<TreeviewSelect>>", self.on_table_select)

    def _build_log_tab(self, tab: ttk.Frame) -> None:
        frame = self._section(tab, "F. 本地事件日志")
        ttk.Label(frame, text="此日志只给人看，不替代 Recorder 的 events.jsonl。").pack(anchor="w", padx=8, pady=(8, 4))
        self.log_text = tk.Text(frame, height=24, wrap="word", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Button(frame, text="F1 清空显示日志", command=self.clear_log_display).pack(anchor="e", padx=8, pady=(0, 8))

    def _star_points(self, cx, cy, r_outer, r_inner, n):
        pts = []
        for i in range(n * 2):
            angle = -math.pi / 2 + i * math.pi / n
            r = r_outer if i % 2 == 0 else r_inner
            pts.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
        return pts

    # Actions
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

    def on_slider(self, value) -> None:
        self.log("slider_change", value=float(value))

    def on_long_press_start(self, _event=None) -> None:
        self.long_press_start = time.time()
        self.log("long_press_start")

    def on_long_press_end(self, _event=None) -> None:
        if self.long_press_start is None:
            return
        duration = time.time() - self.long_press_start
        self.long_press_start = None
        self.set_status(f"A4 长按{'成功' if duration >= 1.0 else '太短'}：{duration:.2f}s", "long_press_success" if duration >= 1.0 else "long_press_short", duration=duration)

    def drag_press(self, event) -> None:
        self.drag_last = (event.x, event.y)
        self.log("drag_start", x=event.x, y=event.y)

    def drag_motion(self, event) -> None:
        if self.drag_last is None:
            return
        x0, y0 = self.drag_last
        dx, dy = event.x - x0, event.y - y0
        self.canvas.move("drag_source", dx, dy)
        self.drag_last = (event.x, event.y)

    def drag_release(self, event) -> None:
        coords = self.canvas.coords(self.drag_rect)
        cx = (coords[0] + coords[2]) / 2
        cy = (coords[1] + coords[3]) / 2
        drop = self.canvas.coords(self.drop_rect)
        inside = drop[0] <= cx <= drop[2] and drop[1] <= cy <= drop[3]
        self.set_status("D1 拖拽成功" if inside else "D1 拖拽未到目标区", "drag_success" if inside else "drag_miss", center_x=cx, center_y=cy)
        self.drag_last = None

    # Page changes
    def small_change(self) -> None:
        self.small_counter += 1
        self.change_counter_var.set(f"I1 小变化计数：{self.small_counter}")
        self.set_status("I1 小变化：只改计数", "small_page_change", counter=self.small_counter)

    def medium_change(self) -> None:
        old = self.medium_panel.cget("text")
        new = "I2 局部面板：已展开，出现少量新内容" if "隐藏" in old or "未展开" in old else "I2 局部面板：当前隐藏/未展开"
        self.medium_panel.configure(text=new)
        self.set_status("I2 中变化：局部面板切换", "medium_page_change", text=new)

    def large_page_change(self, mode: str) -> None:
        if mode == "detail":
            self._draw_detail_page()
            self.set_status("I3 大变化：详情页已显示", "large_page_change", page="detail")
        else:
            self._draw_home_page()
            self.set_status("I4 大变化：首页已显示", "large_page_change", page="home")

    def layout_shift(self) -> None:
        self.layout_shifted = not self.layout_shifted
        self.page_canvas.delete("move_target")
        x = 410 if self.layout_shifted else 80
        self.page_canvas.create_rectangle(x, 120, x + 120, 155, fill="#DDD6FE", outline="#6D28D9", tags=("move_target",))
        self.page_canvas.create_text(x + 60, 138, text="I5 同一目标", fill="#4C1D95", tags=("move_target",))
        self.set_status("I5 位置变化：同一目标移动", "layout_shift", shifted=self.layout_shifted)

    def refresh_content(self) -> None:
        self.page_canvas.delete("refresh_text")
        self.page_canvas.create_text(300, 35, text=f"I6 列表刷新：版本 {self.small_counter + 1}", font=("Microsoft YaHei UI", 14, "bold"), tags=("refresh_text",))
        for i in range(5):
            self.page_canvas.create_text(300, 65 + i * 18, text=f"刷新后项目 {i+1}: 动态内容", tags=("refresh_text",))
        self.set_status("I6 列表内容刷新", "content_refresh")

    def _draw_home_page(self) -> None:
        c = self.page_canvas
        c.delete("all")
        c.create_rectangle(15, 15, 530, 160, fill="#EFF6FF", outline="#60A5FA")
        c.create_text(100, 40, text="首页 Home", font=("Microsoft YaHei UI", 16, "bold"), fill="#1D4ED8")
        c.create_text(135, 75, text="I4 大变化：回到首页", font=("Microsoft YaHei UI", 11))
        c.create_rectangle(80, 120, 200, 155, fill="#DDD6FE", outline="#6D28D9", tags=("move_target",))
        c.create_text(140, 138, text="I5 同一目标", fill="#4C1D95", tags=("move_target",))

    def _draw_detail_page(self) -> None:
        c = self.page_canvas
        c.delete("all")
        c.create_rectangle(15, 15, 530, 160, fill="#FEF2F2", outline="#F87171")
        c.create_text(120, 38, text="详情页 Detail", font=("Microsoft YaHei UI", 16, "bold"), fill="#B91C1C")
        for i, text in enumerate(["详情标题：胜利女神", "按钮：开始加速", "状态：等待确认", "说明：页面变化很大，应识别为新节点/新状态"]):
            c.create_text(190, 68 + i * 22, text=text, font=("Microsoft YaHei UI", 11))

    def show_dynamic_button(self) -> None:
        if not self.dynamic_button_visible:
            ttk.Button(self.dynamic_btn_holder, text="J1 隐藏后出现的按钮", command=lambda: self.set_status("J1 动态按钮点击成功", "dynamic_button_click")).pack(fill="x")
            self.dynamic_button_visible = True
        self.set_status("J1 动态按钮已出现", "dynamic_button_shown")

    def enable_delayed_button_later(self) -> None:
        self.delayed_button.state(["disabled"])
        self.set_status("J2 开始等待启用按钮", "enable_later_started")
        self.root.after(2000, self.enable_delayed_button_now)

    def enable_delayed_button_now(self) -> None:
        self.delayed_button.state(["!disabled"])
        self.set_status("J3 延迟启用目标已可点击", "enable_later_finished")

    def show_fake_popup(self) -> None:
        pop = tk.Toplevel(self.root)
        pop.title("P1 简单弹窗")
        pop.geometry("300x150")
        ttk.Label(pop, text="P1 弹窗内容：确认操作", font=("Microsoft YaHei UI", 11, "bold")).pack(padx=20, pady=(20, 10))
        ttk.Button(pop, text="关闭弹窗", command=lambda: (self.set_status("P1 弹窗已关闭", "popup_closed"), pop.destroy())).pack(pady=8)
        self.log("popup_opened")

    def show_overlay(self) -> None:
        overlay = tk.Toplevel(self.root)
        overlay.title("P2 遮挡面板")
        overlay.geometry("420x220")
        overlay.attributes("-topmost", True)
        ttk.Label(overlay, text="P2 遮挡面板 / Overlay", font=("Microsoft YaHei UI", 14, "bold")).pack(pady=(24, 10))
        ttk.Label(overlay, text="用于测试目标被遮挡、弹窗优先级、关闭后继续。").pack(pady=8)
        ttk.Button(overlay, text="关闭遮挡面板", command=lambda: (self.set_status("P2 遮挡面板已关闭", "overlay_closed"), overlay.destroy())).pack(pady=12)
        self.log("overlay_opened")

    def on_table_select(self, _event=None) -> None:
        sel = self.table.selection()
        if not sel:
            return
        values = self.table.item(sel[0], "values")
        self.set_status(f"T 表格选择：{values[0]} / {values[1]}", "table_select", name=values[0], state=values[1])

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
