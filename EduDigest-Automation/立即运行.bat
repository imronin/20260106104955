@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo 开始运行完整流程...
echo 时间范围: 2025-10-10 至 2026-01-10（近三个月）
echo.

python 最终运行.py

pause
