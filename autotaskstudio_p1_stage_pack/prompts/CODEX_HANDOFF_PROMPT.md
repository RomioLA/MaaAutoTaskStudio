# Codex 接手 Prompt

请接手 `D:\codex\MaaLab\MaaLeigodMvp\autotaskstudio_p1_stage_pack`。

这是 AutoTaskStudio 的 P1 阶段实验包，不是正式主项目，不是 Maa 导出器。

请先读：

1. `autotaskstudio_p1_stage_pack\AGENTS.md`
2. `autotaskstudio_p1_stage_pack\PROJECT_CONTEXT.md`
3. `autotaskstudio_p1_stage_pack\README.md`
4. `autotaskstudio_p1_stage_pack\docs\P1_ACCEPTANCE.md`

本轮目标只有一个：

> 验证 P1 点击录制器能在本机运行，并最小修复兼容问题。

请运行：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\install_deps.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_probe_windows.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_recorder.ps1
```

然后让我手动在 GUI 里用 `雷神加速器` 或 vivo 投屏窗口关键词录制 2-3 次点击。

录制后，请帮我运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_validate_trace.ps1 -TraceDir <trace目录>
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_events_to_steps.ps1 -TraceDir <trace目录>
```

验收标准：

- `events.jsonl` 有点击记录
- `screen_xy` 和 `window_relative_xy` 合理
- `screenshots` 有点击前/后截图
- `crops` 是点击点附近区域
- `validate_trace.py` 通过
- 可以生成 `steps.json`

限制：

- 不要重写整个录制器
- 不要做完整 AutoTaskStudio 平台
- 不要做 Maa Pipeline 导出
- 不要做 OCR 候选
- 不要做模板候选
- 不要做复杂圆点标注
- vivo 投屏窗口第一版只当普通 Win32 窗口处理，不做 ADB，不做手机坐标映射
- 如遇权限问题，提示管理员 PowerShell
- 大输出命令必须限长
- 只做最小修复，并说明改了哪些文件
