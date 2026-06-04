# STAGE_LOG.md

本文件记录 AutoTaskStudio / MaaLab 实验项目阶段变化。后续阶段变化只追加，不要重写历史。

## 2026-06-02 P1-A Recorder MVP 完成

P1-A 已通过。

已验证能力：

- GUI 能打开
- 能按窗口标题关键词找到目标窗口
- 能记录点击
- 能生成 `events.jsonl`
- 能保存 `screenshots` 和 `crops`
- `validate_trace` 通过
- `events_to_steps` 能生成 `steps.json`

通过 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_195736
```

说明：雷神窗口 / 管理员 PowerShell。

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145
```

说明：vivo 手机投屏窗口 / 管理员 PowerShell。

## 2026-06-02 P1-B 开始

当前阶段切换为 P1-B：元素标注与识别候选。

P1-B 最小闭环：

```text
已有 trace
-> 生成 elements_candidates.json
-> 生成 review.html 查看 crop
-> 用户人工标注 elements_annotated.json
-> 生成 elements.json / steps_p1b.json
-> validate 检查
```

阶段限制：

- 不进入 P2 Maa Pipeline 导出
- 不做完整 GUI
- 不做拖动框选工具
- 不接 OCR 模型
- 不做识别测试按钮
- 不重构 recorder 主流程

## 2026-06-02 P1-B 工具包加入

P1-B 工具包已加入并做过基础验证。

当前工具文件：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate.py
D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_USAGE.md
```

当前本地核查：

- `trace_20260602_195736` 有 P1-A 产物：`events.jsonl`、`steps.json`、`screenshots`、`crops`
- `trace_20260602_201145` 有 P1-A 产物：`events.jsonl`、`steps.json`、`screenshots`、`crops`

## 2026-06-02 长期上下文文档建立

新增长期上下文文档：

```text
D:\codex\MaaLab\MaaLeigodMvp\AGENTS.md
D:\codex\MaaLab\MaaLeigodMvp\PROJECT_CONTEXT.md
D:\codex\MaaLab\MaaLeigodMvp\docs\NEXT_STEPS.md
D:\codex\MaaLab\MaaLeigodMvp\docs\STAGE_LOG.md
D:\codex\MaaLab\MaaLeigodMvp\docs\CHATGPT_WEB_HANDOFF.md
```

目的：

- 让以后新开 Codex 对话快速知道项目状态
- 固定 Codex / 网页 ChatGPT / 用户三方分工
- 防止过早进入 P2
- 把 P1-B 下一步验收路径写清楚

## 2026-06-02 P1-B click / crop / review 流程跑通

P1-B 原始 click / crop / review 流程已跑通。

说明：

- 能基于已有 trace 生成 `elements_candidates.json`
- 能生成 `review.html` 查看 crop
- 能进行人工标注
- 能生成正式 P1-B 输出并 validate

## 2026-06-02 发现 swipe 不能按 click 处理

在 vivo trace 中发现滑动操作。

结论：原先 P1-B 只按 click 处理会误把滑动识别成点击，因此需要在 P1-B 前加入 P1-A.5 gesture / swipe 后处理。

## 2026-06-02 P1-A.5 swipe 后处理加入

已加入 P1-A.5 swipe / gesture 后处理支持。

相关工具文件包括：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1a5_gesture_postprocess.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_swipe_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates_swipe.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations_swipe.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate_swipe.py
```

## 2026-06-02 P1-B swipe 技术闭环通过

新 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
```

已完成：

- P1-A.5 gesture 后处理
- P1-B swipe candidates 生成
- actions / elements 人工标注
- finalize
- validate

validate 结果：

```text
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
```

仍有 warning：

```text
- element_002 name is empty
- gesture_002 name is empty
- gesture_003 name is empty
```

用户判断基本没问题，暂时不继续补名字。

当前结论：P1-B swipe 技术闭环通过。

## 2026-06-02 下一步转向 P1-B Labeler Lite

下一步建议优先做 P1-B Labeler Lite：轻量 GUI 标注工具。

目标：减少手改 JSON，支持查看 crop / screenshot、填写 `name` / `kind` / `action`、选择 `click` / `swipe` / `wait`、保存 annotated 文件。

仍然不要进入 P2 Maa Pipeline 导出。

当前也暂时不要做：

- 条件分支
- 倒计时
- 多页面状态
- 复杂识别测试

## 2026-06-02 P1-B Labeler Lite MVP 通过

P1-B Labeler Lite 最小闭环已通过。

工具文件：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
```

