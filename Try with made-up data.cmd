@echo off
title Finance app, made-up data (close this window to stop it)
cd /d "%~dp0"
".venv\Scripts\python.exe" -m finance --demo --port 5211
if errorlevel 1 pause
