@echo off
chcp 65001 >nul
echo ========================================
echo   Business Radar Startup Script
echo ========================================
echo.

set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%..
set BACKEND_DIR=%PROJECT_ROOT%
set FRONTEND_DIR=%PROJECT_ROOT%\frontend
set CONDA_PYTHON=C:\Users\bowen\.conda\envs\open-business-radar\python.exe

echo SCRIPT_DIR: %SCRIPT_DIR%
echo PROJECT_ROOT: %PROJECT_ROOT%
echo BACKEND_DIR: %BACKEND_DIR%
echo FRONTEND_DIR: %FRONTEND_DIR%
echo CONDA_PYTHON: %CONDA_PYTHON%
echo.

echo [1/2] Starting Backend API...
start "Business Radar API" cmd /k "cd /d %BACKEND_DIR% && %CONDA_PYTHON% scripts/run_api.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Frontend...
start "Business Radar Frontend" cmd /k "cd /d %FRONTEND_DIR% && npm run dev"

echo.
echo ========================================
echo   Services starting...
echo   - Backend API: http://localhost:8000
echo   - Frontend:     http://localhost:5173
echo ========================================
echo.
echo Close individual windows to stop services
pause