测试 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
```

用户已手动打开 GUI 并完成验证：

- GUI 成功打开 trace
- 能显示 5 个 step
- 能区分 click / gesture
- 能编辑 `name` / `kind` / `action`
- 能保存 `elements_annotated.json` 和 `actions_annotated.json`
- 用户运行 finalize / validate 后通过

当前结论：P1-B Labeler Lite MVP 已通过。

下一步建议：做 P1-B 小修/体验打磨，而不是大扩展。

仍然不要进入 P2 Maa Pipeline 导出。

## 2026-06-02 P1-B Labeler Lite UX v1 通过

P1-B Labeler Lite UX v1 小修已安装并由用户手动验收通过。

已确认 P1-B swipe validate 通过：

```text
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
```

仍有 warning，但不影响当前闭环：

```text
- element_002 name is empty
- gesture_002 name is empty
- gesture_003 name is empty
```

结论：UX v1 属于 P1-B Labeler Lite 体验打磨，不进入 P2。

下一步仍建议做 P1-B 小修/体验打磨，或开始 P1-C AI 辅助标注实验规划。

仍然不要进入 P2 Maa Pipeline 导出，不要重构 recorder。

## 2026-06-03 P1-B Freeze 新 trace 复测通过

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

下一步建议：P1-B Output Review，检查 `elements.json` / `actions.json` / `steps_p1b.json` / `p1b_report.md` 是否足够作为 P2-0 Maa Pipeline 草稿导出的输入。

暂时仍不要进入完整 P2，不要生成完整 Maa Pipeline，不要做真实 Maa 运行。

新增 backlog，不急着做：

- 录制器还不支持鼠标滚轮，需要后续支持 `wheel` / `scroll_up` / `scroll_down`
- 截图时可能被其他窗口覆盖，需要后续加入“注视模式 / 保持目标窗口置前模式”，默认打开，避免目标窗口被遮挡

## 2026-06-04 P1-B Output Review Fix 完成，P1-B 可冻结

P1-B Output Review Fix 已完成。

修改文件：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations_swipe.py
```

已补强：

- finalize 时生成增强版 `p1b_report.md`
- 报告包含 pass / warning / error、elements/actions/steps 数量、空 name、unknown、断链、fixed_point/template 数量、是否建议进入 P2-0a
- 空 name 只使用 `element_001` / `gesture_001` / `step_001` 这类机械 fallback，不猜业务语义
- gesture action 结构字段规范为 `kind=gesture`

文件级验证已通过：

```text
python -m py_compile tools/p1b_finalize_annotations_swipe.py
python -m py_compile tools/p1b_validate_swipe.py
```

```text
trace_20260602_215943: [OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
trace_20260603_100442: [OK] P1-B swipe validation passed: 6 element(s), 0 gesture action(s), 6 step(s)
```

阶段结论：

- P1-B 可以冻结
- `trace_20260602_215943` 是 click + gesture 覆盖的 P2-0a 输入基准候选
- `trace_20260603_100442` 是 click-only 样本，不要求必须有 gestures

下一步建议：进入 P2-0a Minimal Maa Pipeline Draft Export 的规划 / 代码包设计。

限制：P2-0a 只能做文件级草稿导出，不运行真实 Maa，不做 UI 验证，不点击真实雷神 / vivo 窗口。

## 2026-06-04 阶段命名与代码包版本命名规范确认

已确认后续必须严格区分阶段、工作包、小节、本轮任务和代码包版本。

命名规则：

- P0 / P1 / P2 / P3 / P4 是项目阶段
- P2-0 / P2-1 / P2-2 是工作包
- P2-0a / P2-0b / P2-0c 是工作包内小节
- Output Review / Freeze Docs / Bugfix 是本轮任务
- v0.1.0 / v0.1.1 / v0.2.0 是代码包版本

结论：

- 代码包版本不等于阶段名
- 禁止写“P2-0b v1 阶段”或“P2-0b beta final”
- P2-0a 已通过 Output Review
- 当前阶段是 P2
- 当前工作包是 P2-0：Maa Pipeline 草稿导出 / 最小回放路线
- 下一步是 P2-0 的 P2-0b 小节：Maa 项目骨架导出，不是新的独立大阶段

限制：仍不要运行真实 Maa，不要运行 MaaPiCli，不做 UI 验证，不点击真实雷神 / vivo 窗口。

## 2026-06-04 P2-0b Output Review 通过，Freeze Docs 收尾

当前阶段：P2。

当前工作包：P2-0。

当前小节：P2-0b Freeze Docs。

当前代码包版本：`p2_0b_project_skeleton_exporter v0.1.1`。`v0.1.1` 是代码包版本，不是阶段名。

