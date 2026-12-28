@echo off
title Finance app with phone sync, made-up data (close this window to stop it)
cd /d "%~dp0"
".venv\Scripts\python.exe" -m finance --demo --port 5215
if errorlevel 1 pause
