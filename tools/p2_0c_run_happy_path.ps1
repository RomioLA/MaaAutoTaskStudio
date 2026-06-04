param(
    [string]$ProjectRoot = '.',
    [string]$TraceDir = '.\traces\trace_20260602_215943',
    [ValidateSet('PlanOnly', 'RunMaaPiCliDirect')]
    [string]$Mode = 'PlanOnly',
    [string]$TaskEntry = 'ATS_Start',
    [int]$TimeoutSeconds = 25,
    [string]$MaaPiCliPath,
    [string]$ControllerName,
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
    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
    $Object | ConvertTo-Json -Depth 80 | Set-Content -LiteralPath $Path -Encoding UTF8
}

function Remove-JsonComments {
    param([Parameter(Mandatory = $true)][string]$Text)
    $sb = [System.Text.StringBuilder]::new()
    $inString = $false
    $escaped = $false
    $i = 0
    while ($i -lt $Text.Length) {
        $ch = $Text[$i]
        $next = if ($i + 1 -lt $Text.Length) { $Text[$i + 1] } else { [char]0 }

        if ($inString) {
            [void]$sb.Append($ch)
            if ($escaped) { $escaped = $false }
            elseif ($ch -eq '\\') { $escaped = $true }
            elseif ($ch -eq '"') { $inString = $false }
            $i++
            continue
        }

        if ($ch -eq '"') {
            $inString = $true
            [void]$sb.Append($ch)
            $i++
            continue
        }

        if ($ch -eq '/' -and $next -eq '/') {
            while ($i -lt $Text.Length -and $Text[$i] -ne "`n") { $i++ }
            if ($i -lt $Text.Length) { [void]$sb.Append("`n"); $i++ }
            continue
        }

        if ($ch -eq '/' -and $next -eq '*') {
            $i += 2
            while ($i + 1 -lt $Text.Length -and -not ($Text[$i] -eq '*' -and $Text[$i + 1] -eq '/')) { $i++ }
            $i += 2
            continue
        }

        [void]$sb.Append($ch)
        $i++
    }
    return $sb.ToString()
}

function Read-JsonObjectOrEmpty {
    param([Parameter(Mandatory = $true)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return [pscustomobject]@{} }
    $text = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
    if (-not $text.Trim()) { return [pscustomobject]@{} }
    $clean = Remove-JsonComments -Text $text
    return $clean | ConvertFrom-Json
}

function Copy-DirectoryExact {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination
    )
    if (-not (Test-Path -LiteralPath $Source)) { throw "Copy source directory missing: $Source" }
    if (Test-Path -LiteralPath $Destination) { Remove-Item -LiteralPath $Destination -Recurse -Force }
    $parent = Split-Path -Parent $Destination
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    $children = Get-ChildItem -LiteralPath $Source -Force
    foreach ($child in $children) {
        Copy-Item -LiteralPath $child.FullName -Destination $Destination -Recurse -Force
    }
}

function Get-PropertyValueOrNull {
    param($Obj, [string]$Name)
    if ($null -ne $Obj -and ($Obj.PSObject.Properties.Name -contains $Name)) { return $Obj.$Name }
    return $null
}

function Get-ControllerNameFromConfig {
    param($ConfigObj)
    $ctrl = Get-PropertyValueOrNull -Obj $ConfigObj -Name 'controller'
    if ($null -eq $ctrl) { return $null }
    if ($ctrl -is [string] -and $ctrl) { return [string]$ctrl }
    $name = Get-PropertyValueOrNull -Obj $ctrl -Name 'name'
    if ($name) { return [string]$name }
    return $null
}

function Get-ControllerArrayFromInterface {
    param($InterfaceObj)
    $ctrl = Get-PropertyValueOrNull -Obj $InterfaceObj -Name 'controller'
    if ($null -eq $ctrl) { return @() }
    return @($ctrl)
}

