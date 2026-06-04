param(
    [string]$ProjectRoot = '.',
    [string]$TraceDir = '.\traces\trace_20260602_215943',
    [ValidateSet('PlanOnly', 'RunMaaPiCliDirect')]
    [string]$Mode = 'PlanOnly',
    [string]$TaskEntry = 'ATS_Start',
    [int]$TimeoutSeconds = 25,
    [string]$MaaPiCliPath,
    [switch]$AllowRealRun,
    [switch]$AllowRealWindowClick,
    [switch]$KeepStagedFilesOnFailure
)

Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Stop'

function Resolve-FullPath {
    param([Parameter(Mandatory = $true)][string]$Path)
    if ([System.IO.Path]::IsPathRooted($Path)) { return [System.IO.Path]::GetFullPath($Path) }
    return [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Path))
}

function Write-JsonFile {
    param(
        [Parameter(Mandatory = $true)]$Object,
        [Parameter(Mandatory = $true)][string]$Path
    )
    $Object | ConvertTo-Json -Depth 40 | Set-Content -LiteralPath $Path -Encoding UTF8
}

function Read-JsonObjectOrEmpty {
    param([Parameter(Mandatory = $true)][string]$Path)
    if (Test-Path -LiteralPath $Path) {
        $text = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
        if ($text.Trim()) { return $text | ConvertFrom-Json }
    }
    return [pscustomobject]@{}
}

function Copy-DirectoryExact {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination
    )
    if (-not (Test-Path -LiteralPath $Source)) {
        throw "Copy source directory missing: $Source"
    }
    if (Test-Path -LiteralPath $Destination) {
        Remove-Item -LiteralPath $Destination -Recurse -Force
    }
    $parent = Split-Path -Parent $Destination
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null

    # Important: do NOT use -LiteralPath with a trailing '*'. LiteralPath treats '*'
    # as a real filename and can create an empty destination without copying children.
    # Enumerate children explicitly so nested resource/pipeline/main.json is copied.
    $children = Get-ChildItem -LiteralPath $Source -Force
    foreach ($child in $children) {
        Copy-Item -LiteralPath $child.FullName -Destination $Destination -Recurse -Force
    }
}

function Get-FirstControllerName {
    param($InterfaceObj, $OldConfig)
    if ($OldConfig -and ($OldConfig.PSObject.Properties.Name -contains 'controller')) {
        $ctrl = $OldConfig.controller
        if ($ctrl -and ($ctrl.PSObject.Properties.Name -contains 'name') -and $ctrl.name) { return [string]$ctrl.name }
        if ($ctrl -is [string] -and $ctrl) { return [string]$ctrl }
    }
    if ($InterfaceObj -and ($InterfaceObj.PSObject.Properties.Name -contains 'controller')) {
        $controllers = @($InterfaceObj.controller)
        if ($controllers.Count -gt 0 -and ($controllers[0].PSObject.Properties.Name -contains 'name')) { return [string]$controllers[0].name }
    }
    return $null
}

function New-RuntimeInterface {
    param(
        [Parameter(Mandatory = $true)]$ExportInterfaceObj,
        [Parameter(Mandatory = $true)][string]$TaskEntry,
        [Parameter(Mandatory = $true)][string]$ResourceName
    )

    $runtime = [ordered]@{}

    foreach ($prop in $ExportInterfaceObj.PSObject.Properties) {
        if ($prop.Name -ne 'resource' -and $prop.Name -ne 'task') {
            $runtime[$prop.Name] = $prop.Value
        }
    }

    if (-not $runtime.Contains('interface_version')) { $runtime['interface_version'] = 2 }
    if (-not $runtime.Contains('name')) { $runtime['name'] = 'AutoTaskStudioExportedDraft' }
    if (-not $runtime.Contains('label')) { $runtime['label'] = 'AutoTaskStudio Exported Draft' }
    if (-not $runtime.Contains('version')) { $runtime['version'] = 'p2_0c_runtime_compat_v0.1.2' }

    $runtime['resource'] = @(
        [ordered]@{
            name = $ResourceName
            label = 'AutoTaskStudio Exported Resource'
            path = @('resource')
        }
    )

    $runtime['task'] = @(
        [ordered]@{
            name = $TaskEntry
            label = $TaskEntry
            entry = $TaskEntry
            resource = @($ResourceName)
            description = 'AutoTaskStudio P2-0c runtime task generated from P2-0b project skeleton.'
        }
    )

    return $runtime
}

