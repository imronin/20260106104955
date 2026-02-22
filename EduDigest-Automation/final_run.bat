@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8

cd /d "%~dp0"
python simple_main.py

echo.
echo ============================================================
echo 运行结束
echo ============================================================
echo.
pause
