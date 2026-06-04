# P2 Replan: Pipeline Quality Mainline

本文档记录 P2-0 冻结后的新 P2 主线。P2-0 的历史记录不删除；旧 P2 后半段也不是取消，而是后移到 P2-4。

## P2 总目标

```text
录一遍，能自动生成一个有基本判断力、可解释、可继续编辑的 Maa Pipeline 初稿。
```

## P2-0：Maa 最小回放路线

状态：已完成并冻结。

目标：证明录制结果可以变成 Maa 项目，并且 MaaPiCli 能跑通一次 happy path。

已通过：

- P2-0a Output Review
- P2-0b Output Review
- P2-0b Freeze Docs
- P2-0c MaaPiCli happy path
- P2-0 Freeze 文档收尾

成功 run 路径：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0c\real_run\20260604_225051
```

成功结果：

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

## P2-1：录入能力覆盖

状态：下一步优先做。

目标：用户做了什么，Recorder 至少要完整记录下来。

覆盖动作：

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

验收标的：使用本地测试靶场 `autotaskstudio_input_target v0.1.3` 录一次完整 trace，然后做 Input Coverage Audit。

测试靶场路径：

```text
D:\codex\MaaLab\MaaLeigodMvp\tools\test_targets\input_coverage_target
```

非代码打开方式：

```text
双击 open_input_target.cmd
```

成功标准：

- 明确哪些动作进入 `events.jsonl`
- 明确哪些动作进入 `steps_p1b.json`
- 明确哪些动作丢失
- 明确哪些动作只有截图证据但没有结构化数据

## P2-2：Pipeline Quality Plan + AI 辅助完善

核心难点：把录入结果转成 `pipeline_plan.json`，而不是直接从 click/crop 硬转 Maa JSON。

`pipeline_plan.json` 需要包含：

- action
- target
- OCR 候选
- Template 候选
- fixed_point 兜底
- 页面变化幅度
- confirm 候选
- confidence
- reason
- needs_review

AI 可以进入 P2-2，但只能作为 Pipeline 计划审稿人 / 优化顾问。

AI 可以：

- 建议 OCR 还是 TemplateMatch
- 建议是否拆成 Wait + Click
- 建议 confirm 文字
- 建议节点命名
- 标记低置信度和需人工确认

AI 不能：

- 替代事实记录
- 直接控制窗口
- 无确认写回

## P2-3：高质量 Maa Pipeline 导出

目标：从 `pipeline_plan.json` 导出 Maa Pipeline，而不是从 click/crop 直接硬转。

覆盖：

- OCR 节点
- TemplateMatch 节点
- fixed_point / DirectHit 兜底
- ROI
- timeout
- post_delay
- confirm 候选
- `resource/model/ocr` 正式导出
- image/template 资源导出
- 节点命名
- reason / report

验证顺序：

```text
先用测试靶场验证
-> 再用雷神小流程复测
```

## P2-4：失败证据与诊断

旧 P2 后半段移动到这里，不是取消。

目标：跑坏了知道为什么坏。

覆盖：

- 失败时保存截图
- 保存日志
- 保存 step id
- 保存识别结果
- 保存点击前后变化
- 失败分类

失败分类包括：

- 识别失败
- 点击失败
- 跳转失败
- 等待超时
- 窗口 / 权限问题

输出：

```text
failure_report.json
failure_report.md
```

P2-4 是 P3 的入口。

## P3：AI 基于失败证据修稳

AI 基于 P2-4 的 `failure_report` 修稳。

AI 看失败证据，提出这些修复建议：

- ROI
- expected
- 等待
- 拆节点
- on_error
- 重试策略

用户确认后才写回。

## 当前不要做

- 不继续扩展 P2-0
- 不进入 P3
- 不做 AI 自动修复
- 不处理广告 / 弹窗 / 异常分支
- 不运行 MaaPiCli
- 不点击真实窗口
- 不做 UI 自动验证
- 不 git add / commit / push
