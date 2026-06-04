# NEXT_STEPS.md

当前仍处于 P1-B：元素标注与识别候选。

最新结论：P1-B Freeze 新 trace 复测已通过，P1-B 主体流程不是只对旧 trace 生效。

当前仍不要进入完整 P2 Maa Pipeline 导出，不要做真实 Maa 运行。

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

## 当前下一步优先级

### 1. P1-B Output Review

下一步建议是 P1-B Output Review。

目标：检查 P1-B 输出是否足够作为 P2-0 Maa Pipeline 草稿导出的输入。

重点检查文件：

```text
elements.json
actions.json
steps_p1b.json
p1b_report.md
```

Output Review 只做输入质量检查，不进入完整 P2，不生成完整 Maa Pipeline，不做真实 Maa 运行。

### 2. Backlog：滚轮 / 截图遮挡

不急着做，但需要记录：

- 录制器还不支持鼠标滚轮，需要后续支持 `wheel` / `scroll_up` / `scroll_down`
- 截图时可能被其他窗口覆盖，需要后续加入“注视模式 / 保持目标窗口置前模式”，默认打开，避免目标窗口被遮挡

## Codex 可以做的检查

Codex 可以做这些纯文件级检查：

- 检查新 trace 的 P1-B 输出文件是否存在
- 检查 `elements.json` / `actions.json` / `steps_p1b.json` / `p1b_report.md` 是否可读、可解析、字段是否足够
- 运行纯文件级 validate 命令
- 做最小必要修复
- 日常结果优先追加 `docs\STAGE_LOG.md`

## 用户应该手动测试什么

用户优先手动测试：

- P1 Runner Lite v3 快捷启动器是否能稳定跑完整流程
- Labeler Lite 标注保存后 finalize / validate 是否仍通过
- 新 trace 的 P1-B 输出是否能被人工理解

## 明确不要做

当前不要做：

- 不要进入完整 P2
- 不要生成完整 Maa Pipeline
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
