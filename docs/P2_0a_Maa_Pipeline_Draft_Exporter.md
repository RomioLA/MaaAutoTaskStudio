# P2-0a Maa Pipeline 草稿导出器

## 当前版本在做什么，用人话说

这是 **P2-0 的第一个小节：P2-0a Pipeline 草稿导出**。

它做的事情很简单：

> 把 P1-B 已经整理好的 `elements.json` / `actions.json` / `steps_p1b.json`，翻译成一份 `maa_pipeline_draft.json` 草稿，再生成一份 `maa_export_report.md` 报告。

它不做这些事情：

- 不运行 Maa。
- 不调用 MaaPiCli。
- 不点击雷神或 vivo 窗口。
- 不生成完整 Maa 项目骨架。
- 不生成 `interface.json`。
- 不做 UI 验证。
- 不做 AI 修复。
- 不处理复杂状态机。

## 输入

默认读取：

```text
<trace>\p1b\elements.json
<trace>\p1b\actions.json
<trace>\p1b\steps_p1b.json
```

推荐先用基准 trace：

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943
```

## 输出

默认生成：

```text
<trace>\p2_0a\maa_pipeline_draft.json
<trace>\p2_0a\maa_export_report.md
```

## 当前限制

第一版只支持 `click step`。

这些暂时不会导出为 Maa 节点，只会写进报告的 unsupported 列表：

- gesture
- swipe
- wait
- input
- condition
- confirm
- on_error

## 安装后验收命令

运行目录：

```text
D:\codex\MaaLab\MaaLeigodMvp
```

命令：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python -m py_compile .\tools\p2_0a_export_maa_pipeline_draft.py
python .\tools\p2_0a_export_maa_pipeline_draft.py --trace ".\traces\trace_20260602_215943" --overwrite
```

成功时应该看到：

```text
[OK] P2-0a Maa Pipeline draft exported
real Maa/UI run: no
```

失败时请复制：

- PowerShell 输出；
- `trace\p2_0a\maa_export_report.md`；
- 以及相关 `elements.json` / `actions.json` / `steps_p1b.json` 的摘要。

## 这个命令会不会修改文件？

会，但只修改 trace 下面的输出文件：

```text
<trace>\p2_0a\maa_pipeline_draft.json
<trace>\p2_0a\maa_export_report.md
```

不会点击真实窗口。
不会运行 Maa。
