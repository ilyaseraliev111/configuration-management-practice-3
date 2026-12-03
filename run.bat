@echo off
setlocal
pushd "%~dp0" || exit /b 1
where py >nul 2>nul
if errorlevel 1 (
    python -m src.main %*
) else (
    py -3 -m src.main %*
)
set "vm_exit=%ERRORLEVEL%"
popd
exit /b %vm_exit%
