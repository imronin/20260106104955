@echo off
chcp 65001 >nul
echo ============================================================
echo EduDigest-Automation 智能处理运行脚本
echo ============================================================
echo.
echo [步骤 1/4] 进入项目目录
cd /d c:\Users\Administrator\CodeBuddy\20260106104955\EduDigest-Automation
if errorlevel 1 (
    echo 错误：无法进入项目目录
    pause
    exit /b 1
)
echo ✓ 已进入项目目录
echo.

echo [步骤 2/4] 数据抓取
echo ============================================================
python simple_crawler.py
if errorlevel 1 (
    echo 错误：数据抓取失败
    pause
    exit /b 1
)
echo ✓ 数据抓取完成
echo.

echo [步骤 3/4] 智能处理
echo ============================================================
python smart_processor.py
if errorlevel 1 (
    echo 错误：智能处理失败
    pause
    exit /b 1
)
echo ✓ 智能处理完成
echo.

echo [步骤 4/4] 生成 PDF 报告
echo ============================================================
python generate_intelligent_pdf.py
if errorlevel 1 (
    echo 错误：PDF 生成失败
    pause
    exit /b 1
)
echo ✓ PDF 报告生成完成
echo.

echo ============================================================
echo 所有步骤已完成！
echo ============================================================
echo.
echo 输出文件：
echo   - data/raw_data.json
echo   - data/structured_report_intelligent.json
echo   - output/报告_*.pdf
echo.
pause
