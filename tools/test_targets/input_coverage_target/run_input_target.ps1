[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$App = Join-Path $ScriptDir "autotaskstudio_input_target.py"

if (-not (Test-Path -LiteralPath $App)) {
    throw "App not found: $App"
}

Write-Host "[AutoTaskStudio Input Target] Starting local test target..."
Write-Host "[AutoTaskStudio Input Target] This only opens a local Tkinter UI. It does not click other windows."
python $App
