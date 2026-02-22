#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境检查脚本 - 检查运行环境是否满足要求
"""

import sys
import os
from pathlib import Path


def check_python_version():
    """检查 Python 版本"""
    print("=" * 60)
    print("1. Python 版本检查")
    print("=" * 60)
    version = sys.version
    print(f"当前 Python 版本: {version}")
    print(f"Python 可执行文件: {sys.executable}")

    # 检查是否为 Windows Store 版本
    if "WindowsApps" in sys.executable:
        print("\n❌ 问题：使用的是 Windows Store 版本的 Python")
        print("   这个版本不包含 pip，无法安装依赖包")
        return False
    else:
        print("\n✅ Python 版本正常")
        return True


def check_pip():
    """检查 pip 是否可用"""
    print("\n" + "=" * 60)
    print("2. pip 检查")
    print("=" * 60)

    try:
        import pip
        pip_version = pip.__version__
        print(f"✅ pip 已安装，版本: {pip_version}")
        return True
    except ImportError:
        print("❌ pip 未安装或不可用")
        return False


def check_dependencies():
    """检查依赖包"""
    print("\n" + "=" * 60)
    print("3. 依赖包检查")
    print("=" * 60)

    required_packages = {
        'requests': '网页请求',
        'yaml': '配置文件解析',
        'reportlab': 'PDF生成',
        'dateutil': '日期处理'
    }

    missing = []
    installed = []

    for package, desc in required_packages.items():
        try:
            __import__(package)
            print(f"✅ {package:<15} - 已安装 ({desc})")
            installed.append(package)
        except ImportError:
            print(f"❌ {package:<15} - 未安装 ({desc})")
            missing.append(package)

    print(f"\n已安装: {len(installed)}/{len(required_packages)}")
    print(f"缺失: {len(missing)}/{len(required_packages)}")

    return missing


def check_project_structure():
    """检查项目结构"""
    print("\n" + "=" * 60)
    print("4. 项目结构检查")
    print("=" * 60)

    required_files = [
        'config/settings.yaml',
        'simple_main.py',
        'simple_crawler.py',
        'simple_processor.py',
        'simple_pdf_generator.py',
        'utils/config_loader.py',
        'utils/logger.py',
        'utils/data_models.py',
        '.env'
    ]

    missing_files = []
    project_root = Path(__file__).parent

    for file in required_files:
        file_path = project_root / file
        if file_path.exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - 文件不存在")
            missing_files.append(file)

    if not missing_files:
        print("\n✅ 所有必需文件都存在")
    else:
        print(f"\n❌ 缺少 {len(missing_files)} 个文件")

    return missing_files


def check_env_config():
    """检查环境配置"""
    print("\n" + "=" * 60)
    print("5. 环境配置检查")
    print("=" * 60)

    env_file = Path(__file__).parent / '.env'

    if not env_file.exists():
        print("❌ .env 文件不存在")
        return False

    print("✅ .env 文件存在")

    # 读取配置
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()

    checks = []

    # 检查 API Key
    if 'GLM_API_KEY=' in content:
        key_line = [line for line in content.split('\n') if line.startswith('GLM_API_KEY=')]
        if key_line and key_line[0].split('=')[1]:
            print(f"✅ GLM_API_KEY 已配置: {key_line[0].split('=')[1][:20]}...")
            checks.append(True)
        else:
            print("❌ GLM_API_KEY 未配置")
            checks.append(False)
    else:
        print("❌ GLM_API_KEY 配置项缺失")
        checks.append(False)

    # 检查 Base URL
    if 'GLM_BASE_URL=' in content:
        print(f"✅ GLM_BASE_URL 已配置")
        checks.append(True)
    else:
        print("⚠️ GLM_BASE_URL 未配置（将使用默认值）")
        checks.append(True)

    return all(checks)


def check_directories():
    """检查必需的目录"""
    print("\n" + "=" * 60)
    print("6. 目录检查")
    print("=" * 60)

    required_dirs = ['data', 'output', 'logs', 'config', 'crawlers', 'processors', 'generators', 'utils']
    project_root = Path(__file__).parent

    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists():
            print(f"✅ {dir_name}/")
        else:
            try:
                dir_path.mkdir(exist_ok=True)
                print(f"✅ {dir_name}/ (已创建)")
            except Exception as e:
                print(f"❌ {dir_name}/ - 无法创建 ({e})")


def generate_install_command(missing_packages):
    """生成安装命令"""
    print("\n" + "=" * 60)
    print("📋 安装说明")
    print("=" * 60)

    if missing_packages:
        print("\n需要安装以下依赖包:")
        print("-" * 60)

        package_map = {
            'requests': 'requests',
            'yaml': 'pyyaml',
            'reportlab': 'reportlab',
            'dateutil': 'python-dateutil'
        }

        install_packages = [package_map.get(pkg, pkg) for pkg in missing_packages]
        install_command = f"pip install {' '.join(install_packages)}"

        print(f"安装命令:\n")
        print(f"    {install_command}")
        print()


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("EduDigest-Automation 环境检查")
    print("=" * 60)

    # 执行各项检查
    python_ok = check_python_version()
    pip_ok = check_pip()
    missing_packages = check_dependencies()
    missing_files = check_project_structure()
    env_ok = check_env_config()
    check_directories()

    # 生成总结
    print("\n" + "=" * 60)
    print("📊 检查总结")
    print("=" * 60)

    issues = []

    if not python_ok:
        issues.append("❌ Python 环境不正确 - 需要安装完整版 Python")

    if not pip_ok:
        issues.append("❌ pip 不可用 - 无法安装依赖包")

    if missing_packages:
        issues.append(f"❌ 缺少 {len(missing_packages)} 个依赖包")

    if missing_files:
        issues.append(f"❌ 缺少 {len(missing_files)} 个项目文件")

    if not env_ok:
        issues.append("❌ 环境配置不完整")

    if not issues:
        print("\n✅ 环境检查全部通过！可以运行项目。")
        print("\n运行命令:")
        print("    python simple_main.py")
    else:
        print("\n⚠️ 发现以下问题:")
        print("-" * 60)
        for issue in issues:
            print(f"  {issue}")

        # 生成安装命令
        if missing_packages:
            generate_install_command(missing_packages)

        # 给出解决方案
        print("\n" + "=" * 60)
        print("🔧 解决方案")
        print("=" * 60)

        if not python_ok:
            print("\n【首要问题】安装完整版 Python:")
            print("1. 访问: https://www.python.org/downloads/")
            print("2. 下载 Python 3.10 或 3.11")
            print("3. ⚠️ 安装时必须勾选 'Add Python to PATH'")
            print("4. 重新打开命令提示符")
            print("5. 运行: python --version 确认")

        if missing_packages:
            print("\n安装依赖包:")
            package_map = {
                'requests': 'requests',
                'yaml': 'pyyaml',
                'reportlab': 'reportlab',
                'dateutil': 'python-dateutil'
            }
            install_packages = [package_map.get(pkg, pkg) for pkg in missing_packages]
            print(f"pip install {' '.join(install_packages)}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
