@echo off
title CapitalWorld game (close this window to stop it)
cd /d "%~dp0.."
".venv\Scripts\python.exe" -m game
if errorlevel 1 pause
