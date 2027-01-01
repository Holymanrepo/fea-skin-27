@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\restore\RESTORE.ps1" -Apply
echo.
echo RESTORE exit code: %ERRORLEVEL%
pause
