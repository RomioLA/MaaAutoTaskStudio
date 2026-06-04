param(
    [ValidateSet("LeigodBoostMvpTask", "LeigodWin32SmokeTask", "NotepadTemplateSmokeTask", "Win32SmokeTask", "AndroidMyTask1", "Custom")]
    [string]$Preset = "LeigodBoostMvpTask",
    [string[]]$InputSequence,
    [string]$RunLabel,
    [string]$MaaPiCliPath = "D:\codex\MaaLab\MaaLeigodMvp\install\MaaPiCli.exe",
    [int]$TimeoutSeconds = 30,
    [switch]$Direct
)

Set-StrictMode -Version 3.0
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallRoot = Split-Path -Parent $MaaPiCliPath
$LogRoot = Join-Path $ProjectRoot "logs"
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null

if (-not (Test-Path -LiteralPath $MaaPiCliPath)) {
    throw "MaaPiCli.exe not found: $MaaPiCliPath"
}
if (-not (Test-Path -LiteralPath (Join-Path $InstallRoot "interface.json"))) {
    throw "interface.json not found beside MaaPiCli.exe: $InstallRoot"
}
if (-not (Test-Path -LiteralPath (Join-Path $InstallRoot "resource"))) {
    throw "resource directory not found beside MaaPiCli.exe: $InstallRoot"
}

if ($InputSequence -and $InputSequence.Count -eq 1 -and $InputSequence[0] -match ',') {
    $InputSequence = $InputSequence[0].Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ }
}

if (-not $InputSequence -or $InputSequence.Count -eq 0) {
    switch ($Preset) {
        "LeigodBoostMvpTask" {
            # Official MaaPiCli direct mode reads config/maa_pi_config.json.
            $Direct = $true
            if (-not $RunLabel) { $RunLabel = "LeigodBoostMvpTask" }
        }
        "LeigodWin32SmokeTask" {
            # Official MaaPiCli direct mode reads config/maa_pi_config.json.
            $Direct = $true
            if (-not $RunLabel) { $RunLabel = "LeigodWin32SmokeTask" }
        }
        "NotepadTemplateSmokeTask" {
            # Official MaaPiCli direct mode reads config/maa_pi_config.json.
            $Direct = $true
            if (-not $RunLabel) { $RunLabel = "NotepadTemplateSmokeTask" }
        }
        "Win32SmokeTask" {
            # Official MaaPiCli direct mode reads config/maa_pi_config.json.
            $Direct = $true
            if (-not $RunLabel) { $RunLabel = "Win32SmokeTask" }
        }
        "AndroidMyTask1" {
            $InputSequence = @("2", "1", "1")
            if (-not $RunLabel) { $RunLabel = "AndroidMyTask1" }
        }
        "Custom" {
            throw "Preset Custom requires -InputSequence or -Direct."
        }
    }
}
if (-not $RunLabel) { $RunLabel = $Preset }

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$stdoutFile = Join-Path $LogRoot "maa_task_${timestamp}.stdout.log"
$summaryFile = Join-Path $LogRoot "maa_task_${timestamp}.summary.log"
$arguments = if ($Direct) { "-d" } else { "" }

@(
    "time=$((Get-Date).ToString('s'))",
    "project=$ProjectRoot",
    "preset=$Preset",
    "run_label=$RunLabel",
    "maa_pi_cli=$MaaPiCliPath",
    "arguments=$arguments",
    "install_root=$InstallRoot",
    "input_sequence=$($InputSequence -join ',')",
    "timeout_seconds=$TimeoutSeconds",
    "maafw_log=$(Join-Path $InstallRoot 'debug\maafw.log')"
) | Set-Content -LiteralPath $summaryFile -Encoding UTF8

$psi = [System.Diagnostics.ProcessStartInfo]::new()
$psi.FileName = $MaaPiCliPath
$psi.Arguments = $arguments
$psi.WorkingDirectory = $InstallRoot
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.CreateNoWindow = $true

$process = [System.Diagnostics.Process]::new()
$process.StartInfo = $psi
[void]$process.Start()

if (-not $Direct) {
    foreach ($line in $InputSequence) {
        $process.StandardInput.WriteLine($line)
    }
}
$process.StandardInput.Close()

$completed = $process.WaitForExit($TimeoutSeconds * 1000)
if (-not $completed) {
    try { $process.Kill() } catch {}
    $exitCode = 124
    $timedOut = $true
} else {
    $exitCode = $process.ExitCode
    $timedOut = $false
}

$stdout = $process.StandardOutput.ReadToEnd()
$stderr = $process.StandardError.ReadToEnd()
$output = @()
if ($stdout) { $output += $stdout }
if ($stderr) { $output += $stderr }
$output | Set-Content -LiteralPath $stdoutFile -Encoding UTF8

"exit_code=$exitCode" | Add-Content -LiteralPath $summaryFile -Encoding UTF8
"timed_out=$timedOut" | Add-Content -LiteralPath $summaryFile -Encoding UTF8
"stdout=$stdoutFile" | Add-Content -LiteralPath $summaryFile -Encoding UTF8

Write-Host "MaaPiCli exit code: $exitCode"
Write-Host "Timed out: $timedOut"
Write-Host "Summary log: $summaryFile"
Write-Host "Stdout log:  $stdoutFile"
Write-Host "MaaFW log:   $(Join-Path $InstallRoot 'debug\maafw.log')"
$output | ForEach-Object { $_ -split "`r?`n" } | Select-Object -First 120

exit $exitCode
