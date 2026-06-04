# PROJECT_CONTEXT.md

本文档是 AutoTaskStudio / MaaLab 实验项目的长期事实源。以后不要依赖某个 AI 对话的记忆判断项目状态。

## 项目定位

AutoTaskStudio 是一个示教式自动化脚本生成器。

目标不是单纯写某个游戏脚本，而是做一个工具：用户手动演示一次操作流程，软件自动记录点击、截图、裁剪图、OCR、窗口信息和目标设备信息，再把这些记录转换成结构化步骤，最终生成 MaaFramework 项目、Maa Pipeline 草稿、Skill、调试报告和修复建议。

一句话目标：

```text
用户演示一次，软件生成一个可运行、可调试、可迭代的自动化脚本初稿。
```

## 当前实验项目

项目路径：

```text
D:\codex\MaaLab\MaaLeigodMvp
```

当前不是正式主项目，而是在 MaaLab 实验项目中做 P2。

## 当前阶段

当前阶段：P2。

当前工作包：P2-1：录入能力覆盖 / Input Coverage Audit。

已通过小节：P2-0a：Pipeline 草稿导出。

已通过小节：P2-0b：Maa 项目骨架导出。

已通过小节：P2-0c：MaaPiCli happy path 回放。

当前小节：P2-1 Input Coverage Audit 准备。

当前代码包版本：P2-0c 临时 real-run wrapper / OCR patch 组合。不要把代码包版本当成阶段名。

P2-0a / P2-0b / P2-0c 不是独立大阶段，只是 P2-0 内部小节。代码包版本使用 `v0.1.0` / `v0.1.1` / `v0.2.0` 这类版本号，不能写成“P2-0b v1 阶段”。

最新结论：P1-B Freeze 新 trace 复测已通过，P1-B Output Review Fix 已完成，P1-B 可以冻结；P2-0a Output Review 已通过；P2-0b Output Review 和 Freeze Docs 已完成；P2-0c happy path 已通过；P2-0 已完成 Freeze 文档收尾，可以冻结结束。`trace_20260602_215943` 是 click + gesture 覆盖的 P2-0 输入基准 trace，`trace_20260603_100442` 是 click-only 样本。

P2-0c 成功 run 路径：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0c\real_run\20260604_225051
```

P2-0c 关键结果：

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

- `trace_20260602_215943` 的 `p2_0b\maa_project\resource\pipeline\main.json` 中，`ATS_Click_002_step_002` / `ATS_Click_005_step_005` 被临时改为 OCR 节点。
- `tools\p2_0c_run_happy_path.ps1` 已加入 OCR model staging 修复，把 `assets\resource\model\ocr` 复制到 `install\resource\model\ocr`。

重要限制：

- 当前不要运行真实 Maa
- 当前不要运行 MaaPiCli
- 当前不要做 UI 验证或点击真实雷神 / vivo 窗口
- 当前不要把 P2-0c happy path 成功误认为异常分支已支持
- 当前不要做条件分支、倒计时、多页面状态
- 当前不要做复杂识别测试
- 当前不要重构 recorder 主流程
- 当前不要引入大型依赖

技术债：

- P1-B 尚无 OCR enrichment。
- P2-0a exporter 尚不会自动根据 OCR 候选导出 OCR。
- P2-0b exporter 尚未正式导出 `resource\model\ocr`。
- 当前 P2-0c 成功是 happy path 成功，不代表广告 / 弹窗 / 异常分支已支持。

下一步不应继续扩大 P2-0；新的 P2 主线从 P2-1 Input Coverage Audit 开始。

## 新 P2 主线

P2 目标改为：

```text
录一遍，能自动生成一个有基本判断力、可解释、可继续编辑的 Maa Pipeline 初稿。
```

P2-0：Maa 最小回放路线。

- 状态：已完成并冻结。
- 目标：证明录制结果可以变成 Maa 项目，并且 MaaPiCli 能跑通一次 happy path。
- 保留历史记录，不继续扩展 P2-0。

P2-1：录入能力覆盖。

- 状态：下一步优先做。
- 目标：用户做了什么，Recorder 至少要完整记录下来。
- 覆盖：click、double click、right click、long press、drag/swipe、wheel/scroll、text input、wait/时间间隔、hotkey、窗口前台/窗口信息、截图/crop/点击前后截图。
- 验收标的：使用本地测试靶场 `autotaskstudio_input_target v0.1.3` 录一次完整 trace，然后做 Input Coverage Audit。
- 测试靶场路径：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
```

