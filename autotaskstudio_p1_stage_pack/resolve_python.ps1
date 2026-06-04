$ErrorActionPreference = "Stop"

function Resolve-AutoTaskStudioPython {
  param(
    [Parameter(Mandatory=$true)]
    [string]$ScriptDir,
    [switch]$PreferVenv
  )

  $VenvPython = Join-Path $ScriptDir ".venv\Scripts\python.exe"
  if ($PreferVenv -and (Test-Path -LiteralPath $VenvPython)) {
    return $VenvPython
  }

  if ($env:AUTOTASKSTUDIO_PYTHON -and (Test-Path -LiteralPath $env:AUTOTASKSTUDIO_PYTHON)) {
    return $env:AUTOTASKSTUDIO_PYTHON
  }

  $CodexPython = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
  if (Test-Path -LiteralPath $CodexPython) {
    return $CodexPython
  }

  return "python"
}

function Add-AutoTaskStudioPythonPath {
  param(
    [Parameter(Mandatory=$true)]
    [string]$ScriptDir
  )

  $DepsDir = Join-Path $ScriptDir ".deps\python"
  $SrcDir = Join-Path $ScriptDir "src"
  if (Test-Path -LiteralPath $DepsDir) {
    $Pywin32Dir = Join-Path $DepsDir "win32"
    $Pywin32LibDir = Join-Path $Pywin32Dir "lib"
    $PythonwinDir = Join-Path $DepsDir "pythonwin"
    $env:PYTHONPATH = "$DepsDir;$Pywin32Dir;$Pywin32LibDir;$PythonwinDir;$SrcDir;$env:PYTHONPATH"
    $Pywin32DllDir = Join-Path $DepsDir "pywin32_system32"
    if (Test-Path -LiteralPath $Pywin32DllDir) {
      $env:AUTOTASKSTUDIO_PYWIN32_DLL_DIR = $Pywin32DllDir
      $env:PATH = "$Pywin32DllDir;$env:PATH"
    }
  } else {
    $env:PYTHONPATH = "$SrcDir;$env:PYTHONPATH"
  }
}
