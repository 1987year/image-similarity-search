@echo off
cd /d "%~dp0"

echo ================================
echo   Image Similarity Search
echo ================================
echo.

REM Check Python version
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found. Please install Python 3.8~3.12 first.
    echo https://www.python.org/downloads/
    pause >nul
    exit /b 1
)

python -c "import sys; ver=sys.version_info; exit(0 if ver.major==3 and ver.minor<=12 else 1)"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Milvus Lite requires Python 3.8~3.12.
    echo Current Python version:
    python --version
    echo Please install Python 3.12: https://www.python.org/downloads/
    pause >nul
    exit /b 1
)

echo First run will download CLIP model (~350MB)
echo If prompted for email, just press Enter
echo.
echo Open http://localhost:8501 in browser
echo Close this window to stop the server
echo.

python -m streamlit run app.py

echo.
echo Server stopped.
pause >nul
