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
