@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8

cd /d "%~dp0"
echo ============================================================
echo EduDigest-Automation 完整版运行脚本
echo ============================================================
echo.

echo [启动] 完整版项目...
echo.

C:\Users\Administrator\AppData\Local\Python\bin\python.exe main.py

if errorlevel 1 (
    echo.
    echo ❌ 运行失败
    echo 请查看日志文件: logs\app.log
) else (
    echo.
    echo ✅ 运行完成！
    echo.
    echo 输出文件：
    echo   - data\raw_data.json
    echo   - data\structured_report.json
    echo   - output\*.html
    echo   - output\*.pdf
    echo   - logs\app.log
)

echo.
echo ============================================================
pause
