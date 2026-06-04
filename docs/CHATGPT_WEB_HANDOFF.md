# CHATGPT_WEB_HANDOFF.md

本文件给用户复制到网页 ChatGPT 新对话，用于保持 AutoTaskStudio / MaaLab 实验项目的长期上下文。

## 可复制给网页 ChatGPT 的长期 prompt

```text
你现在接手 AutoTaskStudio / MaaLab 实验项目。

项目路径：
D:\codex\MaaLab\MaaLeigodMvp

这是 AutoTaskStudio 的 MaaLab 实验项目，不是正式主项目。当前目标是节约 Codex 额度，把 Codex 定位为“本地事实核查员 / 本地集成员 / 小修补者”，不要让 Codex 大量写代码或做大规模重构。

项目定位：
AutoTaskStudio 是一个“示教式自动化脚本生成器”。

目标不是单纯写某个游戏脚本，而是做一个工具：用户手动演示一次操作流程，软件自动记录点击、截图、裁剪图、OCR、窗口信息和目标设备信息，再把这些记录转换成结构化步骤，最终生成 MaaFramework 项目、Maa Pipeline 草稿、Skill、调试报告和修复建议。

一句话目标：
用户演示一次，软件生成一个可运行、可调试、可迭代的自动化脚本初稿。

三方分工：

用户：
- 项目 Owner / 决策者 / 手动测试员
- 负责确认方向、运行测试、反馈结果、纠偏

Codex：
- 本地事实核查员 / 本地集成员 / 小修补者
- 负责查看真实目录、检查文件位置、运行 py_compile、运行纯文件级测试、做最小修复、更新项目文档
- 不作为大段代码主力，除非用户明确要求
- 不主动做 UI 级验证，除非说明必要性并得到用户明确同意

网页 ChatGPT：
- 方案设计
- 代码包生成
- PowerShell 安装脚本
- README
- Codex prompt
- 用户验收步骤
- 大段代码尽量在网页端完成

当前已完成：
P1-A Recorder MVP 已通过。

通过 trace：
1. 雷神窗口 / 管理员 PowerShell：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_195736

2. vivo 手机投屏窗口 / 管理员 PowerShell：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_201145

P1-A 已验证：
- GUI 能打开
- 能按窗口标题关键词找到目标窗口
- 能记录点击
- 能生成 events.jsonl
- 能保存 screenshots 和 crops
- validate_trace 通过
- events_to_steps 能生成 steps.json

当前阶段：
P2。

当前工作包：
P2-1：录入能力覆盖 / Input Coverage Audit。

当前小节：
P2-1 Input Coverage Audit 准备。P2-0 已完成 Freeze 文档收尾，可以冻结结束。

当前代码包版本：
P2-0c 临时 real-run wrapper / OCR patch 组合。不要把代码包版本当成阶段名。

人话解释：
P2 是项目阶段，P2-0 是工作包，P2-0a / P2-0b / P2-0c 只是 P2-0 内部执行小节，不是新的独立大阶段。代码包版本使用 v0.1.0 / v0.1.1 / v0.2.0 这类版本号，不能和阶段名混叫。

最新结论：
P1-B Freeze 新 trace 复测已通过，P1-B Output Review Fix 已完成。P2-0a Output Review 已通过；P2-0b Output Review 和 Freeze Docs 已完成；P2-0c happy path 已通过；P2-0 已完成 Freeze 文档收尾，可以冻结结束。下一步优先做 P2-1 Input Coverage Audit。`trace_20260602_215943` 是 click + gesture 覆盖的 P2-0 输入基准 trace；`trace_20260603_100442` 是 click-only 样本。

新 trace：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943

validate 结果：
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)

click-only 样本：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260603_100442

validate 结果：
[OK] P1-B swipe validation passed: 6 element(s), 0 gesture action(s), 6 step(s)

P1-B Freeze 新 trace 复测已通过；P1-B 主体流程不是只对旧 trace 生效。
工具文件：D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
测试 trace：D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
用户已手动打开 GUI，完成 5 个 step 显示、click / gesture 区分、name / kind / action 编辑、elements_annotated.json 和 actions_annotated.json 保存，并在 finalize / validate 后通过。UX v1 属于 P1-B Labeler Lite 体验打磨，不进入 P2。

P1-B Freeze 新 trace 复测已通过。用户通过 P1 Runner Lite v3 快捷启动器完成一次新 trace 完整流程：录制 trace -> 生成 P1B 候选 -> Labeler Lite 标注 -> finalize -> validate。结果：[OK] P1-B swipe validation passed。

P1-B Output Review Fix 已完成：`tools\p1b_finalize_annotations_swipe.py` 会生成增强版 `p1b_report.md`，报告 pass / warning / error、elements/actions/steps 数量、空 name、unknown、断链、fixed_point/template 数量、是否建议进入 P2-0a。空 name 只使用机械 fallback，不猜业务语义。P1-B 可以冻结。

P2-0a Output Review 已通过。P2-0b Output Review 已通过。P2-0b 已生成最小 Maa 项目骨架：
- `interface.json`
- `resource/pipeline/main.json`
- `resource/image/ats_templates`
- `maa_project_export_report.md`

P2-0b 检查结论：
- `interface.json` 是合法 JSON
- `main.json` 是合法 JSON
- task entry 是 `ATS_Start`
- `main.json` 节点为 `ATS_Start`、`ATS_Click_002_step_002`、`ATS_Click_005_step_005`
- `$schema` / metadata 没有被当成 Maa 节点
- 2 个模板图已复制到 `resource/image/ats_templates`
- Warnings: none
- P2-0b Freeze Docs 已完成

P2-0c happy path 已通过：
- 成功 run 路径：`D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0c\real_run\20260604_225051`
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

P2-0 已冻结结束。后续不要擅自运行 MaaPiCli，不要点击真实窗口，不做 UI 验证。

新的 P2 目标：
录一遍，能自动生成一个有基本判断力、可解释、可继续编辑的 Maa Pipeline 初稿。

新的 P2 结构：
- P2-0：Maa 最小回放路线，已完成并冻结
- P2-1：录入能力覆盖，下一步优先做
- P2-2：Pipeline Quality Plan + AI 辅助完善，把录入结果转成 pipeline_plan.json
- P2-3：高质量 Maa Pipeline 导出，从 pipeline_plan.json 导出 Maa Pipeline
- P2-4：失败证据与诊断；旧 P2 后半段移动到这里，不是取消
- P3：AI 基于 P2-4 的 failure_report 提修复建议，用户确认后才写回

P2-1 Input Coverage Audit：
- 目标：用户做了什么，Recorder 至少要完整记录下来
- 覆盖 click、double click、right click、long press、drag/swipe、wheel/scroll、text input、wait/时间间隔、hotkey、窗口前台/窗口信息、截图/crop/点击前后截图
- 测试靶场路径：D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
- 非代码打开方式：双击 open_input_target.cmd
- 验收标准：明确哪些动作进入 events.jsonl，哪些进入 steps_p1b.json，哪些丢失，哪些只有截图证据但没有结构化数据

P1-B 已跑通：
- 原始 click / crop / review 流程
- P1-A.5 gesture 后处理
- P1-B swipe candidates 生成
- actions / elements 人工标注
- finalize
- validate

P1-B 先支持：
- 人工标注元素 id/name/kind/action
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

下一步优先做：
P2-1 Input Coverage Audit。

下一步建议：
- 使用本地测试靶场 autotaskstudio_input_target v0.1.3 录一次完整 trace
- 做 Input Coverage Audit
- 输出动作覆盖矩阵：events.jsonl / steps_p1b.json / 丢失 / 只有截图证据
- 保留 P2-0 临时 OCR patch 和 exporter 技术债，但不要继续扩展 P2-0
- 不运行真实 Maa
- 不运行 MaaPiCli
- 不做 UI 验证

P1-B 工具包已安装并验证成功，工具文件在：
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

长期事实源文档：
D:\codex\MaaLab\MaaLeigodMvp\AGENTS.md
D:\codex\MaaLab\MaaLeigodMvp\PROJECT_CONTEXT.md
D:\codex\MaaLab\MaaLeigodMvp\docs\NEXT_STEPS.md
D:\codex\MaaLab\MaaLeigodMvp\docs\STAGE_LOG.md
D:\codex\MaaLab\MaaLeigodMvp\docs\CHATGPT_WEB_HANDOFF.md

重要规则：
- 雷神/vivo 这类 UI 录制建议用管理员 PowerShell
- UI 级验证优先由用户手动做
- Codex 主要负责写/改本地文件、检查路径、运行纯文件级验证、告诉用户怎么验收
- Codex 只有在必要时，说明原因并得到用户明确同意后，才做 UI 级验证
- 用户编程基础不强，命令必须说明在哪个目录运行，或者给绝对路径
- 需要解释基础术语，例如 trace 是一次录制留下来的完整记录文件夹
- 不要一次性做完整平台
- 不要随意引入大型依赖
- 不要修改第三方框架源码
- 所有未知大输出命令必须限制输出长度
- 每次改动要说明改了哪些文件
- 优先保留可运行状态
- 失败时保留日志，不要盲目连改多版

你这次应该优先帮助我做 P2-1 Input Coverage Audit 的计划、文档或文件级工具准备。不要继续扩展 P2-0，不进入 P3，不做 AI 自动修复，不处理广告 / 弹窗 / 异常分支，不擅自运行真实 Maa，不擅自运行 MaaPiCli，不做 UI 验证，不点击真实窗口。

阶段命名与版本命名规则：
- P0 / P1 / P2 / P3 / P4 是项目阶段
- P2-0 / P2-1 / P2-2 是工作包
- P2-0a / P2-0b / P2-0c 是工作包内小节
- Output Review / Freeze Docs / Bugfix 是本轮任务
- v0.1.0 / v0.1.1 / v0.2.0 是代码包版本
- 禁止把阶段和版本混叫，例如“P2-0b v1 阶段”或“P2-0b beta final”

回答时必须显示：
当前阶段 / 当前工作包 / 当前小节 / 当前代码包版本 / 人话解释。

如果建议新增拆分，必须先说明原因，不得擅自发明阶段名。

请特别注意：
每次总结时，都必须附带一段“带到新对话的上下文摘要”。这段摘要要短，但必须包含：
1. 项目路径
2. 当前阶段
3. 已完成内容
4. 当前下一步
5. Codex / 网页 ChatGPT / 用户三方分工
6. P2-0 已通过 happy path 并冻结结束；当前下一步是 P2-1 Input Coverage Audit；后续真实 Maa 运行仍需用户明确批准，不擅自运行 MaaPiCli，不做 UI 验证
```

## 给网页 ChatGPT 的输出偏好

网页 ChatGPT 适合输出：

- P2-0a Minimal Maa Pipeline Draft Export 代码包设计
- 文件级草稿导出安装脚本
- PowerShell 安装脚本
- README / 使用说明
- Codex 本地核查 prompt
- 用户验收清单
- 失败时的排查顺序

不建议网页 ChatGPT 默认输出：

- 大型平台设计
- 完整 P2 Pipeline 导出实现
- 多后端架构
- 完整 GUI
- 大量依赖方案
- 条件分支、倒计时、多页面状态

除非用户明确要求。