function Find-ControllerSource {
    param(
        [string]$ProjectRoot,
        [string]$InstallInterface,
        [string]$ExportInterface
    )
    $candidates = @(
        (Join-Path $ProjectRoot 'assets\interface.json'),
        $InstallInterface,
        $ExportInterface
    )
    foreach ($candidate in $candidates) {
        if (-not (Test-Path -LiteralPath $candidate)) { continue }
        try {
            $obj = Read-JsonObjectOrEmpty -Path $candidate
            $controllers = Get-ControllerArrayFromInterface -InterfaceObj $obj
            if ($controllers.Count -gt 0) {
                return [pscustomobject]@{ path = $candidate; interface = $obj; controllers = $controllers }
            }
        } catch {
            # Continue to next source. The plan will reveal the final selected path.
        }
    }
    return $null
}

function New-RuntimeInterface {
    param(
        [Parameter(Mandatory = $true)]$ExportInterfaceObj,
        [Parameter(Mandatory = $true)]$ControllerSourceObj,
        [Parameter(Mandatory = $true)][string]$TaskEntry,
        [Parameter(Mandatory = $true)][string]$ResourceName
    )

    $runtime = [ordered]@{}
    foreach ($prop in $ExportInterfaceObj.PSObject.Properties) {
        if ($prop.Name -notin @('resource', 'task', 'controller')) {
            $runtime[$prop.Name] = $prop.Value
        }
    }
    if (-not $runtime.Contains('interface_version')) { $runtime['interface_version'] = 2 }
    if (-not $runtime.Contains('name')) { $runtime['name'] = 'AutoTaskStudioExportedDraft' }
    if (-not $runtime.Contains('label')) { $runtime['label'] = 'AutoTaskStudio Exported Draft' }
    $runtime['version'] = 'p2_0c_controller_merge_v0.1.3'

    # v0.1.3 critical fix: keep the original controller definitions from assets/interface.json
    # (or existing install/interface.json as fallback). MaaPiCli direct mode needs the named
    # controller in maa_pi_config.json to exist in interface.json.
    $runtime['controller'] = @($ControllerSourceObj.controllers)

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
        'ATS_Start', 'ATS_Click', 'Tasker\.Task\.Succeeded', 'Tasker\.Task\.Failed',
        'Task\.Succeeded', 'Task\.Failed', 'Resource not found', 'Controller not found',
        'Failed to generate runtime', 'Failed', 'Error', 'exception', 'controller', 'resource', 'pipeline'
    )
    $lines = Select-String -LiteralPath $LogPath -Pattern $patterns -CaseSensitive:$false -ErrorAction SilentlyContinue | Select-Object -Last 160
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
    if ($text -match 'Controller not found') { return 'runtime_controller_error' }
    if ($text -match 'Resource not found|Failed to generate runtime') { return 'runtime_resource_error' }
    if ($text -match 'Tasker\.Task\.Succeeded' -and $text -match 'ATS_Start') { return 'happy_path_succeeded_current_ats' }
    if ($text -match 'Tasker\.Task\.Succeeded') { return 'task_succeeded_check_entry_name' }
    if ($text -match 'Tasker\.Task\.Failed') { return 'task_failed' }
    if ($ExitCode -ne 0) { return 'process_nonzero_no_task_result' }
    return 'process_exit_0_check_log_manually'
}

$ProjectRoot = Resolve-FullPath $ProjectRoot
$TraceDir = Resolve-FullPath $TraceDir
if (-not $MaaPiCliPath) { $MaaPiCliPath = Join-Path $ProjectRoot 'install\MaaPiCli.exe' } else { $MaaPiCliPath = Resolve-FullPath $MaaPiCliPath }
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
function Add-Check { param([string]$Name, [bool]$Pass, [string]$Detail) $script:checks.Add([pscustomobject]@{ name = $Name; pass = $Pass; detail = $Detail }) | Out-Null }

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
        $ExportInterfaceObj = Read-JsonObjectOrEmpty -Path $ExportInterface
        Add-Check 'export_interface_valid_json' $true 'valid JSON/JSONC'
    }
} catch { Add-Check 'export_interface_valid_json' $false $_.Exception.Message }

try {
    if (Test-Path -LiteralPath $ExportMain) {
        $null = Read-JsonObjectOrEmpty -Path $ExportMain
        Add-Check 'export_main_valid_json' $true 'valid JSON/JSONC'
    }
} catch { Add-Check 'export_main_valid_json' $false $_.Exception.Message }