- 非代码打开方式：双击 `open_input_target.cmd`。
- 成功标准：明确哪些动作进入 `events.jsonl`，哪些进入 `steps_p1b.json`，哪些丢失，哪些只有截图证据但没有结构化数据。

P2-2：Pipeline Quality Plan + AI 辅助完善。

- 目标：把录入结果转成 `pipeline_plan.json`，而不是直接从 click/crop 硬转 Maa JSON。
- `pipeline_plan.json` 需要包含 action、target、OCR 候选、Template 候选、fixed_point 兜底、页面变化幅度、confirm 候选、confidence、reason、needs_review。
- AI 只能作为 Pipeline 计划审稿人 / 优化顾问：可以建议 OCR 还是 TemplateMatch、是否拆成 Wait + Click、confirm 文字、节点命名、低置信度和人工确认标记；不能替代事实记录、不能直接控制窗口、不能无确认写回。

P2-3：高质量 Maa Pipeline 导出。

- 目标：从 `pipeline_plan.json` 导出 Maa Pipeline，而不是从 click/crop 直接硬转。
- 覆盖 OCR 节点、TemplateMatch 节点、fixed_point / DirectHit 兜底、ROI、timeout、post_delay、confirm 候选、`resource/model/ocr` 正式导出、image/template 资源导出、节点命名、reason/report。
- 先用测试靶场验证，再用雷神小流程复测。

P2-4：失败证据与诊断。

- 状态：旧 P2 后半段移动到这里，不是取消。
- 目标：跑坏了知道为什么坏。
- 覆盖失败时保存截图、日志、step id、识别结果、点击前后变化、失败分类。
- 失败分类包括：识别失败、点击失败、跳转失败、等待超时、窗口/权限问题。
- 输出 `failure_report.json` / `failure_report.md`。
- P2-4 是 P3 的入口。

P3：

- AI 基于 P2-4 的 `failure_report` 修稳。
- AI 看失败证据，提出 ROI、expected、等待、拆节点、on_error、重试策略等修复建议。
- 用户确认后才写回。

## 已完成：P1-A Recorder MVP

P1-A 已通过。

已验证：

- GUI 能打开
- 能按窗口标题关键词找到目标窗口
- 能记录点击
- 能生成 `events.jsonl`
- 能保存 `screenshots` 和 `crops`
- `validate_trace` 通过
- `events_to_steps` 能生成 `steps.json`

关键 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_195736
```

说明：雷神窗口 / 管理员 PowerShell。

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145
```

说明：vivo 手机投屏窗口 / 管理员 PowerShell。

## 已完成目标：P1-B

P1-B 目标是基于已有 trace 的 `events.jsonl`、`crops`、`screenshots`，完善 `elements.json`、`actions.json` 和 `steps_p1b.json` 的中间层表达。

已跑通三条闭环：

1. 原始 click / crop / review 流程。
2. P1-A.5 swipe 后处理 + P1-B swipe candidates / annotated / finalize / validate 流程。
3. P1-B Labeler Lite GUI 标注 / 保存 annotated / finalize / validate 流程。
4. P1-B Labeler Lite UX v1 小修安装 / 用户手动验收流程。
5. P1-B Freeze 新 trace 复测流程：录制 trace -> 生成 P1B 候选 -> Labeler Lite 标注 -> finalize -> validate。
6. P1-B Output Review Fix：补强 `p1b_report.md`，规范 gesture action 结构字段，机械 fallback 空 name，不猜业务语义。

P1-B click 最小闭环：

```text
已有 trace
-> 生成 elements_candidates.json
-> 生成 review.html 查看 crop
-> 用户人工标注 elements_annotated.json
-> 生成 elements.json / steps_p1b.json
-> validate 检查
```

P1-B swipe 技术闭环：

```text
已有 trace
-> P1-A.5 gesture 后处理
-> 生成 swipe candidates
-> 用户人工标注 actions/elements
-> finalize
-> validate 检查
```

最新通过 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
```

validate 结果：

```text
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
```

P1-B Output Review Fix 后：

```text
trace_20260602_215943: [OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)
trace_20260603_100442: [OK] P1-B swipe validation passed: 6 element(s), 0 gesture action(s), 6 step(s)
```

`trace_20260602_215943` 覆盖 click + gesture，是 P2-0a 输入基准候选；`trace_20260603_100442` 是 click-only 样本，不要求必须有 gestures。

P1-B Labeler Lite MVP 已通过：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
``` 

