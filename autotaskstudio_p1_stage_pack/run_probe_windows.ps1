# 用法：
# cd D:\codex\MaaLab\MaaLeigodMvp
# powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_probe_windows.ps1

param(
  [string]$Keyword = ""
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Resolver = Join-Path $ScriptDir "resolve_python.ps1"
. $Resolver
$Python = Resolve-AutoTaskStudioPython -ScriptDir $ScriptDir -PreferVenv
Add-AutoTaskStudioPythonPath -ScriptDir $ScriptDir

if ($Keyword -ne "") {
  & $Python -m autotaskstudio_p1.probe_windows --keyword $Keyword
} else {
  & $Python -m autotaskstudio_p1.probe_windows
}
