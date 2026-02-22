@echo off
chcp 65001 >nul
echo ========================================
echo 全球职业教育动态自动报告生成系统
echo 完整版 - 生成包含执行摘要和数据概览的报告
echo ========================================
echo.

echo 当前目录: %CD%
echo.

echo 检查文件是否存在...
if exist simple_main.py (
    echo [OK] simple_main.py 存在
) else (
    echo [ERROR] simple_main.py 不存在
    pause
    exit /b 1
)

if exist complete_run.py (
    echo [OK] complete_run.py 存在
) else (
    echo [ERROR] complete_run.py 不存在
    pause
    exit /b 1
)

if exist data\raw_data.json (
    echo [OK] data\raw_data.json 存在
) else (
    echo [WARNING] data\raw_data.json 不存在，将重新生成数据
)

if exist data\structured_report.json (
    echo [OK] data\structured_report.json 存在
) else (
    echo [WARNING] data\structured_report.json 不存在，将重新生成数据
)

echo.
echo 开始运行...
echo.

python complete_run.py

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
