# NEXT_STEPS.md

当前阶段：P2。

当前工作包：P2-0：Maa Pipeline 草稿导出 / 最小回放路线。

已通过小节：P2-0a：Pipeline 草稿导出。

已通过小节：P2-0b：Maa 项目骨架导出。

当前小节：P2-0b Freeze Docs。

当前代码包版本：`p2_0b_project_skeleton_exporter v0.1.1`。不要把 `v0.1.1` 当成阶段名，也不要写“P2-0b v1 阶段”。

下一步：P2-0 的 P2-0c 小节：MaaPiCli happy path 回放。

最新结论：P1-B Freeze 新 trace 复测已通过，P1-B Output Review Fix 已完成，P1-B 可以冻结；P2-0a Output Review 已通过；P2-0b Output Review 已通过。`trace_20260602_215943` 是 click + gesture 覆盖的 P2-0 输入基准 trace；`trace_20260603_100442` 是 click-only 样本。

P2-0b 已生成最小 Maa 项目骨架：

```text
traces\trace_20260602_215943\p2_0b\maa_project\interface.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\pipeline\main.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\image\ats_templates
traces\trace_20260602_215943\p2_0b\maa_project_export_report.md
```

P2-0b 检查结论：

- `interface.json` 是合法 JSON
- `main.json` 是合法 JSON
- task entry 是 `ATS_Start`
- `main.json` 节点为 `ATS_Start`、`ATS_Click_002_step_002`、`ATS_Click_005_step_005`
- `$schema` / metadata 没有被当成 Maa 节点
- 2 个模板图已复制到 `resource/image/ats_templates`
- Warnings: none
- 本轮没有运行 MaaPiCli、没有运行真实 Maa、没有 UI 验证

P2-0a / P2-0b / P2-0c 只是 P2-0 内部执行小节，不是新的独立大阶段。后续只能做文件级导出和静态检查；不要运行真实 Maa，不要运行 MaaPiCli，不要做 UI 验证，不要点击真实雷神 / vivo 窗口。

## 已完成

### P1-B 原始 click / crop / review 流程

已跑通原始 P1-B 流程：

```text
已有 trace
-> elements_candidates.json
-> review.html
-> elements_annotated.json
-> elements.json / steps_p1b.json
-> validate
```

### P1-A.5 swipe 后处理与 P1-B swipe 闭环

发现 vivo trace 中存在滑动操作，原先 P1-B 只按 click 处理会误把滑动识别成点击。

已加入 P1-A.5 swipe / gesture 后处理支持，并在 trace 上跑通。

validate 结果示例：

```text
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
```

仍有 warning，但不影响当前闭环：

```text
- element_002 name is empty
- gesture_002 name is empty
- gesture_003 name is empty
```

### P1-B Labeler Lite MVP / UX v1

P1-B Labeler Lite 最小闭环已通过，UX v1 小修也已安装并由用户手动验收通过。

工具文件：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
```

用户已手动确认：

- GUI 成功打开 trace
- 能显示 step
- 能区分 click / gesture
- 能编辑 `name` / `kind` / `action`
- 能保存 `elements_annotated.json` 和 `actions_annotated.json`
- 用户运行 finalize / validate 后通过

### P1-B Freeze 新 trace 复测

P1-B Freeze 新 trace 复测已通过。

用户通过 P1 Runner Lite v3 快捷启动器完成了一次新 trace 完整流程：

```text
录制 trace -> 生成 P1B 候选 -> Labeler Lite 标注 -> finalize -> validate
```

结果：

```text
[OK] P1-B swipe validation passed
```

结论：P1-B 主体流程已在新 trace 上复测通过，不是只对旧 trace 生效。P1 Runner Lite v3 已帮助用户完成完整流程复测。

### P1-B Output Review Fix

P1-B Output Review Fix 已完成。

改动点：

- `tools\p1b_finalize_annotations_swipe.py` 会生成增强版 `p1b_report.md`
- 报告包含 pass / warning / error、elements/actions/steps 数量、空 name、unknown、断链、fixed_point/template 数量、是否建议进入 P2-0a
- 空 name 只使用 `element_001` / `gesture_001` / `step_001` 这类机械 fallback，不猜业务语义
- gesture action 结构字段已规范为 `kind=gesture`

文件级验证结果：

```text
trace_20260602_215943: [OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
trace_20260603_100442: [OK] P1-B swipe validation passed: 6 element(s), 0 gesture action(s), 6 step(s)
```

结论：P1-B 可以冻结。

## 当前下一步优先级

### 1. P2-0c MaaPiCli happy path 回放

下一步建议是 P2-0 的 P2-0c 小节：MaaPiCli happy path 回放。

P2-0c 不能直接运行，必须先讨论风险边界，并由用户明确批准。

P2-0c 前置讨论至少包括：

- 是否允许运行 MaaPiCli
- 是否允许真实 Maa happy path 回放
- 运行目录、输入项目骨架和日志路径
- 失败时是否立即停止
- 是否禁止点击真实雷神 / vivo 窗口，或是否允许限定窗口范围

基准输入：

```text
traces\trace_20260602_215943\p2_0b\maa_project\interface.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\pipeline\main.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\image\ats_templates
traces\trace_20260602_215943\p2_0b\maa_project_export_report.md
```

P2-0a 的上游基准 trace 仍是 `trace_20260602_215943`。`trace_20260603_100442` 只作为 click-only 样本，不要求包含 gestures。

在用户批准 P2-0c 风险边界之前，不运行真实 Maa，不运行 MaaPiCli，不做 UI 验证，不点击真实窗口。

### 2. Backlog：滚轮 / 截图遮挡

不急着做，但需要记录：

- 录制器还不支持鼠标滚轮，需要后续支持 `wheel` / `scroll_up` / `scroll_down`
- 截图时可能被其他窗口覆盖，需要后续加入“注视模式 / 保持目标窗口置前模式”，默认打开，避免目标窗口被遮挡

## Codex 可以做的检查

Codex 可以做这些纯文件级检查：

- 检查 P1-B 基准 trace 输出文件是否存在
- 检查 `elements.json` / `actions.json` / `steps_p1b.json` / `p1b_report.md` 是否可读、可解析、字段是否足够
- 运行纯文件级 validate 命令
- 做最小必要修复
- 日常结果优先追加 `docs\STAGE_LOG.md`

## 用户应该手动测试什么

用户优先手动测试：

- P2-0a 文件级草稿是否能从 P1-B 基准 trace 生成
- 生成文件是否可读、可解析、字段是否来自 P1-B 输出
- 暂时不要运行真实 Maa
- 暂时不要运行 MaaPiCli

## 明确不要做

当前不要做：

- 不要进入完整 P2
- 不要把 P2-0b 写成新大阶段或“P2-0b v1 阶段”
- 不要运行真实 Maa
- 不要运行 MaaPiCli
- 不要做真实 Maa 运行
- 不要点击真实雷神窗口
- 不要点击真实 vivo 投屏窗口
- 不要做条件分支
- 不要做倒计时
- 不要做多页面状态
- 不要做复杂识别测试
- 不要接 OCR 模型
- 不要做多后端
- 不要重构 recorder 主流程
- 不要引入大型依赖
