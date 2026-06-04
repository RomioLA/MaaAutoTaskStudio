# AutoTaskStudio P1-B installer
# 用法：
# 1. 解压 autotaskstudio_p1b_stage_pack.zip
# 2. 在 PowerShell 进入解压目录
# 3. 运行：
#    powershell -ExecutionPolicy Bypass -File .\install_p1b_files.ps1 -ProjectRoot "D:\codex\MaaLab\MaaLeigodMvp"

param(
    [string]$ProjectRoot = "D:\codex\MaaLab\MaaLeigodMvp"
)

$ErrorActionPreference = "Stop"

$SourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)

if (!(Test-Path $ProjectRoot)) {
    throw "ProjectRoot 不存在：$ProjectRoot"
}

$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupRoot = Join-Path $ProjectRoot ".p1b_backup_$Stamp"
New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null

$Files = @(
    @{ Src = "tools\p1b_common.py"; Dst = "tools\p1b_common.py" },
    @{ Src = "tools\p1b_build_candidates.py"; Dst = "tools\p1b_build_candidates.py" },
    @{ Src = "tools\p1b_finalize_annotations.py"; Dst = "tools\p1b_finalize_annotations.py" },
    @{ Src = "tools\p1b_validate.py"; Dst = "tools\p1b_validate.py" },
    @{ Src = "docs\P1B_USAGE.md"; Dst = "docs\P1B_USAGE.md" }
)

foreach ($File in $Files) {
    $Src = Join-Path $SourceRoot $File.Src
    $Dst = Join-Path $ProjectRoot $File.Dst

    if (!(Test-Path $Src)) {
        throw "源文件不存在：$Src"
    }

    $DstDir = Split-Path -Parent $Dst
    New-Item -ItemType Directory -Force -Path $DstDir | Out-Null

    if (Test-Path $Dst) {
        $BackupDst = Join-Path $BackupRoot $File.Dst
        $BackupDir = Split-Path -Parent $BackupDst
        New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
        Copy-Item -Force $Dst $BackupDst
        Write-Host "[INFO] 已备份：$Dst -> $BackupDst"
    }

    Copy-Item -Force $Src $Dst
    Write-Host "[OK] 已复制：$Dst"
}

Write-Host ""
Write-Host "[OK] P1-B 文件安装完成"
Write-Host "项目目录：$ProjectRoot"
Write-Host "备份目录：$BackupRoot"
Write-Host ""
Write-Host "下一步，在管理员 PowerShell 运行："
Write-Host "Set-Location `"$ProjectRoot`""
Write-Host "python .\tools\p1b_build_candidates.py --trace `".\traces\trace_20260602_201145`""
