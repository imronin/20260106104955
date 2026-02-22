@echo off
chcp 65001 >nul
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo ========================================
echo 全球职业教育动态自动报告生成系统
echo 方案1 - 快速生成版（不含图表）
echo ========================================
echo.

echo 当前工作目录: %CD%
echo.

echo [步骤1] 检查文件...
if exist data\raw_data.json (
    echo [OK] data\raw_data.json 存在
) else (
    echo [ERROR] data\raw_data.json 不存在
    pause
    exit /b 1
)

if exist data\structured_report.json (
    echo [OK] data\structured_report.json 存在
) else (
    echo [WARNING] data\structured_report.json 不存在，将重新生成
)

echo.

echo [步骤2] 运行数据处理和PDF生成...
echo.

echo import sys, json, logging > temp_run.py
echo from pathlib import Path >> temp_run.py
echo sys.path.insert(0, str(Path.cwd())) >> temp_run.py
echo from utils.config_loader import load_config >> temp_run.py
echo from utils.logger import setup_logger >> temp_run.py
echo from simple_processor import SimpleProcessor >> temp_run.py
echo from simple_pdf_generator import SimplePDFGenerator >> temp_run.py
echo. >> temp_run.py
echo print("=" * 60) >> temp_run.py
echo print("全球职业教育动态自动报告生成系统") >> temp_run.py
echo print("=" * 60) >> temp_run.py
echo. >> temp_run.py
echo config = load_config("config/settings.yaml") >> temp_run.py
echo logger = setup_logger("final_report") >> temp_run.py
echo. >> temp_run.py
echo with open("data/raw_data.json", 'r', encoding='utf-8') as f: >> temp_run.py
echo     raw_data = json.load(f) >> temp_run.py
echo. >> temp_run.py
echo print(f"[数据处理] 原始数据: {len(raw_data.get('articles', []))} 篇文章") >> temp_run.py
echo. >> temp_run.py
echo processor = SimpleProcessor(config, logger) >> temp_run.py
echo processed_data = processor.process(raw_data) >> temp_run.py
echo. >> temp_run.py
echo with open("data/structured_report.json", 'w', encoding='utf-8') as f: >> temp_run.py
echo     json.dump(processed_data, f, ensure_ascii=False, indent=2) >> temp_run.py
echo. >> temp_run.py
echo print(f"[PDF生成] 开始生成PDF...") >> temp_run.py
echo generator = SimplePDFGenerator(config, logger) >> temp_run.py
echo pdf_path = generator.generate(processed_data) >> temp_run.py
echo. >> temp_run.py
echo print("=" * 60) >> temp_run.py
echo print("✓ 报告生成完成！") >> temp_run.py
echo print(f"PDF路径: {pdf_path}") >> temp_run.py
echo print("=" * 60) >> temp_run.py

python temp_run.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo ✓ 成功！报告已生成
    echo ========================================
    echo.
    echo 输出文件:
    echo   - data/structured_report.json (结构化数据)
    echo   - output/报告_*.pdf (PDF报告)
    echo.
    echo 报告包含:
    echo   ✓ 封面和目录
    echo   ✓ 执行摘要（关键数据、政策动态、案例亮点、国际趋势）
    echo   ✓ 数据概览
    echo   ✓ 六大栏目的详细内容
    echo   ✓ 好文导读（深度分析 + 决策建议）
    echo   ✓ 参考文献
    echo.
    echo 报告已准备就绪，可供校领导审阅！
    echo.
) else (
    echo.
    echo ========================================
    echo ✗ 失败，错误代码: %errorlevel%
    echo ========================================
)

if exist temp_run.py del temp_run.py

pause
