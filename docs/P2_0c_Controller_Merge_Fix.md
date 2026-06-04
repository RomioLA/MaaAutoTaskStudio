# P2-0c Controller Merge Fix v0.1.3

## Purpose

This package updates `tools/p2_0c_run_happy_path.ps1` to fix the next P2-0c runtime blocker:

```text
Controller not found [config.controller.name=雷神Win32]
Failed to generate runtime
```

## Human explanation

v0.1.2 fixed the resource package problem, but the runtime-compatible `interface.json` did not include the original controller definitions. MaaPiCli direct mode reads `config/maa_pi_config.json`, sees controller `雷神Win32`, and then expects `interface.json` to contain a matching controller definition.

v0.1.3 reads controller definitions from:

1. `assets/interface.json`
2. fallback: `install/interface.json`
3. fallback: exported `p2_0b/maa_project/interface.json`

Then it merges those controller definitions into the temporary runtime `install/interface.json` while still using the P2-0b exported `resource` and `ATS_Start` task.

## Safety boundary

- Installer only copies files.
- PlanOnly does not run MaaPiCli.
- Real run requires explicit `-Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick`.
- The real run may screenshot or click the configured target window.
- The wrapper backs up and restores `install/interface.json`, `install/resource`, and `install/config/maa_pi_config.json` unless `-KeepStagedFilesOnFailure` is used.

## Acceptance commands

From project root:

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode PlanOnly
```

If PlanOnly passes and the user intentionally prepared the target window:

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick -TimeoutSeconds 25
```

## Pass/fail note

P2-0c only passes if the fresh `maafw.log` contains current ATS evidence, such as `ATS_Start` / `ATS_Click` and `Tasker.Task.Succeeded`.

Do not treat stdout alone as success.