$oldConfig = [pscustomobject]@{}
try {
    if (Test-Path -LiteralPath $InstallConfig) {
        $oldConfig = Read-JsonObjectOrEmpty -Path $InstallConfig
        Add-Check 'old_maa_pi_config_readable' $true $InstallConfig
    } else {
        Add-Check 'old_maa_pi_config_exists' $false $InstallConfig
    }
} catch { Add-Check 'old_maa_pi_config_readable' $false $_.Exception.Message }

if (-not $ControllerName) { $ControllerName = Get-ControllerNameFromConfig -ConfigObj $oldConfig }
if (-not $ControllerName) { $ControllerName = '雷神Win32' }

$ControllerSource = Find-ControllerSource -ProjectRoot $ProjectRoot -InstallInterface $InstallInterface -ExportInterface $ExportInterface
if ($null -eq $ControllerSource) {
    Add-Check 'controller_source_found' $false 'No interface.json with controller definitions found in assets/interface.json, install/interface.json, or exported interface.json.'
} else {
    $names = @($ControllerSource.controllers | ForEach-Object { Get-PropertyValueOrNull -Obj $_ -Name 'name' }) | Where-Object { $_ }
    Add-Check 'controller_source_found' $true $ControllerSource.path
    Add-Check 'controller_name_exists_in_source' ($names -contains $ControllerName) ("controller=$ControllerName; available=" + ($names -join ', '))
}

$blockingErrors = @($checks | Where-Object { -not $_.pass } | ForEach-Object { "$($_.name): $($_.detail)" })