function Find-ImportantLogLines {
    param([string]$LogPath)
    if (-not (Test-Path -LiteralPath $LogPath)) { return @() }
    $patterns = @(
        'ATS_Start',
        'ATS_Click',
        'Tasker\.Task\.Succeeded',
        'Tasker\.Task\.Failed',
        'Task\.Succeeded',
        'Task\.Failed',
        'Resource not found',
        'Failed to generate runtime',
        'Failed',
        'Error',
        'exception',
        'controller',
        'resource',
        'pipeline'
    )
    $lines = Select-String -LiteralPath $LogPath -Pattern $patterns -CaseSensitive:$false -ErrorAction SilentlyContinue | Select-Object -Last 120
    return @($lines | ForEach-Object { $_.Line })
}

function Get-RunJudgement {
    param(
        [string]$LogPath,
        [Nullable[int]]$ExitCode,
        [bool]$TimedOut
    )
    if ($TimedOut) { return 'timeout' }
    if (-not (Test-Path -LiteralPath $LogPath)) { return 'no_maafw_log' }
    $text = Get-Content -LiteralPath $LogPath -Raw -Encoding UTF8
    if ($text -match 'Resource not found|Failed to generate runtime') { return 'runtime_resource_error' }
    if ($text -match 'Tasker\.Task\.Succeeded' -and $text -match 'ATS_Start') { return 'happy_path_succeeded_current_ats' }
    if ($text -match 'Tasker\.Task\.Succeeded') { return 'task_succeeded_check_entry_name' }
    if ($text -match 'Tasker\.Task\.Failed') { return 'task_failed' }
    if ($ExitCode -ne 0) { return 'process_nonzero_no_task_result' }
    return 'process_exit_0_check_log_manually'
}

$ProjectRoot = Resolve-FullPath $ProjectRoot
$TraceDir = Resolve-FullPath $TraceDir
if (-not $MaaPiCliPath) {
    $MaaPiCliPath = Join-Path $ProjectRoot 'install\MaaPiCli.exe'
} else {
    $MaaPiCliPath = Resolve-FullPath $MaaPiCliPath
}
$InstallRoot = Split-Path -Parent $MaaPiCliPath
$MaaProjectDir = Join-Path $TraceDir 'p2_0b\maa_project'
$ExportInterface = Join-Path $MaaProjectDir 'interface.json'
$ExportResource = Join-Path $MaaProjectDir 'resource'
$ExportMain = Join-Path $ExportResource 'pipeline\main.json'
$RunRoot = Join-Path $TraceDir (Join-Path 'p2_0c' (Join-Path 'real_run' (Get-Date -Format 'yyyyMMdd_HHmmss')))
New-Item -ItemType Directory -Force -Path $RunRoot | Out-Null

$PlanPath = Join-Path $RunRoot 'p2_0c_real_run_plan.json'
$SummaryPath = Join-Path $RunRoot 'p2_0c_real_run_summary.json'
$StdoutPath = Join-Path $RunRoot 'maapicli.stdout.log'
$StderrPath = Join-Path $RunRoot 'maapicli.stderr.log'
$CopiedMaaFwLogPath = Join-Path $RunRoot 'maafw.log'
$PreRunMaaFwLogPath = Join-Path $RunRoot 'maafw.before_run.log'
$BackupRoot = Join-Path $RunRoot 'install_backup_before_run'

$InstallInterface = Join-Path $InstallRoot 'interface.json'
$InstallResource = Join-Path $InstallRoot 'resource'
$InstallConfigDir = Join-Path $InstallRoot 'config'
$InstallConfig = Join-Path $InstallConfigDir 'maa_pi_config.json'
$InstallMaaFwLog = Join-Path $InstallRoot 'debug\maafw.log'

