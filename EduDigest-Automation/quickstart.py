"""
快速启动脚本
帮助用户快速配置和运行系统
"""
import os
import sys
from pathlib import Path


def check_dependencies():
    """检查依赖是否安装"""
    print("检查系统依赖...")
    
    required_packages = [
        'scrapy', 'playwright', 'beautifulsoup4', 'lxml',
        'langchain', 'openai', 'pydantic',
        'weasyprint', 'jinja2', 'pandas', 'requests',
        'pyyaml', 'python-dotenv', 'apscheduler'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (未安装)")
            missing.append(package)
    
    if missing:
        print("\n缺少以下依赖包，请运行:")
        print(f"pip install {' '.join(missing)}")
        return False
    
    print("\n所有依赖已安装！")
    return True


def check_config():
    """检查配置文件"""
    print("\n检查配置文件...")
    
    config_files = [
        'config/settings.yaml',
        'config/prompts.yaml',
        '.env'
    ]
    
    all_exist = True
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"  ✓ {config_file}")
        else:
            print(f"  ✗ {config_file} (不存在)")
            all_exist = False
    
    if all_exist:
        print("\n所有配置文件已就绪！")
    else:
        print("\n缺少配置文件，请检查项目结构")
    
    return all_exist


def check_api_key():
    """检查 API Key 是否配置"""
    print("\n检查 GLM API Key...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GLM_API_KEY')
    
    if api_key and api_key.strip():
        print(f"  ✓ API Key 已配置 (长度: {len(api_key)})")
        return True
    else:
        print("  ✗ API Key 未配置")
        print("\n请在 .env 文件中设置 GLM_API_KEY")
        return False


def create_directories():
    """创建必要的目录"""
    print("\n创建必要的目录...")
    
    directories = [
        'data',
        'output',
        'logs',
        'cache',
        'generators/fonts'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {directory}/")
    
    print("\n目录创建完成！")


def main():
    """主函数"""
    print("=" * 60)
    print("EduDigest-Automation 快速启动检查")
    print("=" * 60)
    
    # 检查依赖
    deps_ok = check_dependencies()
    
    # 检查配置
    config_ok = check_config()
    
    # 检查 API Key
    api_key_ok = check_api_key()
    
    # 创建目录
    create_directories()
    
    # 总结
    print("\n" + "=" * 60)
    print("检查结果汇总:")
    print("=" * 60)
    print(f"依赖包: {'✓ 通过' if deps_ok else '✗ 失败'}")
    print(f"配置文件: {'✓ 通过' if config_ok else '✗ 失败'}")
    print(f"API Key: {'✓ 通过' if api_key_ok else '✗ 失败'}")
    print("=" * 60)
    
    if deps_ok and config_ok and api_key_ok:
        print("\n✓ 系统已就绪！可以运行以下命令:")
        print("  python main.py                    # 运行完整流程")
        print("  python main.py --step crawler    # 仅运行爬虫")
        print("  python main.py --step processor  # 仅运行处理器")
        print("  python main.py --step generator  # 仅运行生成器")
        return 0
    else:
        print("\n✗ 系统未就绪，请根据上述提示修复问题")
        return 1


if __name__ == '__main__':
    sys.exit(main())
