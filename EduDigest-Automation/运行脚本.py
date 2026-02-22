import subprocess
import os

script_dir = r"c:\Users\Administrator\CodeBuddy\20260106104955\EduDigest-Automation"
script_path = os.path.join(script_dir, "full_run_final.py")

print(f"正在运行: {script_path}")
print(f"工作目录: {os.getcwd()}")

# 改变到脚本目录
os.chdir(script_dir)

# 运行脚本
result = subprocess.run(
    ["python", "full_run_final.py"],
    cwd=script_dir,
    capture_output=True,
    text=True,
    encoding='utf-8',
    errors='replace'
)

print("STDOUT:")
print(result.stdout)

if result.stderr:
    print("STDERR:")
    print(result.stderr)

print(f"\n返回代码: {result.returncode}")

if result.returncode == 0:
    print("\n✓ 程序执行成功！")
else:
    print(f"\n✗ 程序执行失败，返回码: {result.returncode}")

input("\n按回车键退出...")
