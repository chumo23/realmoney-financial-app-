@echo off
cd /d "%~dp0"
start "" ".venv\Scripts\pythonw.exe" -m finance --demo --port 5230
