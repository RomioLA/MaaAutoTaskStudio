# 用法：
# cd D:\codex\MaaLab\MaaLeigodMvp
# powershell -ExecutionPolicy Bypass -File .\autotaskstudio_p1_stage_pack\install_deps.ps1

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Req = Join-Path $ScriptDir "requirements.txt"
$Resolver = Join-Path $ScriptDir "resolve_python.ps1"
. $Resolver

$BasePython = Resolve-AutoTaskStudioPython -ScriptDir $ScriptDir
$DepsDir = Join-Path $ScriptDir ".deps\python"
New-Item -ItemType Directory -Force -Path $DepsDir | Out-Null

Write-Host "[AutoTaskStudio P1] Installing dependencies from $Req"
& $BasePython -m pip install -r $Req --target $DepsDir --upgrade
