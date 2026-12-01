@echo off
title PTCL Speed Test Backend API Server
echo ===================================================
echo Starting PTCL Speed Test Backend API Server...
echo ===================================================

if exist "%~dp0venv\Scripts\python.exe" (
    "%~dp0venv\Scripts\python.exe" "%~dp0app.py"
) else (
    "C:\Users\HP\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "%~dp0app.py"
)

pause
