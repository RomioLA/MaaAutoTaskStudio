@echo off
setlocal
set "PROJECT_ROOT=%~dp0.."
pushd "%PROJECT_ROOT%"
python "tools\p1b_runner_lite.py" open-project
popd
pause
