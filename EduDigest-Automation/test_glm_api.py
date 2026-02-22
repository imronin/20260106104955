#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GLM API 连接测试脚本
测试 API Key 是否有效，网络连接是否正常
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def load_env():
    """加载环境变量"""
    env_file = project_root / '.env'
    env_vars = {}

    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()

    return env_vars


def test_glm_api():
    """测试 GLM API 连接"""
    print("=" * 70)
    print("GLM API 连接测试")
    print("=" * 70)
    print()

    # 加载环境变量
    print("[1/4] 加载配置...")
    env_vars = load_env()

    api_key = env_vars.get('GLM_API_KEY', '')
    base_url = env_vars.get('GLM_BASE_URL', 'https://open.bigmodel.cn/api/paas/v4')

    if not api_key:
        print("❌ 错误：未找到 GLM_API_KEY 配置")
        print()
        print("请检查 .env 文件，确保配置了 GLM_API_KEY")
        return False

    print(f"✅ API Key: {api_key[:20]}...{api_key[-10:]}")
    print(f"✅ Base URL: {base_url}")
    print()

    # 测试 requests 导入
    print("[2/4] 检查依赖包...")
    try:
        import requests
        print("✅ requests 已安装")
    except ImportError:
        print("❌ requests 未安装")
        print()
        print("请运行: pip install requests")
        return False
    print()

    # 构建 API 请求
    print("[3/4] 发送测试请求...")
    url = f"{base_url}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "glm-4",
        "messages": [
            {
                "role": "user",
                "content": "你好，请回复'API连接成功'"
            }
        ],
        "max_tokens": 100
    }

    try:
        print(f"   请求 URL: {url}")
        print(f"   模型: glm-4")
        print(f"   消息: 你好，请回复'API连接成功'")
        print()

        response = requests.post(url, headers=headers, json=payload, timeout=30)

        print(f"   状态码: {response.status_code}")
        print()

        # 检查响应
        if response.status_code == 200:
            print("[4/4] 解析响应...")
            result = response.json()

            # 提取回复
            if 'choices' in result and len(result['choices']) > 0:
                reply = result['choices'][0]['message']['content']
                print(f"✅ 模型回复: {reply}")
                print()

                # 显示详细信息
                print("响应详情:")
                print(f"  - 模型: {result.get('model', 'N/A')}")
                print(f"  - usage: {result.get('usage', {})}")
                print()

                print("=" * 70)
                print("✅ GLM API 连接测试成功！")
                print("=" * 70)
                return True
            else:
                print("❌ 响应格式异常")
                print(f"响应内容: {result}")
                return False

        elif response.status_code == 401:
            print("❌ 认证失败")
            print("原因：API Key 无效或已过期")
            print()
            print("请检查：")
            print("  1. .env 文件中的 GLM_API_KEY 是否正确")
            print("  2. API Key 是否有效且未过期")
            return False

        elif response.status_code == 429:
            print("❌ 请求过于频繁")
            print("原因：超出了 API 调用频率限制")
            print()
            print("建议：")
            print("  1. 稍后再试")
            print("  2. 检查您的 API 配额")
            return False

        elif response.status_code == 500:
            print("❌ 服务器错误")
            print("原因：GLM API 服务器内部错误")
            print()
            print("建议：稍后再试")
            return False

        else:
            print("❌ 请求失败")
            print(f"状态码: {response.status_code}")
            print()
            print("错误信息:")
            try:
                error_info = response.json()
                print(f"  {error_info}")
            except:
                print(f"  {response.text[:200]}")
            return False

    except requests.exceptions.Timeout:
        print("❌ 请求超时")
        print("原因：网络连接超时")
        print()
        print("建议：")
        print("  1. 检查网络连接")
        print("  2. 检查是否需要配置代理")
        print("  3. 稍后再试")
        return False

    except requests.exceptions.ConnectionError:
        print("❌ 连接错误")
        print("原因：无法连接到 GLM API 服务器")
        print()
        print("建议：")
        print("  1. 检查网络连接")
        print("  2. 检查是否需要配置代理（.env 文件中的 HTTP_PROXY/HTTPS_PROXY）")
        print("  3. 检查防火墙设置")
        return False

    except Exception as e:
        print("❌ 发生未知错误")
        print(f"错误信息: {type(e).__name__}: {e}")
        return False


def main():
    """主函数"""
    try:
        success = test_glm_api()
        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
