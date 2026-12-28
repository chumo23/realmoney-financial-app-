@echo off
title Finance app, made-up data for the game (close this window to stop it)
cd /d "%~dp0"
set "PRACTICE=%TEMP%\capitalworld-practice-%RANDOM%%RANDOM%"
start "CapitalWorld game, made-up records (close this window to stop it)" ".venv\Scripts\python.exe" -m game --port 5232 --practice-link "%PRACTICE%\link" --folder "%PRACTICE%\game"
".venv\Scripts\python.exe" -m finance --demo --port 5230 --link-folder "%PRACTICE%\link"
if errorlevel 1 pause
