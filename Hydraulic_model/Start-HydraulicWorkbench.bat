@echo off
setlocal
pushd "%~dp0.." || exit /b 1
set "python_exe=python"
set "bundled_python=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%bundled_python%" set "python_exe=%bundled_python%"
if exist ".venv\Scripts\python.exe" set "python_exe=%CD%\.venv\Scripts\python.exe"
if exist "%~dp0.venv\Scripts\python.exe" set "python_exe=%~dp0.venv\Scripts\python.exe"
if defined VIRTUAL_ENV if exist "%VIRTUAL_ENV%\Scripts\python.exe" set "python_exe=%VIRTUAL_ENV%\Scripts\python.exe"
"%python_exe%" -X utf8 -m Hydraulic_model.workbench
set "exit_status=%ERRORLEVEL%"
popd
if not "%exit_status%"=="0" pause
exit /b %exit_status%
