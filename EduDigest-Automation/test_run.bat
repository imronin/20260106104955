@echo off
chcp 65001 >nul
echo ============================================================
echo EduDigest-Automation 测试运行
echo ============================================================
echo.

cd /d c:\Users\Administrator\CodeBuddy\20260106104955\EduDigest-Automation

echo 使用完整版 Python...
C:\Users\Administrator\AppData\Local\Python\bin\python.exe simple_main.py

echo.
echo ============================================================
echo 运行完成
echo ============================================================
pause
