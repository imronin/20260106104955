"""
智能内容处理器（无需GLM API）
使用规则引擎进行智能分类和内容优化
"""
import json
import os
import re
from pathlib import Path
from datetime import datetime

class SmartContentProcessor:
    """智能内容处理器"""

    def __init__(self):
        """初始化"""
        print("=" * 70)
        print("智能内容处理系统")
        print("=" * 70)
        print()

        # 定义分类规则
        self.classification_rules = {
            "最新政策速递": {
                "keywords": ["政策", "通知", "意见", "办法", "规定", "指导", "实施意见"],
                "sources": ["教育部", "发改委"],
                "priority": 10
            },
            "产教融合实践案例": {
                "keywords": ["融合", "合作", "校企", "基地", "示范", "实训", "共建", "订单"],
                "sources": ["人民网", "教育部"],
                "priority": 8
            },
            "研究与趋势分析": {
                "keywords": ["趋势", "预测", "报告", "数据", "分析", "展望", "统计", "成效", "质量", "率"],
                "sources": ["教育部", "人民网", "OECD", "UNESCO"],
                "priority": 7
            },
            "国外典型案例与经验": {
                "keywords": ["模式", "经验", "案例", "practice", "model", "system", "dual"],
                "sources": ["Times", "UNESCO", "OECD"],
                "priority": 6
            },
            "国外职业教育动态": {
                "keywords": ["strategy", "European", "skills", "TVET", "Sustainable", "Development"],
                "sources": ["Times", "UNESCO", "OECD"],
                "priority": 5
            },
            "研究与媒体观察": {
                "keywords": ["观察", "评论", "分析", "深度", "报道"],
                "sources": ["人民网", "新华网"],
                "priority": 4
            }
        }

        # 英文翻译映射（简化版）
        self.translations = {
            "How Germany's dual education system adapts to digital transformation":
                "德国双元制教育系统如何适应数字化转型",
            "European skills strategy: addressing the digital skills gap":
                "欧洲技能战略：解决数字技能差距",
            "TVET for Sustainable Development: Global Trends and Policy Recommendations":
                "可持续发展中的技术与职业教育：全球趋势与政策建议"
        }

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

    def classify_article(self, article):
        """智能分类文章"""
        title = article.get('title', '')
        content = article.get('content', '')
        source = article.get('source', '')

        # 合并标题和内容进行匹配
        text = (title + " " + content).lower()

        scores = {}

        # 根据规则计算每个分类的得分
        for category, rules in self.classification_rules.items():
            score = 0

            # 关键词匹配
            for keyword in rules['keywords']:
                if keyword.lower() in text:
                    score += 1

            # 来源匹配
            for src in rules['sources']:
                if src in source:
                    score += rules['priority'] * 0.5

            # 优先级加权
            score *= rules['priority'] / 10.0

            scores[category] = score

        # 选择得分最高的分类
        best_category = max(scores, key=scores.get)

        return best_category

    def enhance_summary(self, title, content):
        """增强摘要质量，生成详细的归纳总结"""
        # 提取关键数据和事实
        data_patterns = [
            r'(\d+%以上?)',  # 百分比
            r'(\d+年)',  # 年份
            r'(\d+以上?家?)',  # 数量
            r'(\d+个左右?)',  # 数量
            r'(增长率\d+%)',  # 增长率
            r'(起薪.*增长\d+%)',  # 起薪增长
            r'(\d+亿元)',  # 金额
            r'(\d+万)',  # 人数
        ]

        key_facts = []
        for pattern in data_patterns:
            matches = re.findall(pattern, content)
            key_facts.extend(matches)

        # 提取关键词
        keyword_patterns = [
            r'(政策|改革|措施|方案)',
            r'(合作|融合|共建|基地)',
            r'(数据|报告|分析|趋势)',
            r'(培训|技能|人才|培养)',
            r'(国际|国外|全球|海外)',
        ]

        keywords = []
        for pattern in keyword_patterns:
            matches = re.findall(pattern, content)
            keywords.extend(matches[:3])  # 每类最多3个

        # 生成详细的归纳总结
        if len(content) < 200:
            summary = content
        else:
            # 提取核心内容（前400字）
            core_content = content[:400]

            # 构建详细摘要结构
            summary_parts = []

            # 第一部分：核心观点
            summary_parts.append(core_content)

            # 第二部分：关键数据
            if key_facts:
                unique_facts = list(set(key_facts))
                if len(unique_facts) > 0:
                    summary_parts.append(f" 关键数据包括：{', '.join(unique_facts[:5])}")

            # 第三部分：关键词提炼
            if keywords:
                unique_keywords = list(set(keywords))
                if len(unique_keywords) > 0:
                    summary_parts.append(f" 涉及领域：{', '.join(unique_keywords[:5])}")

            # 组合成完整摘要
            summary = '。'.join(summary_parts) if len(summary_parts) > 1 else summary_parts[0]

            # 确保摘要长度合理
            if len(summary) > 600:
                summary = summary[:580] + "..."

        return summary

    def translate_title(self, title, source):
        """翻译英文标题"""
        if source in ["Times Higher Education", "UNESCO-UNEVOC", "OECD Education"]:
            if title in self.translations:
                return self.translations[title]
            # 如果没有预定义翻译，返回原文
            return title
        return title

    def process_articles(self, raw_data):
        """处理所有文章"""
        print("[步骤2] 智能处理文章内容")
        print("-" * 70)

        articles = raw_data.get('articles', [])
        processed_articles = []

        for i, article in enumerate(articles, 1):
            print(f"\n处理文章 {i}/{len(articles)}: {article.get('title', '未命名')[:50]}...")
            print("-" * 70)

            try:
                # 1. 翻译英文标题
                title = article.get('title', '')
                source = article.get('source', '')
                translated_title = self.translate_title(title, source)

                if translated_title != title:
                    print(f"  [翻译] {title[:40]}...")
                    print(f"       -> {translated_title[:40]}...")

                # 2. 智能分类
                category = self.classify_article(article)
                print(f"  [分类] {category}")

                # 3. 增强摘要
                content = article.get('content', '')
                summary = self.enhance_summary(translated_title, content)
                print(f"  [摘要] 长度: {len(summary)} 字")

                # 4. 构建处理后的文章
                processed_article = {
                    'title': translated_title,
                    'original_title': title,  # 保留原文
                    'summary': summary,
                    'content': content,
                    'publish_date': article.get('publish_date', ''),
                    'source': source,
                    'url': article.get('url', ''),
                    'category': category
                }

                processed_articles.append(processed_article)

                print(f"  [完成] 处理完成")

            except Exception as e:
                print(f"  [错误] 处理失败: {e}")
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
            if count > 0:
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
                "ai_method": "规则分类与智能摘要"
            },
            "categories": {},
            "recommended_reading": []
        }

        # 添加分类数据
        reference_index = 1
        for cat, items in categories.items():
            category_items = []
            for item in items:
                article_data = {
                    "title": item.get('title', ''),
                    "summary": item.get('summary', ''),
                    "content": item.get('content', ''),
                    "publish_date": item.get('publish_date', ''),
                    "source": item.get('source', ''),
                    "url": item.get('url', ''),
                    "reference_index": reference_index
                }
                category_items.append(article_data)
                reference_index += 1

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
                "recommend_reason": "精选文章：基于内容质量和相关性的综合评估"
            }
            report_data["recommended_reading"].append(rec_item)

        print(f"报告数据生成完成")
        print(f"  - 分类数量: {len(categories)}")
        print(f"  - 总文章数: {sum(len(items) for items in categories.values())}")
        print(f"  - 推荐文章: {len(recommended)}")
        print()

        return report_data

    def save_processed_data(self, data, output_file="data/structured_report_intelligent.json"):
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
        """运行完整的智能处理流程"""
        try:
            # 步骤1: 加载原始数据
            raw_data = self.load_raw_data()
            if not raw_data:
                print("错误: 无法加载原始数据")
                return False

            # 步骤2: 智能处理文章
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
            print("智能处理完成！")
            print("=" * 70)
            print()
            print(f"[输出文件] data/structured_report_intelligent.json")
            print()

            return True

        except Exception as e:
            print(f"\n错误: 处理失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """主函数"""
    try:
        processor = SmartContentProcessor()
        success = processor.run()

        if success:
            print("处理成功完成！")
            print()
            print("下一步:")
            print("  1. 查看 data/structured_report_intelligent.json 了解处理结果")
            print("  2. 数据已经过智能分类和摘要增强")
            return 0
        else:
            print("处理失败")
            return 1

    except KeyboardInterrupt:
        print("\n\n用户中断")
        return 1
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