$ResourceName = 'ATS_DefaultResource'

$checks = New-Object System.Collections.Generic.List[object]
function Add-Check {
    param([string]$Name, [bool]$Pass, [string]$Detail)
    $script:checks.Add([pscustomobject]@{ name = $Name; pass = $Pass; detail = $Detail }) | Out-Null
}

Add-Check 'project_root_exists' (Test-Path -LiteralPath $ProjectRoot) $ProjectRoot
Add-Check 'trace_dir_exists' (Test-Path -LiteralPath $TraceDir) $TraceDir
Add-Check 'maa_project_dir_exists' (Test-Path -LiteralPath $MaaProjectDir) $MaaProjectDir
Add-Check 'export_interface_exists' (Test-Path -LiteralPath $ExportInterface) $ExportInterface
Add-Check 'export_resource_exists' (Test-Path -LiteralPath $ExportResource) $ExportResource
Add-Check 'export_main_exists' (Test-Path -LiteralPath $ExportMain) $ExportMain
Add-Check 'maapicli_exists' (Test-Path -LiteralPath $MaaPiCliPath) $MaaPiCliPath
Add-Check 'install_root_exists' (Test-Path -LiteralPath $InstallRoot) $InstallRoot

$ExportInterfaceObj = $null
try {
    if (Test-Path -LiteralPath $ExportInterface) {
        $ExportInterfaceObj = Get-Content -LiteralPath $ExportInterface -Raw -Encoding UTF8 | ConvertFrom-Json
        Add-Check 'export_interface_valid_json' $true 'valid JSON'
        $resourceShape = if (($ExportInterfaceObj.PSObject.Properties.Name -contains 'resource') -and ($ExportInterfaceObj.resource -is [System.Array])) { 'array' } else { 'not_array_runtime_fix_needed' }
        Add-Check 'export_interface_resource_shape_checked' $true $resourceShape
    }
} catch { Add-Check 'export_interface_valid_json' $false $_.Exception.Message }
try {
    if (Test-Path -LiteralPath $ExportMain) {
        $null = Get-Content -LiteralPath $ExportMain -Raw -Encoding UTF8 | ConvertFrom-Json
        Add-Check 'export_main_valid_json' $true 'valid JSON'
    }
} catch { Add-Check 'export_main_valid_json' $false $_.Exception.Message }

$blockingErrors = @($checks | Where-Object { -not $_.pass } | ForEach-Object { "$($_.name): $($_.detail)" })

$plan = [ordered]@{
    generated_at = (Get-Date).ToString('s')
    tool_version = 'p2_0c_real_run_wrapper v0.1.2'
    current_stage = 'P2'
    current_work_package = 'P2-0'
    current_subsection = 'P2-0c happy path real-run wrapper'
    mode = $Mode
    safety_boundary = [ordered]@{
        install_only = $false
        plan_only = ($Mode -eq 'PlanOnly')
        requested_real_run = ($Mode -eq 'RunMaaPiCliDirect')
        allow_real_run = [bool]$AllowRealRun
        allow_real_window_click = [bool]$AllowRealWindowClick
        timeout_seconds = $TimeoutSeconds
        note = 'RunMaaPiCliDirect can screenshot/click the real configured target window. Use only after manual approval.'
    }
    runtime_compat_fix = [ordered]@{
        resource_package_name = $ResourceName
        interface_resource_is_package_array = $true
        config_resource_uses_package_name_not_path = $true
        rotate_maafw_log_before_run = $true
    }
    paths = [ordered]@{
        project_root = $ProjectRoot
        trace_dir = $TraceDir
        maa_project_dir = $MaaProjectDir
        exported_interface = $ExportInterface
        exported_resource = $ExportResource
        exported_main = $ExportMain
        maapicli = $MaaPiCliPath
        install_root = $InstallRoot
        install_config = $InstallConfig
        install_maafw_log = $InstallMaaFwLog
        run_output_dir = $RunRoot
    }
    intended_operation = [ordered]@{
        task_entry = $TaskEntry
        direct_mode_args = '-d'
        staged_files = @('install/interface.json', 'install/resource', 'install/config/maa_pi_config.json')
        backup_strategy = 'Back up existing install interface/resource/config and maafw.log, stage runtime-compatible PI and resource, run MaaPiCli -d, then restore in finally block.'
    }
    checks = $checks
    blocking_errors = $blockingErrors
}
Write-JsonFile -Object $plan -Path $PlanPath

