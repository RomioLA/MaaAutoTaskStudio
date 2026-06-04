@echo off
setlocal
net session >nul 2>&1
if %errorlevel% neq 0 (
  echo Requesting Administrator permission...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
set "PROJECT_ROOT=%~dp0.."
pushd "%PROJECT_ROOT%"
python "tools\p1b_runner_lite.py" recorder
popd
pause
