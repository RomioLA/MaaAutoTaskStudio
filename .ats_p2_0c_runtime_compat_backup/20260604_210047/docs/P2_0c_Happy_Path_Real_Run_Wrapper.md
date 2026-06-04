# P2-0c Happy Path Real-Run Wrapper

版本：`p2_0c_real_run_wrapper v0.1.0`

## 当前范围

- 当前阶段：P2
- 当前工作包：P2-0：Maa Pipeline 草稿导出 / 最小回放路线
- 当前小节：P2-0c：MaaPiCli happy path 回放

这个工具是 P2-0c 的“带安全栏的真实运行包装器”。它的目标不是稳定化，也不是失败修复，而是让用户在明确批准后，用短超时方式尝试运行 P2-0b 导出的最小 Maa 项目。

## 默认安全行为

默认 `PlanOnly`：

- 不运行 MaaPiCli
- 不点击真实窗口
- 不做 UI 验证
- 只生成 `p2_0c_real_run_plan.json`

真实运行必须显式使用：

```powershell
-Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick
```

## 安装后的安全计划命令

从项目根目录运行：

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode PlanOnly
```

这条命令会生成：

```text
traces\trace_20260602_215943\p2_0c\real_run\<timestamp>\p2_0c_real_run_plan.json
traces\trace_20260602_215943\p2_0c\real_run\<timestamp>\p2_0c_real_run_summary.json
```

## 真实运行命令

只有在用户确认目标窗口已经准备好、目标流程低风险、允许真实点击后，才运行：

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick -TimeoutSeconds 25
```

## 真实运行会做什么

在 `RunMaaPiCliDirect` 模式下，工具会：

1. 检查 P2-0b 导出的 `maa_project` 是否存在。
2. 备份 `install\interface.json`、`install\resource`、`install\config\maa_pi_config.json` 到本次输出目录。
3. 临时把 P2-0b 导出的 `interface.json` 和 `resource` 放到 `install` 目录旁边，让 MaaPiCli 加载。
4. 临时写入 `config\maa_pi_config.json`，任务入口为 `ATS_Start`。
5. 执行 `MaaPiCli.exe -d`。
6. 用 `TimeoutSeconds` 限制运行时间。
7. 保存 stdout、stderr 和 `debug\maafw.log` 副本。
8. 尽量恢复原始 `install` 文件。

## 输出文件

每次运行都会生成一个新目录：

```text
traces\trace_20260602_215943\p2_0c\real_run\<timestamp>\
```

其中包括：

- `p2_0c_real_run_plan.json`
- `p2_0c_real_run_summary.json`
- `maapicli.stdout.log`
- `maapicli.stderr.log`
- `maafw.log`，如果运行后存在
- `install_backup_before_run\`，本次运行前的安装侧备份

## 成功判断

不要只看 stdout。

必须看：

- `p2_0c_real_run_summary.json`
- `maafw.log`
- 是否出现 `Tasker.Task.Succeeded`
- 是否出现 `Tasker.Task.Failed`
- 是否有 resource / pipeline / controller 相关错误

## 本轮不处理

- 不处理广告
- 不处理弹窗
- 不处理已领取/已加速/每日状态变化
- 不做 P2-1 失败证据包
- 不做 AI 修复
- 不做复杂状态机
- 不让 Codex 主动运行真实 UI
