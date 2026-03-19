@echo off
title AI-Based Time Table Generator — Launcher
color 1F

echo.
echo  ╔══════════════════════════════════════════════════════════════╗
echo  ║        AI-BASED TIME TABLE GENERATOR                        ║
echo  ║        Diljith Krishna U  ^|  23UGAI019                      ║
echo  ║        B.Sc. AI ^& ML  ^|  AJK College, Coimbatore            ║
echo  ╚══════════════════════════════════════════════════════════════╝
echo.

:: ─── Check Python ───────────────────────────────────────────────
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo  [ERROR] Python is not installed or not in PATH.
    echo  Please install Python 3.10+ from https://www.python.org/downloads/
    echo  Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)
echo  [OK] Python found.

:: ─── Check pip ──────────────────────────────────────────────────
pip --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo  [ERROR] pip is not available.
    pause
    exit /b 1
)
echo  [OK] pip found.

:: ─── Install required packages ──────────────────────────────────
echo.
echo  [SETUP] Installing required packages...
echo  (This only takes a moment on first run)
echo.

pip install streamlit pandas --quiet

IF ERRORLEVEL 1 (
    echo.
    echo  [ERROR] Package installation failed.
    echo  Try running this as Administrator, or manually run:
    echo       pip install streamlit pandas
    pause
    exit /b 1
)
echo.
echo  [OK] All packages ready.

:: ─── Move to script directory ───────────────────────────────────
cd /d "%~dp0"

:: ─── Check app files exist ──────────────────────────────────────
IF NOT EXIST "app.py" (
    echo  [ERROR] app.py not found in this folder.
    echo  Make sure app.py, database.py, and scheduler.py are all in the same folder as this .bat file.
    pause
    exit /b 1
)
IF NOT EXIST "database.py" (
    echo  [ERROR] database.py not found.
    pause
    exit /b 1
)
IF NOT EXIST "scheduler.py" (
    echo  [ERROR] scheduler.py not found.
    pause
    exit /b 1
)
echo  [OK] All project files found.

:: ─── Launch app ─────────────────────────────────────────────────
echo.
echo  ══════════════════════════════════════════════════════════════
echo   Launching AI Timetable Generator...
echo   The app will open in your browser automatically.
echo   URL: http://localhost:8501
echo.
echo   To STOP the app: Close this window or press Ctrl+C
echo  ══════════════════════════════════════════════════════════════
echo.

:: Small delay then open browser
start "" /b timeout /t 2 /nobreak >nul
start "" "http://localhost:8501"

:: Run Streamlit
streamlit run app.py --server.port 8501 --server.headless false --browser.gatherUsageStats false

echo.
echo  [INFO] Application stopped.
pause
