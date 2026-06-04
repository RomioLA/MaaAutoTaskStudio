# Maa Win32 notes

## 时间

2026-06-02 Asia/Hong_Kong

## 依据

- 本地模板 Win32 示例: `D:\codex\MaaLab\MaaPracticeBoilerplate-source\assets\interface.json`
- 当前项目配置: `D:\codex\MaaLab\MaaLeigodMvp\assets\interface.json`
- Win32 controller schema: `D:\codex\MaaLab\MaaPracticeBoilerplate-source\deps\tools\interface.schema.json`
- task 配置 schema: `D:\codex\MaaLab\MaaPracticeBoilerplate-source\deps\tools\interface_config.schema.json`
- pipeline schema: `D:\codex\MaaLab\MaaPracticeBoilerplate-source\deps\tools\pipeline.schema.json`
- MaaPiCli 官方 direct 模式说明: `https://github.com/MaaXYZ/MaaFramework/blob/v5.10.5/source/MaaPiCli/README.md`
- 模板内文档链接: `https://maafw.xyz/docs/3.3-ProjectInterfaceV2`, `https://maafw.xyz/docs/2.4-ControlMethods`

## Win32 controller 最小配置

当前项目把 Win32 controller 放在 `controller` 第 1 项，原因是 MaaPiCli 交互式重定向输入实测对第 2 项选择不稳定；direct 模式使用已保存配置运行。

```jsonc
{
  "name": "桌面端",
  "type": "Win32",
  "win32": {
    "class_regex": ".*",
    "window_regex": ".*(无标题|Untitled).*Notepad.*",
    "screencap": "PrintWindow",
    "mouse": "PostMessageWithCursorPos",
    "keyboard": "PostMessageWithCursorPos"
  }
}
```

`window_regex` 当前刻意收窄到空白记事本窗口，避免多 Notepad 窗口时 MaaPiCli 停在 `Select HWND`。

## task 到 pipeline entry

`interface.json` 中新增 task:

```jsonc
{
  "name": "Win32SmokeTask",
  "entry": "Win32SmokeTask"
}
```

`resource/pipeline/my_task.json` 中新增 pipeline 节点:

```jsonc
"Win32SmokeTask": {
  "recognition": "DirectHit",
  "action": "DoNothing"
}
```

依据来自本地 `pipeline.schema.json`: `DirectHit` 是 recognition enum，`DoNothing` 是 action enum。

## MaaPiCli 选择 controller/resource/task

交互式流程实测为：

1. Select controller
2. Select resource
3. Add task
4. Run tasks

但重定向输入下存在异常：菜单显示 `[1-2]` 或 `[1-7]` 时，输入非 1 的选项会被判为 `Invalid value`，例如选择第 2 个 controller 会回到 ADB。最终采用官方 `-d` direct 模式，读取 `install/config/maa_pi_config.json`。

当前 direct 配置中关键字段：

```jsonc
"controller": { "name": "桌面端" },
"resource": "官服",
"task": [ { "name": "Win32SmokeTask" } ]
```

## 本项目当前可运行命令

推荐统一入口：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp
powershell -ExecutionPolicy Bypass -File .\run_maa_task.ps1
```

等价 direct 命令：

```powershell
cd D:\codex\MaaLab\MaaLeigodMvp\install
.\MaaPiCli.exe -d
```

运行前需要存在一个标题匹配 `.*(无标题|Untitled).*Notepad.*` 的记事本窗口。

## 日志位置

- MaaFramework 日志: `D:\codex\MaaLab\MaaLeigodMvp\install\debug\maafw.log`
- 统一入口 summary: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_20260602-162652.summary.log`
- 统一入口 stdout: `D:\codex\MaaLab\MaaLeigodMvp\logs\maa_task_20260602-162652.stdout.log`

## 当前验证结果

成功。

- `MaaPiCli.exe -d` 输出 `All tasks have been completed`。
- `run_maa_task.ps1` 默认入口也输出 `All tasks have been completed`。
- `maafw.log` 记录资源加载成功: `Resource.Loading.Succeeded`。
- `maafw.log` 记录 pipeline 解析到 `Win32SmokeTask`。
- `maafw.log` 记录 task 开始和成功: `Tasker.Task.Starting` / `Tasker.Task.Succeeded`。
- `maafw.log` 记录 Win32 截图分辨率变化，说明已通过 Win32 controller 获取截图。
- `maafw.log` 记录 `DirectHit` 识别成功，`DoNothing` action 成功。

关键日志时间窗口: `2026-06-02 16:26:52` 到 `16:26:53`。

## 失败过程和修正

1. 交互选择第 2 个 controller 时输出 `Invalid value`，随后走回 ADB。修正：把 Win32 controller 放到第 1 项，并改用 direct 模式。
2. 初次 `MaaPiCli.exe -d` 读到了 `Win32SmokeTask`，但同时匹配两个 Notepad 窗口，停在 `Select HWND`。修正：把 `window_regex` 收窄到空白记事本标题。
3. 通过管道/标准输入模拟 `Add task` 和 `Run tasks` 不稳定。修正：使用官方 `-d` direct 模式读取 `config/maa_pi_config.json`。

## 下一步最小修复建议

下一步只做一个最小 TemplateMatch：在 `assets/resource/image` 放一张记事本菜单或空白区域的稳定小图，新增一个只识别不点击的节点，继续用 `MaaPiCli.exe -d` 验证模板加载和识别日志。不要进入雷神广告、OCR 或点击动作。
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

## 雷神 Win32 权限结论

雷神加速器 Win32 自动化必须用管理员权限运行 MaaPiCli / run_maa_task.ps1。

已验证现象：

* 非管理员运行时，Maa 可以连接雷神窗口，也可以截图和 OCR。
* OCR 可命中“妮姬：胜利女神”。
* 点击阶段失败，日志出现 `SetCursorPos failed` / `Failed to PostMessageA` / `error=5`。
* 管理员运行 PowerShell 后，点击成功。

后续规则：

1. 测试雷神 Win32 task 前，必须以管理员权限打开 PowerShell。
2. 如果出现“能识别但点不到”，先检查权限，不要优先改 OCR、Pipeline 或截图方式。
3. `MaaPiCli` stdout 的 `All tasks have been completed` 不能作为成功判断，必须看 `install/debug/maafw.log` 里的 `Tasker.Task.Succeeded` 或 `Tasker.Task.Failed`。