Write-Host "[P2-0c real-run wrapper] mode: $Mode"
Write-Host "[P2-0c real-run wrapper] version: v0.1.2"
Write-Host "[P2-0c real-run wrapper] plan: $PlanPath"
Write-Host "[P2-0c real-run wrapper] output dir: $RunRoot"

if ($blockingErrors.Count -gt 0) {
    Write-Host '[P2-0c real-run wrapper] status: blocked'
    $summary = [ordered]@{
        status = 'blocked'
        ran_maapicli = $false
        ran_real_maa = $false
        did_ui_validation = $false
        errors = $blockingErrors
        plan = $PlanPath
    }
    Write-JsonFile -Object $summary -Path $SummaryPath
    throw "Blocking pre-run checks failed. See: $SummaryPath"
}

if ($Mode -eq 'PlanOnly') {
    Write-Host '[P2-0c real-run wrapper] status: plan_only_pass'
    Write-Host '[P2-0c real-run wrapper] ran MaaPiCli: no'
    Write-Host '[P2-0c real-run wrapper] ran real Maa: no'
    Write-Host '[P2-0c real-run wrapper] did UI validation: no'
    $summary = [ordered]@{
        status = 'plan_only_pass'
        ran_maapicli = $false
        ran_real_maa = $false
        did_ui_validation = $false
        output_dir = $RunRoot
        plan = $PlanPath
        next_step = 'Review the plan. Real run requires -Mode RunMaaPiCliDirect -AllowRealRun -AllowRealWindowClick.'
    }
    Write-JsonFile -Object $summary -Path $SummaryPath
    exit 0
}

if (-not $AllowRealRun -or -not $AllowRealWindowClick) {
    Write-Host '[P2-0c real-run wrapper] status: safety_stop'
    Write-Host '[P2-0c real-run wrapper] ran MaaPiCli: no'
    Write-Host '[P2-0c real-run wrapper] ran real Maa: no'
    Write-Host '[P2-0c real-run wrapper] did UI validation: no'
    $summary = [ordered]@{
        status = 'safety_stop'
        ran_maapicli = $false
        ran_real_maa = $false
        did_ui_validation = $false
        reason = 'Real run requires both -AllowRealRun and -AllowRealWindowClick.'
        output_dir = $RunRoot
        plan = $PlanPath
    }
    Write-JsonFile -Object $summary -Path $SummaryPath
    throw 'Safety stop: add both -AllowRealRun and -AllowRealWindowClick only after the user intentionally prepares the target window.'
}

if ($TimeoutSeconds -lt 5 -or $TimeoutSeconds -gt 60) {
    throw 'TimeoutSeconds must be between 5 and 60 for this guarded P2-0c wrapper.'
}

$ranMaaPiCli = $false
$timedOut = $false
$exitCode = $null
$restoreErrors = New-Object System.Collections.Generic.List[string]
$stageCompleted = $false
$restoreAttemptNeeded = $false
$startedAt = Get-Date