已确认：

- P2-0a Output Review 已通过
- P2-0b Output Review 已通过
- P2-0b 已生成最小 Maa 项目骨架

P2-0b 输出：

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

本轮没有运行 MaaPiCli，没有运行真实 Maa，没有 UI 验证。

下一小节是 P2-0c：MaaPiCli happy path 回放。

P2-0c 不能直接运行，必须先讨论风险边界，并由用户明确批准。

## 2026-06-04 P2-0c happy path 通过，P2-0 可冻结

当前阶段：P2。

当前工作包：P2-0：Maa Pipeline 草稿导出 / 最小回放路线。

当前小节：P2-0 Freeze Docs。

已确认：

- P2-0a Output Review 已通过
- P2-0b Output Review 和 Freeze Docs 已完成
- P2-0c happy path 已通过
- P2-0 可以冻结结束

成功 run 路径：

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

本次通过依赖临时 OCR patch：

- `trace_20260602_215943` 的 `p2_0b\maa_project\resource\pipeline\main.json` 中，`ATS_Click_002_step_002` / `ATS_Click_005_step_005` 被临时改为 OCR。
- `tools\p2_0c_run_happy_path.ps1` 已加入 OCR model staging 修复，把 `assets\resource\model\ocr` 复制到 `install\resource\model\ocr`。

技术债：

- P1-B 尚无 OCR enrichment
- P2-0a exporter 尚不会自动根据 OCR 候选导出 OCR
- P2-0b exporter 尚未正式导出 `resource\model\ocr`
- 当前 P2-0c 成功是 happy path 成功，不代表广告 / 弹窗 / 异常分支已支持

限制：后续仍不要擅自运行 MaaPiCli，不要点击真实窗口，不做 UI 验证，不 git add/commit/push。

## 2026-06-05 P2-0 冻结结束，P2 主线重排到 P2-1

当前阶段：P2。

当前工作包：P2-1：录入能力覆盖 / Input Coverage Audit。

当前小节：P2-1 Input Coverage Audit 准备。

P2-0 状态：已完成并冻结。

已确认：

- P1-B 已可冻结
- P2-0a Output Review 已通过
- P2-0b Output Review 和 Freeze Docs 已完成
- P2-0c MaaPiCli happy path 已通过
- P2-0 已完成 Freeze 文档收尾，可以冻结结束

P2-0c 成功 run 路径：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0c\real_run\20260604_225051
```

P2-0c 成功结果：

- `judgement: happy_path_succeeded_current_ats`
- ran MaaPiCli: True
- ran real Maa: True
- `Resource.Loading.Succeeded`
- `Tasker.Task.Starting` entry=`ATS_Start`
- OCR model staged from `assets\resource\model\ocr`
- OCR model staged to `install\resource\model\ocr`

P2-0c 临时修复和技术债：

- `trace_20260602_215943` 的 `p2_0b\maa_project\resource\pipeline\main.json` 中，`ATS_Click_002_step_002` / `ATS_Click_005_step_005` 被临时改为 OCR。
- `tools\p2_0c_run_happy_path.ps1` 已加入 OCR model staging 修复。
- P1-B 尚无 OCR enrichment。
- P2-0a exporter 尚不会自动根据 OCR 候选导出 OCR。
- P2-0b exporter 尚未正式导出 `resource\model\ocr`。
- P2-0c 成功只是 happy path，不代表广告 / 弹窗 / 异常分支已支持。

新的 P2 目标：

```text
录一遍，能自动生成一个有基本判断力、可解释、可继续编辑的 Maa Pipeline 初稿。
```

新的 P2 结构：

- P2-0：Maa 最小回放路线，已完成并冻结。
- P2-1：录入能力覆盖，下一步优先做。
- P2-2：Pipeline Quality Plan + AI 辅助完善。
- P2-3：高质量 Maa Pipeline 导出。
- P2-4：失败证据与诊断；旧 P2 后半段移动到这里，不是取消。
- P3：AI 基于 P2-4 的 `failure_report` 提修复建议，用户确认后才写回。

P2-1 验收标的：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
```

非代码打开方式：

```text
双击 open_input_target.cmd
```

P2-1 成功标准：

- 明确哪些动作进入 `events.jsonl`
- 明确哪些动作进入 `steps_p1b.json`
- 明确哪些动作丢失
- 明确哪些动作只有截图证据但没有结构化数据

本轮只更新文档，没有修改代码，没有运行 MaaPiCli，没有点击真实窗口，没有做 UI 自动验证，没有 git add / commit / push。
