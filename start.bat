@echo off
cd /d "%~dp0"

echo ================================
echo   Image Similarity Search
echo ================================
echo.
echo First run will download CLIP model (~350MB)
echo If prompted for email, just press Enter
echo.
echo Open http://localhost:8501 in browser
echo Close this window to stop the server
echo.

python -m streamlit run app.py
if %ERRORLEVEL% NEQ 0 (
    py -m streamlit run app.py
)

echo.
echo Server stopped.
pause >nul
