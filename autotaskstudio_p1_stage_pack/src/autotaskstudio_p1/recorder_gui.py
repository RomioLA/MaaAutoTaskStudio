# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import os
import queue
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from pynput import mouse

from . import __version__
from .capture import capture_window_image, crop_around
from .trace_io import append_jsonl, create_trace_dir, now_iso, safe_rel, write_json
from .win32_window import WindowInfo, find_best_window, find_windows_by_keyword


DEFAULT_CROP_SIZE = 160
DEFAULT_POST_DELAY_MS = 300
PREBUFFER_INTERVAL_SEC = 0.35


class RecorderState:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.recording = False
        self.target_keyword = ""
        self.trace_dir: Optional[Path] = None
        self.events_file: Optional[Path] = None
        self.click_count = 0
        self.prebuffer_image = None
        self.prebuffer_time: Optional[str] = None
        self.last_window: Optional[WindowInfo] = None

    def reset_for_new_trace(self, keyword: str, trace_dir: Path) -> None:
        with self.lock:
            self.recording = True
            self.target_keyword = keyword
            self.trace_dir = trace_dir
            self.events_file = trace_dir / "events.jsonl"
            self.click_count = 0
            self.prebuffer_image = None
            self.prebuffer_time = None
            self.last_window = None

    def stop(self) -> None:
        with self.lock:
            self.recording = False

    def is_recording(self) -> bool:
        with self.lock:
            return self.recording

    def set_prebuffer(self, img, ts: str, win: WindowInfo) -> None:
        with self.lock:
            self.prebuffer_image = img.copy()
            self.prebuffer_time = ts
            self.last_window = win

    def get_prebuffer(self):
        with self.lock:
            img = self.prebuffer_image.copy() if self.prebuffer_image else None
            return img, self.prebuffer_time, self.last_window

    def next_click_index(self) -> int:
        with self.lock:
            self.click_count += 1
            return self.click_count

    def snapshot_config(self):
        with self.lock:
            return self.recording, self.target_keyword, self.trace_dir, self.events_file


class RecorderApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AutoTaskStudio P1 Recorder")
        self.root.geometry("900x650")

        self.state = RecorderState()
        self.ui_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self.stop_event = threading.Event()
        self.mouse_listener: Optional[mouse.Listener] = None
        self.prebuffer_thread: Optional[threading.Thread] = None

        self.keyword_var = tk.StringVar(value="雷神加速器")
        self.output_root_var = tk.StringVar(value=str(Path.cwd() / "traces"))
        self.status_var = tk.StringVar(value="未录制")
        self.window_var = tk.StringVar(value="未查找")
        self.count_var = tk.StringVar(value="0")
        self.trace_var = tk.StringVar(value="")

        self._build_ui()
        self._start_mouse_listener()
        self._pump_ui_queue()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        row1 = ttk.Frame(main)
        row1.pack(fill=tk.X)

        ttk.Label(row1, text="目标窗口标题关键词：").pack(side=tk.LEFT)
        ttk.Entry(row1, textvariable=self.keyword_var, width=38).pack(side=tk.LEFT, padx=(4, 8))
        ttk.Button(row1, text="查找窗口", command=self.find_window_once).pack(side=tk.LEFT)
        ttk.Button(row1, text="列出匹配", command=self.list_matching_windows).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(row1, text="截一张目标窗口", command=self.snapshot_once).pack(side=tk.LEFT, padx=(8, 0))

        row2 = ttk.Frame(main)
        row2.pack(fill=tk.X, pady=(8, 0))

        ttk.Label(row2, text="输出根目录：").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.output_root_var, width=70).pack(side=tk.LEFT, padx=(4, 8))
        ttk.Button(row2, text="打开", command=self.open_output_root).pack(side=tk.LEFT)

        row3 = ttk.Frame(main)
        row3.pack(fill=tk.X, pady=(10, 0))

        self.start_btn = ttk.Button(row3, text="开始录制", command=self.start_recording)
        self.start_btn.pack(side=tk.LEFT)
        self.stop_btn = ttk.Button(row3, text="停止录制", command=self.stop_recording, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(8, 0))

        status_frame = ttk.LabelFrame(main, text="状态", padding=8)
        status_frame.pack(fill=tk.X, pady=(12, 0))
        self._add_status_line(status_frame, "录制状态：", self.status_var)
        self._add_status_line(status_frame, "目标窗口：", self.window_var)
        self._add_status_line(status_frame, "点击数量：", self.count_var)
        self._add_status_line(status_frame, "当前 trace：", self.trace_var)

        log_frame = ttk.LabelFrame(main, text="日志", padding=8)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(12, 0))
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        self.log(f"AutoTaskStudio P1 Recorder version={__version__}")
        self.log("提示：vivo 投屏窗口请先用 run_probe_windows.ps1 找标题关键词。")
        self.log("提示：如遇权限/监听问题，请用管理员 PowerShell 运行。")

    def _add_status_line(self, parent: ttk.Frame, label: str, var: tk.StringVar) -> None:
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=2)
        ttk.Label(row, text=label, width=14).pack(side=tk.LEFT)
        ttk.Label(row, textvariable=var).pack(side=tk.LEFT, fill=tk.X, expand=True)

    def log(self, text: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{ts}] {text}\n")
        self.log_text.see(tk.END)

    def post_log(self, text: str) -> None:
        self.ui_queue.put(("log", text))

    def _pump_ui_queue(self) -> None:
        try:
            while True:
                kind, payload = self.ui_queue.get_nowait()
                if kind == "log":
                    self.log(str(payload))
                elif kind == "status":
                    self.status_var.set(str(payload))
                elif kind == "window":
                    self.window_var.set(str(payload))
                elif kind == "count":
                    self.count_var.set(str(payload))
                elif kind == "trace":
                    self.trace_var.set(str(payload))
        except queue.Empty:
            pass
        self.root.after(100, self._pump_ui_queue)

    def find_window_once(self) -> Optional[WindowInfo]:
        keyword = self.keyword_var.get().strip()
        if not keyword:
            messagebox.showwarning("缺少关键词", "请先输入目标窗口标题关键词。")
            return None

        win = find_best_window(keyword)
        if not win:
            self.window_var.set("未找到")
            self.log(f"未找到窗口：{keyword}")
            return None

        self.window_var.set(f"{win.title} {win.rect}")
        self.log(f"找到窗口：HWND={win.hwnd} TITLE={win.title} RECT={win.rect}")
        return win

    def list_matching_windows(self) -> None:
        keyword = self.keyword_var.get().strip()
        wins = find_windows_by_keyword(keyword)
        self.log(f"匹配窗口数量：{len(wins)} keyword={keyword!r}")
        for win in wins[:30]:
            self.log(f"  HWND={win.hwnd} RECT={win.rect} SIZE={win.width}x{win.height} TITLE={win.title}")
        if len(wins) > 30:
            self.log("  只显示前 30 个匹配窗口。")

    def snapshot_once(self) -> None:
        win = self.find_window_once()
        if not win:
            return
        out_root = Path(self.output_root_var.get()).expanduser()
        out_dir = out_root / "_manual_snapshots"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        try:
            img = capture_window_image(win)
            img.save(path)
            self.log(f"已保存目标窗口截图：{path}")
        except Exception as exc:
            self.log(f"截图失败：{exc}")
            messagebox.showerror("截图失败", str(exc))

    def open_output_root(self) -> None:
        path = Path(self.output_root_var.get()).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(path))  # type: ignore[attr-defined]
        except Exception as exc:
            messagebox.showerror("打开失败", str(exc))

    def start_recording(self) -> None:
        keyword = self.keyword_var.get().strip()
        if not keyword:
            messagebox.showwarning("缺少关键词", "请先输入目标窗口标题关键词。")
            return

        win = self.find_window_once()
        if not win:
            messagebox.showwarning("未找到窗口", "没有找到目标窗口。")
            return

        output_root = Path(self.output_root_var.get()).expanduser()
        trace_dir = create_trace_dir(output_root)

        manifest = {
            "app": "AutoTaskStudio P1 Recorder",
            "version": __version__,
            "started_at": now_iso(),
            "target_keyword": keyword,
            "initial_window": win.to_json(),
            "settings": {
                "crop_size": DEFAULT_CROP_SIZE,
                "post_delay_ms": DEFAULT_POST_DELAY_MS,
                "prebuffer_interval_sec": PREBUFFER_INTERVAL_SEC,
            },
            "notes": [
                "P1 trace. Focus on click/screenshot/crop/events.",
                "vivo projection is treated as normal Win32 window in this stage.",
            ],
        }
        write_json(trace_dir / "manifest.json", manifest)
        (trace_dir / "events.jsonl").write_text("", encoding="utf-8")
        (trace_dir / "notes.md").write_text(
            "# Trace Notes\n\n"
            "- P1 recording trace.\n"
            "- Validate with run_validate_trace.ps1.\n"
            "- Convert to draft steps with run_events_to_steps.ps1.\n",
            encoding="utf-8",
        )

        self.state.reset_for_new_trace(keyword, trace_dir)
        self.stop_event.clear()
        self.prebuffer_thread = threading.Thread(target=self._prebuffer_loop, daemon=True)
        self.prebuffer_thread.start()

        self.status_var.set("录制中")
        self.window_var.set(f"{win.title} {win.rect}")
        self.count_var.set("0")
        self.trace_var.set(str(trace_dir))
        self.start_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)
        self.log(f"开始录制：{trace_dir}")

    def stop_recording(self) -> None:
        self.state.stop()
        self.stop_event.set()
        self.status_var.set("已停止")
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.log("已停止录制。")

    def _start_mouse_listener(self) -> None:
        def on_click(x: int, y: int, button: mouse.Button, pressed: bool) -> None:
            if not pressed:
                return
            if button != mouse.Button.left:
                return
            self._handle_mouse_click(int(x), int(y), "left")

        self.mouse_listener = mouse.Listener(on_click=on_click)
        self.mouse_listener.daemon = True
        self.mouse_listener.start()

    def _prebuffer_loop(self) -> None:
        while self.state.is_recording() and not self.stop_event.is_set():
            try:
                recording, keyword, _, _ = self.state.snapshot_config()
                if not recording:
                    break
                win = find_best_window(keyword)
                if win:
                    img = capture_window_image(win)
                    self.state.set_prebuffer(img, now_iso(), win)
                    self.ui_queue.put(("window", f"{win.title} {win.rect}"))
                else:
                    self.ui_queue.put(("window", "录制中，但未找到目标窗口"))
            except Exception as exc:
                self.post_log(f"预截图失败：{exc}")
            time.sleep(PREBUFFER_INTERVAL_SEC)

    def _handle_mouse_click(self, screen_x: int, screen_y: int, button_name: str) -> None:
        recording, keyword, trace_dir, events_file = self.state.snapshot_config()
        if not recording or not trace_dir or not events_file:
            return

        try:
            win = find_best_window(keyword)
            if not win:
                self.post_log("点击被忽略：目标窗口未找到。")
                return

            if not win.contains_screen_xy(screen_x, screen_y):
                return

            rel_x, rel_y = win.to_relative_xy(screen_x, screen_y)
            idx = self.state.next_click_index()

            screenshot_dir = trace_dir / "screenshots"
            crop_dir = trace_dir / "crops"
            pre_path = screenshot_dir / f"click_{idx:04d}_pre.png"
            post_path = screenshot_dir / f"click_{idx:04d}_after.png"
            crop_path = crop_dir / f"click_{idx:04d}_crop.png"

            pre_img, pre_ts, pre_win = self.state.get_prebuffer()
            if pre_img is None or pre_win is None:
                pre_img = capture_window_image(win)
                pre_ts = now_iso()
                pre_win = win

            pre_img.save(pre_path)

            time.sleep(DEFAULT_POST_DELAY_MS / 1000.0)
            post_img = capture_window_image(win)
            post_img.save(post_path)

            crop_img, crop_box = crop_around(post_img, rel_x, rel_y, DEFAULT_CROP_SIZE)
            crop_img.save(crop_path)

            event = {
                "type": "mouse_click",
                "button": button_name,
                "index": idx,
                "time": now_iso(),
                "screen_xy": [screen_x, screen_y],
                "window_relative_xy": [rel_x, rel_y],
                "window_title": win.title,
                "window_hwnd": win.hwnd,
                "window_rect": list(win.rect),
                "prebuffer_time": pre_ts,
                "prebuffer_window_title": pre_win.title,
                "prebuffer_window_rect": list(pre_win.rect),
                "pre_screenshot": safe_rel(pre_path, trace_dir),
                "post_screenshot": safe_rel(post_path, trace_dir),
                "crop": safe_rel(crop_path, trace_dir),
                "crop_box_in_window": list(crop_box),
                "crop_size_requested": DEFAULT_CROP_SIZE,
                "post_delay_ms": DEFAULT_POST_DELAY_MS,
            }
            append_jsonl(events_file, event)

            self.ui_queue.put(("count", str(idx)))
            self.post_log(
                f"记录点击 #{idx}: screen=({screen_x},{screen_y}) "
                f"rel=({rel_x},{rel_y}) crop={safe_rel(crop_path, trace_dir)}"
            )

        except Exception as exc:
            self.post_log(f"记录点击失败：{exc}")
            self.post_log(traceback.format_exc())

    def on_close(self) -> None:
        try:
            if self.state.is_recording():
                self.stop_recording()
        except Exception:
            pass
        try:
            if self.mouse_listener:
                self.mouse_listener.stop()
        except Exception:
            pass
        self.root.destroy()


def main() -> int:
    root = tk.Tk()
    _ = RecorderApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
