@echo off
chcp 65001 >nul
echo.
echo  ╔══════════════════════════════════════╗
echo  ║       AI-NATIVE-TEAM  启动中...      ║
echo  ╚══════════════════════════════════════╝
echo.

cd /d "%~dp0"

where streamlit >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 streamlit，请先执行：pip install streamlit
    pause
    exit /b 1
)

echo [OK] 启动 Streamlit 应用...
echo [OK] 浏览器将自动打开 http://localhost:8501
echo.

set PYTHONPATH=%~dp0
streamlit run app/main.py

pause
