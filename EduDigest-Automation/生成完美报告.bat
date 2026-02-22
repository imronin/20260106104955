@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

echo ========================================
echo 全球职业教育动态自动报告生成系统
echo 完美版 v2.3.0
echo ========================================
echo.

echo 切换到脚本目录...
cd /d "%~dp0"
echo 当前目录: %CD%
echo.

echo 检查文件...
if exist perfect_run.py (
    echo [OK] perfect_run.py 存在
    echo.
    echo 开始生成完美报告...
    echo.
    python perfect_run.py
) else (
    echo [ERROR] perfect_run.py 不存在
    echo.
    dir /b *.py | findstr perfect_run
    pause
    exit /b 1
)

pause
