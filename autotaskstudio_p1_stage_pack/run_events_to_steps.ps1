# 用法：
# powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\run_events_to_steps.ps1 -TraceDir .\traces\trace_xxx

param(
  [Parameter(Mandatory=$true)]
  [string]$TraceDir
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Resolver = Join-Path $ScriptDir "resolve_python.ps1"
. $Resolver
$Python = Resolve-AutoTaskStudioPython -ScriptDir $ScriptDir -PreferVenv
Add-AutoTaskStudioPythonPath -ScriptDir $ScriptDir

& $Python -m autotaskstudio_p1.events_to_steps --trace-dir $TraceDir
