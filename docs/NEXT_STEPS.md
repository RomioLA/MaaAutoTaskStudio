# NEXT_STEPS.md

当前阶段：P2。

当前工作包：P2-1：录入能力覆盖 / Input Coverage Audit。

已通过小节：P2-0a：Pipeline 草稿导出。

已通过小节：P2-0b：Maa 项目骨架导出。

已通过小节：P2-0c：MaaPiCli happy path 回放。

当前小节：P2-1 Input Coverage Audit 准备。

当前代码包版本：P2-0c 临时 real-run wrapper / OCR patch 组合。不要把代码包版本当成阶段名。

下一步：执行 P2-1 Input Coverage Audit。P2-0 已完成 Freeze 文档收尾，可以冻结结束；不要继续扩展 P2-0。

最新结论：P1-B Freeze 新 trace 复测已通过，P1-B Output Review Fix 已完成，P1-B 可以冻结；P2-0a Output Review 已通过；P2-0b Output Review 和 Freeze Docs 已完成；P2-0c happy path 已通过；P2-0 已完成 Freeze 文档收尾，可以冻结结束。`trace_20260602_215943` 是 click + gesture 覆盖的 P2-0 输入基准 trace；`trace_20260603_100442` 是 click-only 样本。

P2-0c 成功 run：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0c\real_run\20260604_225051
```

关键结果：

- `p2_0c_run_happy_path.ps1` 输出 `judgement: happy_path_succeeded_current_ats`
- ran MaaPiCli: True
- ran real Maa: True
- `AllowRealWindowClick` 已使用
- `Resource.Loading.Succeeded`
- `Tasker.Task.Starting` entry=`ATS_Start`
- OCR model staged from `assets\resource\model\ocr`
- OCR model staged to `install\resource\model\ocr`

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

P2-0c 通过依赖临时 OCR patch：

- `trace_20260602_215943` 的 `p2_0b\maa_project\resource\pipeline\main.json` 中，`ATS_Click_002_step_002` / `ATS_Click_005_step_005` 被临时改为 OCR。
- `tools\p2_0c_run_happy_path.ps1` 已加入 OCR model staging 修复，把 `assets\resource\model\ocr` 复制到 `install\resource\model\ocr`。

技术债：

- P1-B 尚无 OCR enrichment。
- P2-0a exporter 尚不会自动根据 OCR 候选导出 OCR。
- P2-0b exporter 尚未正式导出 `resource\model\ocr`。
- 当前 P2-0c 成功是 happy path 成功，不代表广告 / 弹窗 / 异常分支已支持。

P2-0a / P2-0b / P2-0c 只是 P2-0 内部执行小节，不是新的独立大阶段。P2-0 已达到最小回放路线验证目标，可以冻结结束；后续真实 Maa 运行仍需用户明确批准。

## 当前下一步：P2-1 Input Coverage Audit

P2 新目标：

```text
录一遍，能自动生成一个有基本判断力、可解释、可继续编辑的 Maa Pipeline 初稿。
```

P2-1 的目标不是继续调 Maa，也不是继续扩展 P2-0，而是证明“用户做了什么，Recorder 至少完整记录下来”。

P2-1 覆盖动作：

- click
- double click
- right click
- long press
- drag / swipe
- wheel / scroll
- text input
- wait / 时间间隔
- hotkey
- 窗口前台 / 窗口信息
- 截图 / crop / 点击前后截图

P2-1 验收标的：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
```

非代码打开方式：

```text
双击 open_input_target.cmd
```

验收流程：

```text
打开 autotaskstudio_input_target v0.1.3
-> 录一次完整 trace
-> 做 Input Coverage Audit
-> 明确哪些动作进入 events.jsonl
-> 明确哪些动作进入 steps_p1b.json
-> 明确哪些动作丢失
-> 明确哪些动作只有截图证据但没有结构化数据
```

P2-1 不要求 MaaPiCli 成功，不要求真实窗口点击，不要求 UI 自动验证。

## P2 后续结构

- P2-0：Maa 最小回放路线，已完成并冻结。
- P2-1：录入能力覆盖，下一步优先做。
- P2-2：Pipeline Quality Plan + AI 辅助完善，把录入结果转成 `pipeline_plan.json`。
- P2-3：高质量 Maa Pipeline 导出，从 `pipeline_plan.json` 导出 Maa Pipeline。
- P2-4：失败证据与诊断，旧 P2 后半段移动到这里，不是取消。
- P3：AI 基于 P2-4 的 `failure_report` 提修复建议，用户确认后才写回。

详见：

```text
D:\codex\MaaLab\MaaLeigodMvp\docs\P2_REPLAN_PIPELINE_QUALITY.md
```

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

### 1. P2-1 Input Coverage Audit

下一步优先做 P2-1，不要继续在 P2-0 内扩大范围。

优先事项：

- 使用 `tools\test_targets\input_coverage_target` 作为本地测试靶场
- 由用户双击 `open_input_target.cmd` 打开靶场
- 录一次完整 trace
- 做 Input Coverage Audit
- 输出动作覆盖矩阵：进入 `events.jsonl` / 进入 `steps_p1b.json` / 丢失 / 只有截图证据
- 保留 P2-0 临时 OCR patch 和 exporter 技术债记录，但不要在 P2-1 开始前继续修 P2-0

基准输入：

```text
traces\trace_20260602_215943\p2_0b\maa_project\interface.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\pipeline\main.json
traces\trace_20260602_215943\p2_0b\maa_project\resource\image\ats_templates
traces\trace_20260602_215943\p2_0b\maa_project_export_report.md
```

P2-0a 的上游基准 trace 仍是 `trace_20260602_215943`。`trace_20260603_100442` 只作为 click-only 样本，不要求包含 gestures。

除非用户再次明确批准，不运行真实 Maa，不运行 MaaPiCli，不做 UI 验证，不点击真实窗口。

### 2. P2-0 技术债保留

P2-0 技术债暂时保留，不作为当前下一步：

- P1-B 尚无 OCR enrichment。
- P2-0a exporter 尚不会自动根据 OCR 候选导出 OCR。
- P2-0b exporter 尚未正式导出 `resource\model\ocr`。
- P2-0c 成功只是 happy path，不代表广告 / 弹窗 / 异常分支已支持。
- 旧 P2 后半段失败证据 / 诊断能力后移到 P2-4，不是取消。

### 3. Backlog：滚轮 / 截图遮挡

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

- 检查 P2-0 Freeze 文档是否准确
- 检查临时 OCR patch 与后续技术债是否写清楚
- 暂时不要运行真实 Maa
- 暂时不要运行 MaaPiCli

## 明确不要做

当前不要做：

- 不要进入完整 P2
- 不要把 P2-0b 写成新大阶段或“P2-0b v1 阶段”
- 不要运行真实 Maa
- 不要运行 MaaPiCli
- 不要做真实 Maa 运行
- 不要把 P2-0c happy path 成功解释为广告 / 弹窗 / 异常分支已支持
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
