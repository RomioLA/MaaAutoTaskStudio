# Codex 最小验证 Prompt

不要改代码，先只验证。

命令：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\install_deps.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_probe_windows.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_recorder.ps1
```

如果 GUI 能打开，请停下来让我手动录制，不要继续扩展功能。

录制完成后再运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_validate_trace.ps1 -TraceDir <trace目录>
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_events_to_steps.ps1 -TraceDir <trace目录>
```

只反馈：

1. 是否能运行
2. trace 目录
3. events/screenshot/crop 是否存在
4. 如果失败，最小失败原因是什么
