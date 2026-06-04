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

当前不是正式主项目，而是在 MaaLab 实验项目中做 P1。

## 当前阶段

当前阶段仍是 P1-B：元素标注与识别候选。

最新结论：P1-B Freeze 新 trace 复测已通过；P1-B 主体流程不是只对旧 trace 生效。

重要限制：

- 当前不要进入 P2 Maa Pipeline 导出
- 当前不要做条件分支、倒计时、多页面状态
- 当前不要做复杂识别测试
- 当前不要重构 recorder 主流程
- 当前不要引入大型依赖

下一步建议做 P1-B Output Review，检查 `elements.json` / `actions.json` / `steps_p1b.json` / `p1b_report.md` 是否足够作为 P2-0 Maa Pipeline 草稿导出的输入；暂时仍不要进入完整 P2，不做真实 Maa 运行。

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

## 当前目标：P1-B

P1-B 目标是基于已有 trace 的 `events.jsonl`、`crops`、`screenshots`，完善 `elements.json`、`actions.json` 和 `steps_p1b.json` 的中间层表达。

已跑通三条闭环：

1. 原始 click / crop / review 流程。
2. P1-A.5 swipe 后处理 + P1-B swipe candidates / annotated / finalize / validate 流程。
3. P1-B Labeler Lite GUI 标注 / 保存 annotated / finalize / validate 流程。
4. P1-B Labeler Lite UX v1 小修安装 / 用户手动验收流程。
5. P1-B Freeze 新 trace 复测流程：录制 trace -> 生成 P1B 候选 -> Labeler Lite 标注 -> finalize -> validate。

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

仍有 warning：

```text
- element_002 name is empty
- gesture_002 name is empty
- gesture_003 name is empty
```

用户判断基本没问题，暂时不继续补名字。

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

- 新对话容易忘记当前只做 P1-B，从而过早进入 P2。
- vivo trace 已证明存在滑动操作；只按 click 处理会把滑动误识别成点击。
- 部分元素或 gesture 名称仍为空，但当前用户判断可以先接受，不需要为补名字拖住闭环。
- 如果直接做 Maa Pipeline、条件分支、倒计时或多页面状态，容易扩大范围并消耗额度。
- P1-B Freeze 新 trace 复测已通过；下一步应先做 P1-B Output Review，不要直接进入完整 P2 或真实 Maa 运行。
- Backlog：录制器还不支持鼠标滚轮，需要后续支持 `wheel` / `scroll_up` / `scroll_down`。
- Backlog：截图时可能被其他窗口覆盖，需要后续加入“注视模式 / 保持目标窗口置前模式”，默认打开，避免目标窗口被遮挡。
- 雷神/vivo 录制类验证通常需要管理员 PowerShell；但 UI 级验证默认应由用户手动做。
- trace 是一次录制留下来的完整记录文件夹，不是单个日志文件；后续命令应明确 trace 路径。

## 下一步

优先做 P1-B Labeler Lite：轻量 GUI 标注工具。

Labeler Lite 目标：

- 减少手改 JSON
- 查看 crop / screenshot
- 填写 
ame` / `kind` / `action`
- 选择 `click` / `swipe` / `wait`
- 保存 annotated 文件

当前仍不要进入 P2 Maa Pipeline 导出。

下一步详见：

```text
D:\codex\MaaLab\MaaLeigodMvp\docs\NEXT_STEPS.md
```






