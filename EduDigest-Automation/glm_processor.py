"""
GLM智能处理器
使用GLM-4.7 API进行数据分析和内容提炼
"""
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.config_loader import ConfigLoader
from utils.logger import Logger
from processors.glm_client import GLMClient


class GLMIntelligentProcessor:
    """GLM智能处理器"""

    def __init__(self):
        """初始化"""
        print("=" * 70)
        print("GLM-4.7 智能内容处理系统")
        print("=" * 70)
        print()

        # 加载配置
        self.config_loader = ConfigLoader("config")
        self.config = self.config_loader.load_settings()

        # 设置日志
        self.logger = Logger("glm_processor")
        self.logger.setup_file_handler("logs/glm_processor.log")

        # 初始化GLM客户端
        api_key = os.getenv("GLM_API_KEY", self.config.get('ai', {}).get('api_key', ''))
        base_url = os.getenv("GLM_BASE_URL", self.config.get('ai', {}).get('base_url', ''))
        model = self.config.get('ai', {}).get('model', 'glm-4')
        temperature = self.config.get('ai', {}).get('temperature', 0.3)
        max_tokens = self.config.get('ai', {}).get('max_tokens', 2000)
        timeout = self.config.get('ai', {}).get('timeout', 60)

        print(f"初始化GLM客户端...")
        print(f"  模型: {model}")
        print(f"  温度: {temperature}")
        print(f"  最大Token: {max_tokens}")
        print(f"  超时: {timeout}秒")
        print()

        self.glm_client = GLMClient(
            api_key=api_key,
            base_url=base_url,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout
        )

        if not api_key:
            print("警告: 未找到GLM API Key！请检查.env文件")
            print()

        # 创建必要的目录
        Path("data").mkdir(exist_ok=True)
        Path("output").mkdir(exist_ok=True)
        Path("logs").mkdir(exist_ok=True)

    def load_raw_data(self, input_file="data/raw_data.json"):
        """加载原始数据"""
        print(f"[步骤1] 加载原始数据: {input_file}")
        print("-" * 70)

        if not os.path.exists(input_file):
            print(f"错误: 文件不存在: {input_file}")
            return None

        with open(input_file, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)

        articles = raw_data.get('articles', [])
        print(f"成功加载 {len(articles)} 篇文章")
        print()

        return raw_data

    def process_articles(self, raw_data):
        """使用GLM处理所有文章"""
        print("[步骤2] 使用GLM-4.7进行智能分析")
        print("-" * 70)

        articles = raw_data.get('articles', [])
        processed_articles = []

        # 获取报告配置
        categories = self.config.get('report', {}).get('categories', [])

        for i, article in enumerate(articles, 1):
            print(f"\n处理文章 {i}/{len(articles)}: {article.get('title', '未命名')[:50]}...")
            print("-" * 70)

            try:
                # 1. 翻译英文内容
                title = article.get('title', '')
                content = article.get('content', '')
                source = article.get('source', '')
                publish_date = article.get('publish_date', '')

                # 检测是否为英文内容
                is_english = self._is_english(content)

                if is_english:
                    print(f"  [翻译] 检测到英文内容，进行翻译...")
                    title = self.glm_client.translate(title, target_lang="zh")
                    content = self.glm_client.translate(content, target_lang="zh")
                    print(f"  [翻译] 翻译完成")

                # 2. 生成深度摘要（300-500字）
                print(f"  [摘要] 生成深度摘要...")
                summary = self.glm_client.summarize(title, content, language="zh")
                print(f"  [摘要] 摘要长度: {len(summary)} 字")

                # 3. 智能分类
                print(f"  [分类] 进行智能分类...")
                category = self.glm_client.classify(title, summary, source, publish_date)

                # 验证分类
                if category not in categories:
                    print(f"  [分类] 警告: 分类 '{category}' 不在预定义列表中")
                    category = "研究与媒体观察"

                print(f"  [分类] 分类结果: {category}")

                # 4. 提取关键信息
                print(f"  [分析] 提取关键信息...")
                key_info = self.glm_client.extract_key_info(content)

                # 构建处理后的文章数据
                processed_article = {
                    'title': title,
                    'summary': summary,
                    'content': content,
                    'publish_date': publish_date,
                    'source': source,
                    'url': article.get('url', ''),
                    'category': category,
                    'key_info': key_info
                }

                processed_articles.append(processed_article)

                print(f"  [完成] 文章处理完成")

            except Exception as e:
                print(f"  [错误] 处理失败: {e}")
                self.logger.error(f"处理文章失败: {article.get('title', '')}, 错误: {e}", exc_info=True)
                continue

        print()
        print(f"处理完成！成功处理 {len(processed_articles)} 篇文章")
        print()

        return processed_articles

    def classify_and_organize(self, processed_articles):
        """分类和组织文章"""
        print("[步骤3] 分类和整理报告")
        print("-" * 70)

        # 初始化分类
        categories = {
            "最新政策速递": [],
            "产教融合实践案例": [],
            "研究与媒体观察": [],
            "研究与趋势分析": [],
            "国外典型案例与经验": [],
            "国外职业教育动态": []
        }

        # 统计
        category_stats = {}

        # 将文章分类到对应的类别
        for article in processed_articles:
            category = article.get('category', '研究与媒体观察')

            if category not in categories:
                category = '研究与媒体观察'

            categories[category].append(article)

        # 统计每个分类的文章数量
        print("\n分类统计:")
        print("-" * 70)
        for cat, items in categories.items():
            count = len(items)
            category_stats[cat] = count
            print(f"  {cat}: {count} 篇")

        # 找出每个分类的推荐文章
        recommended = []
        for cat, items in categories.items():
            if items:
                # 选择每类的第一篇文章作为推荐
                recommended.append(items[0])

        print()
        print(f"推荐文章: {len(recommended)} 篇")
        print()

        return categories, recommended

    def generate_report_data(self, categories, recommended):
        """生成报告数据"""
        print("[步骤4] 生成结构化报告数据")
        print("-" * 70)

        # 构建报告数据
        report_data = {
            "report_info": {
                "title": "全球职业教育动态",
                "issue": 1,
                "publish_date": datetime.now().strftime('%Y年%m月'),
                "generated_at": datetime.now().isoformat(),
                "ai_processed": True,
                "ai_model": "GLM-4.7"
            },
            "categories": {},
            "recommended_reading": []
        }

        # 添加分类数据
        for cat, items in categories.items():
            category_items = []
            for idx, item in enumerate(items, 1):
                article_data = {
                    "title": item.get('title', ''),
                    "summary": item.get('summary', ''),
                    "content": item.get('content', ''),
                    "publish_date": item.get('publish_date', ''),
                    "source": item.get('source', ''),
                    "url": item.get('url', ''),
                    "reference_index": idx
                }
                category_items.append(article_data)

            report_data["categories"][cat] = category_items

        # 添加推荐文章
        for item in recommended:
            rec_item = {
                "title": item.get('title', ''),
                "summary": item.get('summary', ''),
                "content": item.get('content', ''),
                "publish_date": item.get('publish_date', ''),
                "source": item.get('source', ''),
                "url": item.get('url', ''),
                "category": item.get('category', ''),
                "recommend_reason": "GLM-4.7智能推荐"
            }
            report_data["recommended_reading"].append(rec_item)

        print(f"报告数据生成完成")
        print(f"  - 分类数量: {len(categories)}")
        print(f"  - 总文章数: {sum(len(items) for items in categories.values())}")
        print(f"  - 推荐文章: {len(recommended)}")
        print()

        return report_data

    def save_processed_data(self, data, output_file="data/structured_report_with_glm.json"):
        """保存处理后的数据"""
        print(f"[步骤5] 保存处理后的数据")
        print("-" * 70)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        file_size = os.path.getsize(output_file) / 1024
        print(f"数据已保存到: {output_file}")
        print(f"文件大小: {file_size:.2f} KB")
        print()

    def run(self):
        """运行完整的GLM处理流程"""
        try:
            # 步骤1: 加载原始数据
            raw_data = self.load_raw_data()
            if not raw_data:
                print("错误: 无法加载原始数据")
                return False

            # 步骤2: 使用GLM处理文章
            processed_articles = self.process_articles(raw_data)

            if not processed_articles:
                print("错误: 没有成功处理的文章")
                return False

            # 步骤3: 分类和组织
            categories, recommended = self.classify_and_organize(processed_articles)

            # 步骤4: 生成报告数据
            report_data = self.generate_report_data(categories, recommended)

            # 步骤5: 保存数据
            self.save_processed_data(report_data)

            print("=" * 70)
            print("GLM智能处理完成！")
            print("=" * 70)
            print()
            print(f"[输出文件] data/structured_report_with_glm.json")
            print(f"[日志文件] logs/glm_processor.log")
            print()

            return True

        except Exception as e:
            print(f"\n错误: 处理失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    def _is_english(text):
        """检测文本是否为英文"""
        if not text:
            return False

        # 统计英文字符和中文字符的比例
        english_chars = sum(1 for c in text if c.isalpha() and ord(c) < 128)
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')

        total = english_chars + chinese_chars
        if total == 0:
            return False

        english_ratio = english_chars / total

        # 如果英文字符占比超过50%，认为是英文
        return english_ratio > 0.5


def main():
    """主函数"""
    try:
        processor = GLMIntelligentProcessor()
        success = processor.run()

        if success:
            print("✓ 处理成功完成！")
            print()
            print("下一步:")
            print("  1. 查看 data/structured_report_with_glm.json 了解处理结果")
            print("  2. 运行 PDF 生成命令生成最终报告")
            sys.exit(0)
        else:
            print("✗ 处理失败")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
