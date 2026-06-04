# P2-0c Happy Path Real-Run Wrapper

Version: `p2_0c_real_run_wrapper v0.1.2`

## Scope

This wrapper is used only inside P2-0c to run a guarded MaaPiCli happy-path test after P2-0c preflight has passed.

It is still not P2-1, not AI repair, and not a general failure evidence system.

## Safety boundary

Installer behavior:

- copies files only
- does not run MaaPiCli
- does not click real windows
- does not do UI validation

PlanOnly behavior:

- writes a run plan and summary only
- does not run MaaPiCli
- does not click real windows
- does not do UI validation

Real run behavior:

- requires `-Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick`
- stages the exported P2-0b Maa project into the install root
- writes a runtime-compatible `interface.json` for MaaPiCli direct mode
- writes `config/maa_pi_config.json` using the selected controller, resource package, and task entry
- clears only the runtime MaaFW log before run after copying a pre-run backup into the run output folder
- runs `MaaPiCli.exe -d` with a short timeout
- copies stdout, stderr, and the fresh MaaFW log into the trace output folder
- restores the original install files afterward unless `-KeepStagedFilesOnFailure` is used

## v0.1.1 fix

The first real run exposed a runtime compatibility problem:

- MaaPiCli parsed config with `resource = resource`
- MaaFramework reported `Resource not found [config.resource=resource]`
- stdout showed empty `Resource` and empty `Tasks`
- old MaaFW log lines polluted the summary

The fix is:

- treat `resource` as a ProjectInterface resource package name, not a filesystem path
- write a runtime-compatible ProjectInterface resource entry:
  - `name = ATS_DefaultResource`
  - `path = ["resource"]`
- write task config using the task entry
- clear/rotate `debug/maafw.log` before run so the copied log reflects the current run only


## v0.1.2 fix

The v0.1.1 wrapper exposed a staging bug before MaaPiCli could run:

- `install/resource` could be created empty.
- `resource/pipeline/main.json` was not copied because the copy helper used `-LiteralPath` with a trailing `*`.
- If staging failed before completion, restore was not guaranteed.

v0.1.2 fixes this by enumerating resource directory children explicitly and restoring the install backup even when staging fails.

## Recommended commands

PlanOnly:

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode PlanOnly
```

Real run, only after the target window is prepared:

```powershell
Set-Location -LiteralPath "D:\codex\MaaLab\MaaLeigodMvp"
powershell -ExecutionPolicy Bypass -File .\tools\p2_0c_run_happy_path.ps1 -ProjectRoot . -TraceDir .\traces\trace_20260602_215943 -Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick -TimeoutSeconds 25
```

## Success judgement

Do not trust stdout alone.

A P2-0c happy path pass requires MaaFW log evidence for the current run, especially `Tasker.Task.Succeeded` with the expected `ATS_Start`/`ATS_Click_*` nodes or an equivalent current-run success signal.

A resource/controller/runtime error is still useful P2-0c output, but it is not a happy-path pass.