try {
    New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
    $restoreAttemptNeeded = $true
    New-Item -ItemType Directory -Force -Path $InstallConfigDir | Out-Null
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $InstallMaaFwLog) | Out-Null

    if (Test-Path -LiteralPath $InstallInterface) {
        Copy-Item -LiteralPath $InstallInterface -Destination (Join-Path $BackupRoot 'interface.json') -Force
    }
    if (Test-Path -LiteralPath $InstallConfig) {
        Copy-Item -LiteralPath $InstallConfig -Destination (Join-Path $BackupRoot 'maa_pi_config.json') -Force
    }
    if (Test-Path -LiteralPath $InstallResource) {
        Move-Item -LiteralPath $InstallResource -Destination (Join-Path $BackupRoot 'resource') -Force
    }
    if (Test-Path -LiteralPath $InstallMaaFwLog) {
        Copy-Item -LiteralPath $InstallMaaFwLog -Destination $PreRunMaaFwLogPath -Force
        Remove-Item -LiteralPath $InstallMaaFwLog -Force
    }

    $oldConfig = Read-JsonObjectOrEmpty -Path (Join-Path $BackupRoot 'maa_pi_config.json')
    $runtimeInterface = New-RuntimeInterface -ExportInterfaceObj $ExportInterfaceObj -TaskEntry $TaskEntry -ResourceName $ResourceName
    Write-JsonFile -Object $runtimeInterface -Path $InstallInterface
    Copy-DirectoryExact -Source $ExportResource -Destination $InstallResource

    if (-not (Test-Path -LiteralPath $InstallResource)) { throw "staging failed: install resource directory missing: $InstallResource" }
    if (-not (Test-Path -LiteralPath (Join-Path $InstallResource 'pipeline\main.json'))) { throw "staging failed: install resource pipeline main missing: $(Join-Path $InstallResource 'pipeline\main.json')" }

    $newConfig = [ordered]@{}
    if ($oldConfig.PSObject.Properties.Name -contains 'controller') { $newConfig.controller = $oldConfig.controller }
    $newConfig.resource = $ResourceName
    $newConfig.task = @([ordered]@{ name = $TaskEntry; option = @() })
    Write-JsonFile -Object $newConfig -Path $InstallConfig
    $stageCompleted = $true

    Write-Host '[P2-0c real-run wrapper] staged exported Maa project into install root with runtime-compatible ProjectInterface.'
    Write-Host "[P2-0c real-run wrapper] runtime resource package: $ResourceName"
    Write-Host '[P2-0c real-run wrapper] cleared MaaFW log before run to avoid stale log pollution.'
    Write-Host '[P2-0c real-run wrapper] about to run MaaPiCli -d. This may screenshot/click the configured real target.'

    $psi = [System.Diagnostics.ProcessStartInfo]::new()
    $psi.FileName = $MaaPiCliPath
    $psi.Arguments = '-d'
    $psi.WorkingDirectory = $InstallRoot
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true

    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $psi
    [void]$process.Start()
    $ranMaaPiCli = $true
    try { $process.StandardInput.WriteLine('') } catch {}
    try { $process.StandardInput.Close() } catch {}

    $completed = $process.WaitForExit($TimeoutSeconds * 1000)
    if (-not $completed) {
        $timedOut = $true
        try { $process.Kill() } catch {}
        $exitCode = 124
    } else {
        $timedOut = $false
        $exitCode = $process.ExitCode
    }

    $stdout = $process.StandardOutput.ReadToEnd()
    $stderr = $process.StandardError.ReadToEnd()
    if ($stdout) { $stdout | Set-Content -LiteralPath $StdoutPath -Encoding UTF8 } else { '' | Set-Content -LiteralPath $StdoutPath -Encoding UTF8 }
    if ($stderr) { $stderr | Set-Content -LiteralPath $StderrPath -Encoding UTF8 } else { '' | Set-Content -LiteralPath $StderrPath -Encoding UTF8 }

    if (Test-Path -LiteralPath $InstallMaaFwLog) {
        Copy-Item -LiteralPath $InstallMaaFwLog -Destination $CopiedMaaFwLogPath -Force
    }
}
finally {
    if ($restoreAttemptNeeded -and -not $KeepStagedFilesOnFailure) {
        try {
            if (Test-Path -LiteralPath $InstallResource) { Remove-Item -LiteralPath $InstallResource -Recurse -Force }
            if (Test-Path -LiteralPath (Join-Path $BackupRoot 'resource')) { Move-Item -LiteralPath (Join-Path $BackupRoot 'resource') -Destination $InstallResource -Force }
        } catch { $restoreErrors.Add("resource restore failed: $($_.Exception.Message)") | Out-Null }
        try {
            if (Test-Path -LiteralPath (Join-Path $BackupRoot 'interface.json')) { Copy-Item -LiteralPath (Join-Path $BackupRoot 'interface.json') -Destination $InstallInterface -Force }
        } catch { $restoreErrors.Add("interface restore failed: $($_.Exception.Message)") | Out-Null }
        try {
            if (Test-Path -LiteralPath (Join-Path $BackupRoot 'maa_pi_config.json')) { Copy-Item -LiteralPath (Join-Path $BackupRoot 'maa_pi_config.json') -Destination $InstallConfig -Force }
        } catch { $restoreErrors.Add("maa_pi_config restore failed: $($_.Exception.Message)") | Out-Null }
    }
}

