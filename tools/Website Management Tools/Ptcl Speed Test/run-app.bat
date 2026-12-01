@echo off
title Launch PTCL Speed Test
echo =========================================================
echo Launching PTCL Speed Test Application (Backend & Frontend)
echo =========================================================

echo Starting Backend API Server...
start "PTCL Backend Server" cmd /k "cd /d %~dp0backend && .\venv\Scripts\python.exe app.py"

echo Opening Frontend Workspace in default browser...
timeout /t 2 >nul
start "" "%~dp0frontend\index.html"

echo Application launched!
