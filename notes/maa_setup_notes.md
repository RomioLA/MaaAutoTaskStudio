# Maa setup notes

## 时间

2026-06-02 Asia/Hong_Kong

## 下载来源

- MaaFramework release API: `https://api.github.com/repos/MaaXYZ/MaaFramework/releases/latest`
- 实际版本: `v5.10.5`
- Windows 包: `https://github.com/MaaXYZ/MaaFramework/releases/download/v5.10.5/MAA-win-x86_64-v5.10.5.zip`
- 下载位置: `D:\codex\MaaLab\downloads\MAA-win-x86_64-v5.10.5.zip`
- 解压位置: `D:\codex\MaaLab\tools\MaaFramework-v5.10.5-win-x86_64`

## MaaPracticeBoilerplate

- 来源: `https://github.com/MaaXYZ/MaaPracticeBoilerplate.git`
- 源模板位置: `D:\codex\MaaLab\MaaPracticeBoilerplate-source`
- 源模板 commit: `9d93b58`
- 项目工作副本: `D:\codex\MaaLab\MaaLeigodMvp`
- 工作副本通过 `git archive` 展开，没有复制 `.git`。

## 项目结构确认

- `D:\codex\MaaLab\MaaLeigodMvp\assets\interface.json`
- `D:\codex\MaaLab\MaaLeigodMvp\assets\resource\pipeline\my_task.json`
- `D:\codex\MaaLab\MaaLeigodMvp\assets\resource\image\empty.png`
- `D:\codex\MaaLab\MaaLeigodMvp\.vscode\settings.json`
- `D:\codex\MaaLab\MaaLeigodMvp\install\MaaPiCli.exe`
- `D:\codex\MaaLab\MaaLeigodMvp\install\interface.json`
- `D:\codex\MaaLab\MaaLeigodMvp\install\resource\pipeline\my_task.json`

## 命令行入口确认

- MaaPiCli 原始位置: `D:\codex\MaaLab\tools\MaaFramework-v5.10.5-win-x86_64\bin\MaaPiCli.exe`
- MaaPiCli 运行位置: `D:\codex\MaaLab\MaaLeigodMvp\install\MaaPiCli.exe`
- `MaaPiCli.exe --help` 实测输出: `signal 22 received, exit`
- 原始 `bin` 目录下运行会尝试读取 `bin/interface.json` 并失败。
- `install` 目录下运行可以识别项目，显示 `MaaLeigodMvp v1.0.0` 并进入 controller/resource 交互选择。
- 选择序列 `1,1,1,1,1` 会走 Android + ADB 自动发现；当前本机没有 ADB 设备，输出 `No device found!`，因此还未进入 task 执行。
- 选择 Win32 控制器 `2` 在当前 MaaPiCli 中被判为 invalid，没有继续用它作为后端验证。

官方发布包里找到的相关示例是 C# sample 中的 `MaaToolkit.Shared.PI.RunCli("../resource", ".cache", false)`。结合实测，当前 CLI 更接近交互式 PI 入口，不是传统可传 `--task` 的命令。

## 运行命令

统一入口：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\run_maa_task.ps1
```

手动复现：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp\install
'1','1','1','1','1' | .\\MaaPiCli.exe
```

## 日志位置

- MaaFramework 日志: `D:\codex\MaaLab\MaaLeigodMvp\install\debug\maafw.log`
- 包装脚本 summary: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_*.summary.log`
- 包装脚本 stdout: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_*.stdout.log`

## 遇到的问题

1. `rg.exe` 在本机对部分路径报 `Access is denied`，目录检查改用 PowerShell `Get-ChildItem` 精确筛选。
2. MaaPiCli 不提供可读 `--help`；必须按 PI 运行目录形态放置 `interface.json` 和 `resource`。
3. `uvx --from maafw-cli maafw-cli --help` 被安全审查拒绝，因为会从 PyPI 下载并执行第三方代码；本阶段未使用该工具。
4. 当前控制台显示模板中文为乱码，但 MaaPiCli 可以解析 `interface.json` 并显示项目信息，说明文件结构可识别。
5. 当前阻塞点是本机没有 ADB 设备；这不是 pipeline/OCR 问题。
## Win32 smoke 验证