$importantLogLines = Find-ImportantLogLines -LogPath $CopiedMaaFwLogPath
$status = if ($timedOut) { 'timeout' } elseif ($exitCode -eq 0) { 'process_exit_0_check_maafw_log' } else { 'process_nonzero_check_maafw_log' }
$judgement = Get-RunJudgement -LogPath $CopiedMaaFwLogPath -ExitCode $exitCode -TimedOut $timedOut
$finishedAt = Get-Date
$summary = [ordered]@{
    status = $status
    judgement = $judgement
    ran_maapicli = $ranMaaPiCli
    ran_real_maa = $ranMaaPiCli
    did_ui_validation = $false
    started_at = $startedAt.ToString('s')
    finished_at = $finishedAt.ToString('s')
    timeout_seconds = $TimeoutSeconds
    timed_out = $timedOut
    exit_code = $exitCode
    restored_install_files = (-not $KeepStagedFilesOnFailure)
    restore_errors = @($restoreErrors)
    output_dir = $RunRoot
    stdout = $StdoutPath
    stderr = $StderrPath
    copied_maafw_log = if (Test-Path -LiteralPath $CopiedMaaFwLogPath) { $CopiedMaaFwLogPath } else { $null }
    pre_run_maafw_log_backup = if (Test-Path -LiteralPath $PreRunMaaFwLogPath) { $PreRunMaaFwLogPath } else { $null }
    runtime_resource_package = $ResourceName
    important_maafw_log_lines = @($importantLogLines)
    success_judgement_note = 'Do not trust stdout alone. For P2-0c pass, check fresh maafw.log for Tasker.Task.Succeeded with ATS_Start/ATS_Click current-run evidence.'
}
Write-JsonFile -Object $summary -Path $SummaryPath

Write-Host "[P2-0c real-run wrapper] status: $status"
Write-Host "[P2-0c real-run wrapper] judgement: $judgement"
Write-Host "[P2-0c real-run wrapper] ran MaaPiCli: $ranMaaPiCli"
Write-Host "[P2-0c real-run wrapper] ran real Maa: $ranMaaPiCli"
Write-Host '[P2-0c real-run wrapper] did UI validation: no'
Write-Host "[P2-0c real-run wrapper] exit code: $exitCode"
Write-Host "[P2-0c real-run wrapper] timed out: $timedOut"
Write-Host "[P2-0c real-run wrapper] summary: $SummaryPath"
Write-Host "[P2-0c real-run wrapper] stdout: $StdoutPath"
Write-Host "[P2-0c real-run wrapper] stderr: $StderrPath"
Write-Host "[P2-0c real-run wrapper] copied MaaFW log: $CopiedMaaFwLogPath"
Write-Host "[P2-0c real-run wrapper] pre-run MaaFW log backup: $PreRunMaaFwLogPath"
if ($restoreErrors.Count -gt 0) {
    Write-Host '[P2-0c real-run wrapper] restore warnings:'
    $restoreErrors | ForEach-Object { Write-Host " - $_" }
}
if ($importantLogLines.Count -gt 0) {
    Write-Host '[P2-0c real-run wrapper] important MaaFW log lines:'
    $importantLogLines | Select-Object -First 40 | ForEach-Object { Write-Host $_ }
}
exit $exitCode
