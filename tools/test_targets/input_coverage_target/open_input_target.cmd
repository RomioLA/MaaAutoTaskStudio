@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [AutoTaskStudio Input Target] Starting...
echo This only opens a local test window. It does not run MaaPiCli or click other windows.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_input_target.ps1"
pause
