"""
使用智能处理后的数据生成PDF报告
"""
import json
import sys
from pathlib import Path
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.config_loader import ConfigLoader
from utils.logger import Logger
from simple_pdf_generator import SimplePDFGenerator


class IntelligentPDFGenerator:
    """智能PDF报告生成器"""

    def __init__(self):
        """初始化"""
        print("=" * 70)
        print("智能PDF报告生成系统")
        print("=" * 70)
        print()

        # 加载配置
        self.config_loader = ConfigLoader("config")
        self.config = self.config_loader.load_settings()

        # 设置日志
        self.logger = Logger("intelligent_pdf")
        self.logger.setup_file_handler("logs/intelligent_pdf.log")

        # 创建必要的目录
        Path("output").mkdir(exist_ok=True)

    def load_intelligent_data(self, input_file="data/structured_report_intelligent.json"):
        """加载智能处理后的数据"""
        print(f"[步骤1] 加载智能处理数据: {input_file}")
        print("-" * 70)

        # 转换为Path对象
        input_path = Path(input_file)

        if not input_path.exists():
            print(f"错误: 文件不存在: {input_file}")
            print("请先运行 smart_processor.py 生成智能处理数据")
            return None

        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        report_info = data.get('report_info', {})
        categories = data.get('categories', {})
        recommended = data.get('recommended_reading', [])

        print(f"报告标题: {report_info.get('title', '未知')}")
        print(f"期号: {report_info.get('issue', '未知')}")
        print(f"发布日期: {report_info.get('publish_date', '未知')}")
        print(f"生成时间: {report_info.get('generated_at', '未知')}")
        print(f"处理方式: {report_info.get('ai_method', '未知')}")

        total_articles = sum(len(items) for items in categories.values())
        print(f"总文章数: {total_articles}")
        print(f"分类数量: {len(categories)}")
        print(f"推荐文章: {len(recommended)}")
        print()

        return data

    def generate_pdf(self, data):
        """生成PDF报告"""
        print("[步骤2] 生成PDF报告")
        print("-" * 70)

        # 创建PDF生成器
        pdf_gen = SimplePDFGenerator(self.config, self.logger)

        # 转换数据格式以适配PDF生成器
        report_data = self._convert_to_pdf_format(data)

        # 生成PDF
        output_path = pdf_gen.generate(report_data)

        print(f"PDF报告已生成: {output_path}")
        print()

        return output_path

    def _convert_to_pdf_format(self, intelligent_data):
        """将智能处理数据转换为PDF生成器所需的格式"""
        report_info = intelligent_data.get('report_info', {})
        categories = intelligent_data.get('categories', {})
        recommended = intelligent_data.get('recommended_reading', [])

        # 构建PDF格式数据
        pdf_data = {
            "report_info": {
                "title": report_info.get('title', '全球职业教育动态'),
                "issue": report_info.get('issue', 1),
                "publish_date": report_info.get('publish_date', ''),
                "generated_at": report_info.get('generated_at', '')
            },
            "categories": {},
            "recommended_reading": []
        }

        # 转换分类数据
        for category, items in categories.items():
            if items:  # 只添加非空分类
                pdf_data["categories"][category] = []

                for item in items:
                    article_data = {
                        "title": item.get('title', ''),
                        "summary": item.get('summary', ''),
                        "content": item.get('content', ''),
                        "publish_date": item.get('publish_date', ''),
                        "source": item.get('source', ''),
                        "url": item.get('url', ''),
                        "reference_index": item.get('reference_index', 0)
                    }
                    pdf_data["categories"][category].append(article_data)

        # 转换推荐文章
        for item in recommended:
            rec_data = {
                "title": item.get('title', ''),
                "summary": item.get('summary', ''),
                "content": item.get('content', ''),
                "publish_date": item.get('publish_date', ''),
                "source": item.get('source', ''),
                "url": item.get('url', ''),
                "category": item.get('category', ''),
                "recommend_reason": item.get('recommend_reason', '')
            }
            pdf_data["recommended_reading"].append(rec_data)

        return pdf_data

    def run(self):
        """运行完整的PDF生成流程"""
        try:
            # 步骤1: 加载智能处理数据
            data = self.load_intelligent_data()
            if not data:
                return False

            # 步骤2: 生成PDF
            pdf_path_str = self.generate_pdf(data)

            # 转换为Path对象
            pdf_path = Path(pdf_path_str)

            # 获取文件大小
            file_size = pdf_path.stat().st_size / 1024

            print("=" * 70)
            print("PDF报告生成完成！")
            print("=" * 70)
            print()
            print(f"[输出文件] {pdf_path}")
            print(f"[文件大小] {file_size:.2f} KB")
            print()

            return True

        except Exception as e:
            print(f"\n错误: PDF生成失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """主函数"""
    try:
        generator = IntelligentPDFGenerator()
        success = generator.run()

        if success:
            print("PDF生成成功！")
            print()
            print("报告已准备就绪，可以提供给校领导审阅。")
            return 0
        else:
            print("PDF生成失败")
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