用户已手动打开 GUI，并基于测试 trace 完成最小闭环：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
``` 

已验证：GUI 能打开 trace，能显示 5 个 step，能区分 click / gesture，能编辑 
ame` / `kind` / `action`，能保存 `elements_annotated.json` 和 `actions_annotated.json`，用户运行 finalize / validate 后通过。

P1-B 先支持：

- 人工标注元素 `id` / 
ame` / `kind` / `action`
- 人工标注 actions / gestures
- 查看 crop / screenshot
- 记录 ROI
- click / swipe / wait 候选
- template 候选
- fixed_point 兜底

P1-B 暂时不做：

- 不做 Maa Pipeline 导出
- 不做条件分支
- 不做倒计时
- 不做多页面状态
- 不做复杂识别测试
- 不接 OCR 模型
- 不做多后端
- 不重构 recorder 主流程

## P1-B 工具包

当前 P1-B 工具包已安装到项目中，并已做过基础验证。

工具文件：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1a5_gesture_postprocess.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_swipe_common.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_build_candidates_swipe.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_finalize_annotations_swipe.py
D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_validate_swipe.py
D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_USAGE.md
```

主要产物：

```text
traces\<trace>\p1b\elements_candidates.json
traces\<trace>\p1b\review.html
traces\<trace>\p1b\elements_annotated.json
traces\<trace>\p1b\elements.json
traces\<trace>\p1b\steps_p1b.json
traces\<trace>\p1b\actions_candidates.json
traces\<trace>\p1b\actions_annotated.json
traces\<trace>\p1b\actions.json
traces\<trace>\p1b\p1b_report.md
```

## 三方分工

用户：

- 项目 Owner
- 决策者
- 手动测试员
- 负责确认方向、运行测试、反馈结果、纠偏

Codex：

- 本地事实核查员
- 本地集成员
- 小修补者
- 负责查看真实目录、检查文件位置、运行 `py_compile`、运行纯文件级测试、做最小修复、更新项目文档
- 不作为大段代码主力，除非用户明确要求

网页 ChatGPT：

- 方案设计
- 代码包生成
- PowerShell 安装脚本
- README
- Codex prompt
- 用户验收步骤
- 大段代码尽量放到网页端生成

## 当前风险

- 新对话容易误以为 P2-0c happy path 成功等于完整自动化可用；实际只证明最小回放路线跑通。
- vivo trace 已证明存在滑动操作；只按 click 处理会把滑动误识别成点击。
- 部分元素或 gesture 名称仍为空，但当前用户判断可以先接受，不需要为补名字拖住闭环。
- 如果直接做 Maa Pipeline、条件分支、倒计时或多页面状态，容易扩大范围并消耗额度。
- P2-0 已冻结结束；下一步不要继续扩展 P2-0，优先做 P2-1 Input Coverage Audit。
- Backlog：录制器还不支持鼠标滚轮，需要后续支持 `wheel` / `scroll_up` / `scroll_down`。
- Backlog：截图时可能被其他窗口覆盖，需要后续加入“注视模式 / 保持目标窗口置前模式”，默认打开，避免目标窗口被遮挡。
- 雷神/vivo 录制类验证通常需要管理员 PowerShell；但 UI 级验证默认应由用户手动做。
- trace 是一次录制留下来的完整记录文件夹，不是单个日志文件；后续命令应明确 trace 路径。

## 下一步

优先做 P2-1 Input Coverage Audit。

建议下一步：

- 使用本地测试靶场 `D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target`
- 用户双击 `open_input_target.cmd` 打开 `autotaskstudio_input_target v0.1.3`
- 录一次完整 trace
- 做 Input Coverage Audit
- 明确哪些动作进入 `events.jsonl`
- 明确哪些动作进入 `steps_p1b.json`
- 明确哪些动作丢失
- 明确哪些动作只有截图证据但没有结构化数据
- 不运行真实 Maa
- 不运行 MaaPiCli
- 不做 UI 验证或点击真实窗口
- 不处理广告 / 弹窗 / 异常分支

当前仍不要运行真实 Maa，不要做 UI 验证。

下一步详见：

```text
D:\codex\MaaLab\MaaLeigodMvp\docs\NEXT_STEPS.md
```