2026-06-02 已新增并验证 `Win32SmokeTask`。

- Win32 controller 配置依据: `deps/tools/interface.schema.json` 和模板 `assets/interface.json`。
- 当前 Win32 controller 放在 `interface.json` 第 1 项，窗口匹配为 `.*(无标题|Untitled).*Notepad.*`。
- 当前 task: `Win32SmokeTask -> Win32SmokeTask`。
- 当前 pipeline: `DirectHit` + `DoNothing`。
- MaaPiCli direct 配置: `install/config/maa_pi_config.json`，其中 `task` 为 `[ { "name": "Win32SmokeTask" } ]`。
- 官方 direct 命令依据: `https://github.com/MaaXYZ/MaaFramework/blob/v5.10.5/source/MaaPiCli/README.md`。

实际运行命令：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp\install
.\MaaPiCli.exe -d
```

统一入口：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\run_maa_task.ps1
```

验证结果：成功。stdout 显示 `All tasks have been completed`；`maafw.log` 在 `2026-06-02 16:26:52` 到 `16:26:53` 记录 `Win32SmokeTask` 的 `DirectHit` 识别成功、`DoNothing` action 成功、`Tasker.Task.Succeeded`。

保留的问题：MaaPiCli 交互式重定向输入选择非第 1 项时会出现 `Invalid value`，因此当前推荐 `-d` direct 模式，不再继续模拟交互输入。
## Win32 TemplateMatch smoke 验证

2026-06-02 新增并验证 `NotepadTemplateSmokeTask`。

目标窗口：`maa_template_smoke.txt - Notepad`，文件位置 `D:\codex\MaaLab\MaaLeigodMvp\tmp\maa_template_smoke.txt`，内容为 `MAA_SMOKE_123`。

模板图：

- `D:\codex\MaaLab\MaaLeigodMvp\assets\resource\image\notepad_maa_smoke_123.png`
- 同步运行目录：`D:\codex\MaaLab\MaaLeigodMvp\install\resource\image\notepad_maa_smoke_123.png`

配置变更：

- `assets/interface.json`: 新增 `NotepadTemplateSmokeTask`，Win32 `window_regex` 更新为 `.*maa_template_smoke\\.txt.*Notepad.*`。
- `assets/resource/pipeline/my_task.json`: 新增 `NotepadTemplateSmokeTask`，使用 `TemplateMatch` + `DoNothing`，模板 `notepad_maa_smoke_123.png`，阈值 `0.85`。
- `install/config/maa_pi_config.json`: direct task 更新为 `{ "name": "NotepadTemplateSmokeTask" }`。
- `run_maa_task.ps1`: 默认 preset 更新为 `NotepadTemplateSmokeTask`。

实际运行命令：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\run_maa_task.ps1 -TimeoutSeconds 25
```

最终验证日志：

- Summary: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_20260602-164309.summary.log`
- Stdout: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_20260602-164309.stdout.log`
- MaaFW: `D:\codex\MaaLab\MaaLeigodMvp\install\debug\maafw.log`

验证结果：成功。

- 进入 `NotepadTemplateSmokeTask`。
- 模板加载路径：`install/./resource/image/notepad_maa_smoke_123.png`。
- TemplateMatch 命中：`box=[5,52,105,28]`，`score=1.000000`。
- `Node.Recognition.Succeeded`、`Node.Action.Succeeded`、`Tasker.Task.Succeeded` 均出现。

中间失败记录：第一次模板来自屏幕截图裁剪，实际 Maa 截图里文本位置不同，日志显示 `score=0.407697` 且 `Node.Recognition.Failed`，保存 on_error 图到 `install/debug/on_error/2026.06.02-16.41.07.408_NotepadTemplateSmokeTask.png`。随后使用 Maa 实际 on_error 截图重裁模板，第二次验证成功。