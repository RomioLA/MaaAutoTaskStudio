# 用法：
# cd D:\codex\MaaLab\MaaLeigodMvp
# powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_recorder.ps1
#
# 如遇权限问题，请用管理员 PowerShell 运行。

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Resolver = Join-Path $ScriptDir "resolve_python.ps1"
. $Resolver
$Python = Resolve-AutoTaskStudioPython -ScriptDir $ScriptDir -PreferVenv
Add-AutoTaskStudioPythonPath -ScriptDir $ScriptDir

Write-Host "[AutoTaskStudio P1] Starting recorder GUI..."
& $Python -m autotaskstudio_p1.recorder_gui
