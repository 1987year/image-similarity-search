@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ================================
echo   图片相似度检索系统
echo ================================
echo.
echo 首次启动会自动下载 CLIP 模型（约 350MB），请耐心等待
echo 如果提示输入邮箱，直接按回车跳过即可
echo.
echo 启动后请访问: http://localhost:8501
echo 关闭此窗口即可停止服务
echo.

python -m streamlit run app.py

pause
