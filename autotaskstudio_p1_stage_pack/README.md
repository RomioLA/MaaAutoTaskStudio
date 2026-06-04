# AutoTaskStudio P1 Stage Pack

这是 AutoTaskStudio 的 P1 阶段实验文件包，用于节省 Codex 额度。

它不是正式主项目，也不是 MaaFramework 导出器，而是 P1 的“示教录制数据底座”：

> 目标窗口 → 点击录制 → 前后截图 → crop → events.jsonl → trace 校验 → steps.json 草稿 → elements.json 人工标注雏形

## 当前实验对象

1. 雷神加速器窗口  
   推荐标题关键词：`雷神加速器`

2. vivo 办公套件手机投屏窗口  
   先用 `probe_windows.py` 找真实窗口标题关键词。第一版只按普通 Win32 窗口处理，不接 ADB，不做手机坐标映射。

## 目录结构

```text
autotaskstudio_p1_stage_pack/
├─ README.md
├─ AGENTS.md
├─ PROJECT_CONTEXT.md
├─ requirements.txt
├─ install_deps.ps1
├─ run_recorder.ps1
├─ run_probe_windows.ps1
├─ run_validate_trace.ps1
├─ run_events_to_steps.ps1
├─ run_annotate_elements.ps1
├─ docs/
│  ├─ P1_ACCEPTANCE.md
│  ├─ TRACE_FORMAT.md
│  └─ NEXT_ROUNDS.md
├─ prompts/
│  ├─ CODEX_HANDOFF_PROMPT.md
│  └─ CODEX_MINIMAL_VERIFY_PROMPT.md
└─ src/
   └─ autotaskstudio_p1/
      ├─ __init__.py
      ├─ win32_window.py
      ├─ capture.py
      ├─ trace_io.py
      ├─ recorder_gui.py
      ├─ probe_windows.py
      ├─ validate_trace.py
      ├─ events_to_steps.py
      └─ annotate_elements_gui.py
```

## 一键准备依赖

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\install_deps.ps1
```

## 查找窗口标题

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_probe_windows.ps1
```

## 启动录制器

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_recorder.ps1
```

如遇监听、截图、点击相关权限问题，使用管理员 PowerShell。

## 校验 trace

录制后，假设输出目录是：

```text
traces\trace_20260602_190000
```

运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_validate_trace.ps1 -TraceDir .\traces\trace_20260602_190000
```

## 生成 steps.json 草稿

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_events_to_steps.ps1 -TraceDir .\traces\trace_20260602_190000
```

会生成：

```text
traces\trace_xxx\steps.json
```

## 元素标注雏形

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_annotate_elements.ps1 -TraceDir .\traces\trace_20260602_190000
```

这个工具只做 P1 雏形：读取 crops，人工填写元素 id/name/类型/动作，保存 `elements.json`。不要把它当最终圆点标注 GUI。

## 本阶段不要做

- 不要做完整 AutoTaskStudio 平台
- 不要做 Maa Pipeline 导出
- 不要做复杂 OCR 候选
- 不要做复杂模板候选
- 不要做 ADB 手机坐标映射
- 不要重构 MaaFramework 实验项目
- 不要修改第三方源码
