# AGENTS.md - AutoTaskStudio P1 Stage Pack

## 项目定位

本目录是 AutoTaskStudio 的 P1 实验包，不是正式主项目。

当前只做“示教数据采集底座”：

1. 目标窗口探测
2. 点击录制
3. 点击前/后截图
4. 点击点附近 crop
5. events.jsonl
6. trace 校验
7. steps.json 草稿
8. elements.json 人工标注雏形

## 绝对不要做

- 不要做完整 AutoTaskStudio 平台
- 不要做 Maa Pipeline 导出
- 不要做 MaaEnd 项目生成
- 不要做 OCR 自动识别完整方案
- 不要做模板匹配完整方案
- 不要做复杂圆点标注系统
- 不要接 ADB
- 不要做 vivo 手机逻辑坐标映射
- 不要修改 MaaFramework 或第三方源码
- 不要引入大型依赖
- 不要重构目录结构

## 本轮 Codex 应做什么

优先做本机验证：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\install_deps.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_probe_windows.ps1
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_recorder.ps1
```

然后录制 2-3 次点击，检查：

- `events.jsonl`
- `screenshots/*.png`
- `crops/*.png`
- `manifest.json`

再运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_validate_trace.ps1 -TraceDir <trace目录>
powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_events_to_steps.ps1 -TraceDir <trace目录>
```

## 本机运行规则

- 雷神加速器窗口录制需要管理员 PowerShell；这与 MaaFramework 阶段点击雷神窗口需要管理员权限一致。
- vivo 投屏窗口第一版仍只按普通 Win32 窗口处理，不做 ADB，不做手机坐标映射。

## 已知非阻塞问题

- 中文窗口标题可能在部分 PowerShell/控制台/查看器里显示成乱码，例如 `雷神加速器` 显示为 `闆风鍔犻€熷櫒`。这不影响 P1 录制闭环，但后续可做小修复：确保 Python 文件、stdout 和 JSON 写入统一 UTF-8，并在启动脚本里设置 `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`。

## 修复原则

如果失败，只做最小兼容修复。

每次回答必须说明：

1. 失败原因
2. 改了哪些文件
3. 重新验证命令
4. 输出 trace 路径
5. 是否满足验收

## 输出限制

未知大输出命令必须限制长度，例如：

```powershell
Get-Content .\some.log -Tail 80
Get-ChildItem -Recurse | Select-Object -First 100
```

不要把大文件完整输出到对话里。
