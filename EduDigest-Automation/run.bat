@echo off
chcp 65001 >nul
echo ============================================================
echo EduDigest-Automation 快速启动脚本
echo ============================================================
echo.

cd c:\Users\Administrator\CodeBuddy\20260106104955\EduDigest-Automation

echo [检查] Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装或未添加到 PATH
    echo.
    echo 请先安装 Python:
    echo 1. 访问 https://www.python.org/downloads/
    echo 2. 下载并安装 Python 3.10 或 3.11
    echo 3. ⚠️ 安装时必须勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

python --version
echo ✅ Python 已安装
echo.

echo [检查] 依赖包...
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo ❌ 缺少依赖包
    echo.
    echo 正在安装依赖包...
    pip install -r requirements_simple.txt
    if errorlevel 1 (
        echo ❌ 依赖包安装失败
        echo 请手动运行: pip install -r requirements_simple.txt
        pause
        exit /b 1
    )
)

echo ✅ 依赖包已安装
echo.

echo [启动] 项目...
echo ============================================================
echo.

python simple_main.py

if errorlevel 1 (
    echo.
    echo ❌ 运行失败
    echo 请查看日志文件: logs\simple_app.log
) else (
    echo.
    echo ✅ 运行完成！
    echo.
    echo 输出文件：
    echo   - data\raw_data.json
    echo   - data\structured_report.json
    echo   - output\报告_*.pdf
    echo   - logs\simple_app.log
)

echo.
echo ============================================================
pause
