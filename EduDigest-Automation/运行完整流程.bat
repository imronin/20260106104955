@echo off
chcp 65001 >nul
echo ========================================
echo 全球职业教育动态自动报告生成系统
echo 完整运行 - 近三个月数据
echo ========================================
echo.

echo 时间范围: 2025-10-10 至 2026-01-10
echo.

cd /d "%~dp0"
echo 当前目录: %CD%
echo.

echo [步骤1/5] 检查环境...
python -c "import yaml, json, logging; from pathlib import Path" 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] 缺少必要依赖包
    echo 请运行: pip install -r requirements_simple.txt
    pause
    exit /b 1
)
echo [OK] 环境检查通过
echo.

echo [步骤2/5] 开始爬取数据...
python simple_main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 数据爬取失败
    pause
    exit /b 1
)

echo.
echo [步骤3/5] 处理数据并生成PDF...
python generate_final_report.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] PDF生成失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✓ 所有任务完成！
echo ========================================
echo.
echo 报告已生成，位于 output/ 目录
echo.

echo 按任意键打开报告...
pause >nul

cd output
for %%f in (报告_*.pdf) do set LATEST=%%f
start "" "%LATEST%"

echo.
echo 最新报告: %LATEST%
echo.
pause
