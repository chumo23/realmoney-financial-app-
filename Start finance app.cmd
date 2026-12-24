@echo off
title Finance app (close this window to stop it)
cd /d "%~dp0"
".venv\Scripts\python.exe" -m finance %*
if errorlevel 1 pause
