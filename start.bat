@echo off
cd /d "%~dp0"

start "AssetManagement Backend" /D "%~dp0backend" cmd /k "venv\Scripts\python.exe -m uvicorn app.main:app --reload"

start "AssetManagement Frontend" /D "%~dp0frontend" cmd /k "npm.cmd run dev"

timeout /t 5 /nobreak >nul

start "" "http://localhost:5173"

exit