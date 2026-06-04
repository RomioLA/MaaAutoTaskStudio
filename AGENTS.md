# AGENTS.md

本文件是 AutoTaskStudio / MaaLab 实验项目给 Codex 的长期工作约束。每次新开 Codex 对话，先读本文件，再读项目上下文文件。

## 项目路径

项目根目录：

```text
D:\codex\MaaLab\MaaLeigodMvp
```

这是 AutoTaskStudio 的 MaaLab 实验项目，不是正式主项目。

## Codex 职责

Codex 在本项目中的定位是：

- 本地事实核查员
- 本地集成员
- 小修补者

Codex 适合做：

- 查看真实目录和文件是否存在
- 检查 trace、工具脚本、文档路径是否一致
- 运行纯文件级验证，例如 `py_compile`、JSON 结构检查、P1-B validate
- 做最小范围修复
- 更新项目长期上下文文档
- 给用户清楚的手动验收命令和预期结果

Codex 不应默认做：

- 大量写代码
- 大规模重构
- 一次性做完整平台
- 跳过当前阶段直接做后续功能
- 替代用户做 UI 级验证

## 每次新对话先读

每次新开 Codex 对话，请先读取：

1. `D:\codex\MaaLab\MaaLeigodMvp\AGENTS.md`
2. `D:\codex\MaaLab\MaaLeigodMvp\PROJECT_CONTEXT.md`
3. `D:\codex\MaaLab\MaaLeigodMvp\docs\NEXT_STEPS.md`
4. `D:\codex\MaaLab\MaaLeigodMvp\docs\STAGE_LOG.md`
5. `D:\codex\MaaLab\MaaLeigodMvp\docs\P1B_USAGE.md`

如涉及网页 ChatGPT 协作，再读：

```text
D:\codex\MaaLab\MaaLeigodMvp\docs\CHATGPT_WEB_HANDOFF.md
```

## 当前阶段限制

当前只做 P1-B：元素标注与识别候选。

不要进入 P2 Maa Pipeline 导出。除非用户明确说“现在进入 P2”或给出同等明确指令，否则不要生成 Maa Pipeline，不要设计完整导出链路。

P1-B 暂时不做：

- 不做 Maa Pipeline 导出
- 不做条件分支
- 不做倒计时
- 不做多页面状态
- 不做复杂识别测试
- 不接 OCR 模型
- 不做多后端
- 不重构 recorder 主流程

当前下一步优先做 P1-B Labeler Lite：轻量 GUI 标注工具，用来减少手改 JSON。Labeler Lite 仍属于 P1-B，不是 P2。

## UI 验证规则

默认不要运行 UI 级验证。

不要主动：

- 点击真实雷神窗口
- 点击 vivo 手机投屏窗口
- 启动录制器做长时间交互
- 运行窗口点击脚本
- 做全屏截图或 GUI 自动化操作

如果确实需要 Codex 亲自做 UI 级验证，必须先说明：

- 为什么必须由 Codex 做
- 准备操作哪些窗口或命令
- 可能消耗多少额度

然后等待用户明确同意。

UI 级验证默认由用户手动完成，Codex 只提供步骤、命令、预期结果和失败时要保存的日志。

## 命令规则

用户编程基础不强。给命令时必须说明运行目录，或者直接给绝对路径。

推荐格式：

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python .\tools\p1b_validate.py --trace ".\traces\trace_20260602_201145"
```

涉及未知、递归或可能很大的输出时，必须限制输出长度，避免浪费上下文。

不要使用大范围递归扫描替代精确定位。日志排查优先窄过滤：关键事件、节点、动作参数、错误和少量上下文。

## 修改规则

每次修改前先确认真实文件状态。文件已存在时先读，不要粗暴覆盖。

修改时遵守：

- 小步补丁
- 保留可运行状态
- 不随意引入大型依赖
- 不修改第三方框架源码
- 不盲目连改多版
- 失败时保留日志和中间产物

如果需要改已有重要文件，优先创建单文件备份，例如：

```text
filename.md.bak_20260602_203000
```

## 每次交付必须说明

最终回复至少说明：

- 改了哪些文件
- 每个文件的作用
- 是否备份
- 如何验收
- 下一步用户该运行什么命令

如果没有运行验证，也要明确说明没有运行以及原因。

## 网页 ChatGPT 代码包安装约定

用户下载网页 ChatGPT 生成的 zip 包时，默认下载目录是：

```text
D:\库\Downloads
```

解压目录通常是：

```text
D:\库\Downloads\<包名>
```

网页 ChatGPT 生成的包应包含 `install_*.ps1`。

安装命令应显式传入项目根目录：

```powershell
-ProjectRoot "D:\codex\MaaLab\MaaLeigodMvp"
```

Codex 不负责大段生成代码包，主要负责：

1. 检查包内文件是否放到正确位置
2. 运行 `py_compile`
3. 运行纯文件级验证
4. 做最小必要修复

Codex 不要做 UI 级验证，除非用户明确同意。

Codex 不要每次都更新 5 个长期文档。日常结果优先只追加 `docs\STAGE_LOG.md`；阶段变化时才最小更新 `PROJECT_CONTEXT.md` / `docs\NEXT_STEPS.md`；规则变化时才更新 `AGENTS.md`。

每次命令必须说明运行目录或使用绝对路径。
