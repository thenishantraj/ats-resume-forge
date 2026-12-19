@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   ATS Resume Forge - Local Windows Launcher
echo ============================================

set "PY_EXE=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
) else if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
)

echo Using Python: %PY_EXE%

echo [1/3] Checking lightweight Python dependencies...
"%PY_EXE%" -c "import fastapi, uvicorn, pydantic, dotenv, httpx, pypdf" 2>nul
if errorlevel 1 (
    echo Installing minimal packages from requirements.txt...
    "%PY_EXE%" -m pip install --quiet -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo [2/3] Checking LaTeX compiler (tectonic / pdflatex)...
"%PY_EXE%" scripts\download_tectonic.py

echo [3/3] Starting ATS Resume Forge at http://localhost:8000 ...
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:8000"
"%PY_EXE%" -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
if errorlevel 1 (
    echo ERROR: Server stopped unexpectedly.
    pause
)
