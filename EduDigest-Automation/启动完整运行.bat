@echo off
chcp 65001 >nul
cd /d "c:\Users\Administrator\CodeBuddy\20260106104955\EduDigest-Automation"

echo 开始运行完整流程...
echo 时间范围: 2025-10-10 至 2026-01-10（近三个月）
echo.

python 简单运行.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo ✓ 成功完成！
    echo ========================================
    echo.
    cd output
    for %%f in (报告_*.pdf) do set LATEST=%%f
    echo 最新报告: %LATEST%
    start "" "%LATEST%"
    echo.
    echo PDF报告已打开！
) else (
    echo.
    echo ========================================
    echo ✗ 运行失败，错误代码: %errorlevel%
    echo ========================================
)

echo.
pause
