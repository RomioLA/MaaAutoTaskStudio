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
P1-B：元素标注与识别候选。

最新结论：
P1-B Freeze 新 trace 复测已通过；P1-B 主体流程不是只对旧 trace 生效。

新 trace：
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943

validate 结果：
[OK] P1-B swipe validation passed: 2 element(s), 3 gesture action(s), 5 step(s)

仍有 warning：
- element_002 name is empty
- gesture_002 name is empty
- gesture_003 name is empty

用户判断基本没问题，暂时不继续补名字。

P1-B Freeze 新 trace 复测已通过；P1-B 主体流程不是只对旧 trace 生效。
工具文件：D:\codex\MaaLab\MaaLeigodMvp\tools\p1b_labeler_lite.py
测试 trace：D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
用户已手动打开 GUI，完成 5 个 step 显示、click / gesture 区分、name / kind / action 编辑、elements_annotated.json 和 actions_annotated.json 保存，并在 finalize / validate 后通过。UX v1 属于 P1-B Labeler Lite 体验打磨，不进入 P2。

P1-B Freeze 新 trace 复测已通过。用户通过 P1 Runner Lite v3 快捷启动器完成一次新 trace 完整流程：录制 trace -> 生成 P1B 候选 -> Labeler Lite 标注 -> finalize -> validate。结果：[OK] P1-B swipe validation passed。

不要进入 P2 Maa Pipeline 导出，除非用户明确要求。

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
P1-B Labeler Lite，也就是轻量 GUI 标注工具。

Labeler Lite 目标：
- 减少手改 JSON
- 支持查看 crop / screenshot
- 支持填写 name / kind / action
- 支持选择 click / swipe / wait
- 支持保存 annotated 文件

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

你这次应该优先帮助我做 P1-B Output Review：检查 elements.json / actions.json / steps_p1b.json / p1b_report.md 是否足够作为 P2-0 Maa Pipeline 草稿导出的输入。暂时不要进入完整 P2，不要做真实 Maa 运行。

请特别注意：
每次总结时，都必须附带一段“带到新对话的上下文摘要”。这段摘要要短，但必须包含：
1. 项目路径
2. 当前阶段
3. 已完成内容
4. 当前下一步
5. Codex / 网页 ChatGPT / 用户三方分工
6. 禁止进入 P2，除非用户明确要求
```

## 给网页 ChatGPT 的输出偏好

网页 ChatGPT 适合输出：

- P1-B Labeler Lite 小修/体验打磨补丁
- P1-C AI 辅助标注实验规划
- PowerShell 安装脚本
- README / 使用说明
- Codex 本地核查 prompt
- 用户验收清单
- 失败时的排查顺序

不建议网页 ChatGPT 默认输出：

- 大型平台设计
- P2 Pipeline 导出实现
- 多后端架构
- 完整 GUI
- 大量依赖方案
- 条件分支、倒计时、多页面状态

除非用户明确要求。