$plan = [ordered]@{
    generated_at = (Get-Date).ToString('s')
    tool_version = 'p2_0c_real_run_wrapper v0.1.3'
    current_stage = 'P2'
    current_work_package = 'P2-0'
    current_subsection = 'P2-0c happy path real-run wrapper'
    mode = $Mode
    safety_boundary = [ordered]@{
        plan_only = ($Mode -eq 'PlanOnly')
        requested_real_run = ($Mode -eq 'RunMaaPiCliDirect')
        allow_real_run = [bool]$AllowRealRun
        allow_real_window_click = [bool]$AllowRealWindowClick
        timeout_seconds = $TimeoutSeconds
        note = 'RunMaaPiCliDirect can screenshot/click the real configured target window. Use only after manual approval.'
    }
    runtime_compat_fix = [ordered]@{
        version = 'v0.1.3'
        resource_package_name = $ResourceName
        config_resource_uses_package_name_not_path = $true
        controller_merge_enabled = $true
        controller_name = $ControllerName
        controller_source = if ($null -ne $ControllerSource) { $ControllerSource.path } else { $null }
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
Write-Host '[P2-0c real-run wrapper] version: v0.1.3'
Write-Host "[P2-0c real-run wrapper] controller: $ControllerName"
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
        controller_name = $ControllerName
        controller_source = $ControllerSource.path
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

if ($TimeoutSeconds -lt 5 -or $TimeoutSeconds -gt 60) { throw 'TimeoutSeconds must be between 5 and 60 for this guarded P2-0c wrapper.' }

$ranMaaPiCli = $false
$timedOut = $false
$exitCode = $null
$restoreErrors = New-Object System.Collections.Generic.List[string]
$restoreAttemptNeeded = $false
$startedAt = Get-Date

try {
    New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
    $restoreAttemptNeeded = $true
    New-Item -ItemType Directory -Force -Path $InstallConfigDir | Out-Null
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $InstallMaaFwLog) | Out-Null

    if (Test-Path -LiteralPath $InstallInterface) { Copy-Item -LiteralPath $InstallInterface -Destination (Join-Path $BackupRoot 'interface.json') -Force }
    if (Test-Path -LiteralPath $InstallConfig) { Copy-Item -LiteralPath $InstallConfig -Destination (Join-Path $BackupRoot 'maa_pi_config.json') -Force }
    if (Test-Path -LiteralPath $InstallResource) { Move-Item -LiteralPath $InstallResource -Destination (Join-Path $BackupRoot 'resource') -Force }
    if (Test-Path -LiteralPath $InstallMaaFwLog) {
        Copy-Item -LiteralPath $InstallMaaFwLog -Destination $PreRunMaaFwLogPath -Force
        Remove-Item -LiteralPath $InstallMaaFwLog -Force
    }

    $runtimeInterface = New-RuntimeInterface -ExportInterfaceObj $ExportInterfaceObj -ControllerSourceObj $ControllerSource -TaskEntry $TaskEntry -ResourceName $ResourceName
    Write-JsonFile -Object $runtimeInterface -Path $InstallInterface
    Copy-DirectoryExact -Source $ExportResource -Destination $InstallResource
# P2_0C_OCR_MODEL_RESOURCE_FIX_V0_1_0_START
# Ensure Maa runtime OCR models survive the P2-0c exported-resource staging step.
# The exported P2-0b resource currently contains pipeline/image but not model/ocr.
$__atsOcrModelSources = @()
try {
    if (Get-Variable -Name ProjectRootPath -ErrorAction SilentlyContinue) {
        $__atsOcrModelSources += (Join-Path $ProjectRootPath "assets\resource\model\ocr")
    }
} catch {}
try {
    if (Get-Variable -Name ProjectRoot -ErrorAction SilentlyContinue) {
        $__atsResolvedProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot -ErrorAction SilentlyContinue).Path
        if ($__atsResolvedProjectRoot) {
            $__atsOcrModelSources += (Join-Path $__atsResolvedProjectRoot "assets\resource\model\ocr")
        }
    }
} catch {}
try {
    $__atsOcrModelSources += (Join-Path (Get-Location).Path "assets\resource\model\ocr")
} catch {}
$__atsOcrModelSource = $__atsOcrModelSources | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
$__atsOcrModelTarget = Join-Path $InstallResource "model\ocr"
if (-not $__atsOcrModelSource) {
    throw "[P2-0c real-run wrapper] OCR model source not found. Expected assets\resource\model\ocr under project root."
}
New-Item -ItemType Directory -Path $__atsOcrModelTarget -Force | Out-Null
$__atsRequiredOcrFiles = @("det.onnx", "rec.onnx", "keys.txt")
foreach ($__atsOcrFile in $__atsRequiredOcrFiles) {
    Copy-Item -LiteralPath (Join-Path $__atsOcrModelSource $__atsOcrFile) -Destination (Join-Path $__atsOcrModelTarget $__atsOcrFile) -Force
    $__atsOcrTargetFile = Join-Path $__atsOcrModelTarget $__atsOcrFile
    if (-not (Test-Path -LiteralPath $__atsOcrTargetFile)) {
        throw "[P2-0c real-run wrapper] OCR model staging incomplete, missing: $__atsOcrTargetFile"
    }
}
Write-Host "[P2-0c real-run wrapper] OCR model staged from: $__atsOcrModelSource"
Write-Host "[P2-0c real-run wrapper] OCR model staged to: $__atsOcrModelTarget"
# P2_0C_OCR_MODEL_RESOURCE_FIX_V0_1_0_END
    if (-not (Test-Path -LiteralPath (Join-Path $InstallResource 'pipeline\main.json'))) {
        throw "staging failed: install resource pipeline main missing: $(Join-Path $InstallResource 'pipeline\main.json')"
    }

    $newConfig = [ordered]@{
        controller = [ordered]@{ name = $ControllerName }
        resource = $ResourceName
        task = @([ordered]@{ name = $TaskEntry; option = @() })
    }
    Write-JsonFile -Object $newConfig -Path $InstallConfig

    Write-Host '[P2-0c real-run wrapper] staged exported Maa project into install root with runtime-compatible ProjectInterface.'
    Write-Host "[P2-0c real-run wrapper] runtime resource package: $ResourceName"
    Write-Host "[P2-0c real-run wrapper] controller merged from: $($ControllerSource.path)"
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
    if (Test-Path -LiteralPath $InstallMaaFwLog) { Copy-Item -LiteralPath $InstallMaaFwLog -Destination $CopiedMaaFwLogPath -Force }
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
    controller_name = $ControllerName
    controller_source = $ControllerSource.path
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
Write-Host "[P2-0c real-run wrapper] controller: $ControllerName"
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
    $importantLogLines | Select-Object -First 60 | ForEach-Object { Write-Host $_ }
}
exit $exitCode

