@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8

cd /d "%~dp0\EduDigest-Automation"

echo ============================================================
echo EduDigest-Automation 运行脚本
echo ============================================================
echo.
echo 正在运行...
powershell -Command "& { $env:PYTHONIOENCODING='utf-8'; cd '%~dp0\EduDigest-Automation'; python -u simple_main.py }"

echo.
echo ============================================================
echo 运行结束
echo ============================================================
echo.
pause