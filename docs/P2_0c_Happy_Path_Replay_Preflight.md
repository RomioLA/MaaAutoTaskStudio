# P2-0c Happy Path Replay Preflight

当前阶段：P2  
当前工作包：P2-0  
当前小节：P2-0c preflight / risk-boundary planning  
当前代码包版本：p2_0c_preflight_happy_path v0.1.0

## 人话解释

P2-0c 的真正目标是用 MaaPiCli 跑一次最顺利的 happy path，但在真实运行前，先要确认 P2-0b 生成的 Maa 项目骨架没有明显结构问题，并把“能不能跑、谁来跑、会不会点击真实窗口、失败后看哪里”的边界说清楚。

本工具只做 preflight：读取文件、检查结构、生成报告和运行计划。它不会启动 MaaPiCli，不会点击真实窗口，不会做 UI 验证。

## 本轮做什么

- 检查 P2-0b 输出目录是否存在。
- 检查 `maa_project/interface.json` 是否是合法 JSON。
- 检查 `maa_project/resource/pipeline/main.json` 是否是合法 JSON。
- 检查 `ATS_Start` 是否能在 interface / pipeline 中对应。
- 检查 pipeline 顶层非 metadata 节点是否都是对象。
- 检查 pipeline 中引用的模板图片是否存在。
- 生成：
  - `p2_0c/p2_0c_preflight_report.json`
  - `p2_0c/p2_0c_replay_plan.md`

## 本轮不做什么

- 不运行 MaaPiCli。
- 不运行真实 Maa。
- 不点击真实雷神 / vivo 窗口。
- 不做 UI 自动验证。
- 不进入 P2-1。
- 不做 AI 修复。
- 不生成复杂状态机。

## 从项目根目录运行

运行目录：

```powershell
D:\codex\MaaLab\MaaLeigodMvp
```

命令：

```powershell
python .\tools\p2_0c_preflight_happy_path.py --project-root . --trace-dir .\traces\trace_20260602_215943
```

这条命令会修改文件吗？  
会。只会在 trace 下生成 P2-0c 报告文件：

```text
traces\trace_20260602_215943\p2_0c\p2_0c_preflight_report.json
traces\trace_20260602_215943\p2_0c\p2_0c_replay_plan.md
```

这条命令会点击真实窗口吗？  
不会。

这条命令会运行 MaaPiCli 吗？  
不会。

## 下一步

如果 preflight 通过，下一步仍然不是自动运行，而是讨论 P2-0c 风险边界：

- 哪个 trace / 导出项目用于 P2-0c？
- 目标窗口是否由用户手动打开并准备好？
- 这次是否允许点击真实窗口？
- 是用户手动运行，还是明确授权 Codex 运行？
- timeout 设置多少？
- 成功标准看哪个日志？
- 失败后只收集日志，还是允许进入 P2-1？

