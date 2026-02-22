@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

echo ========================================
echo 全球职业教育动态自动报告生成系统
echo 最终版
echo ========================================
echo.

echo 切换到脚本目录...
cd /d "%~dp0"
echo 当前目录: %CD%
echo.

echo 检查文件...
if exist generate_final_report.py (
    echo [OK] generate_final_report.py 存在
    echo.
    echo 开始运行...
    echo.
    python generate_final_report.py
) else (
    echo [ERROR] generate_final_report.py 不存在
    pause
    exit /b 1
)

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo 程序执行成功！
    echo ========================================
) else (
    echo.
    echo ========================================
    echo 程序执行失败，错误代码: %errorlevel%
    echo ========================================
)

echo.
pause
