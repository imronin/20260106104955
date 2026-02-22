"""
EduDigest-Automation 主程序入口
全球职业教育动态自动报告生成系统
"""
import sys
import argparse
from pathlib import Path

from utils import ConfigLoader, get_logger
from crawlers import CrawlerManager
from processors import ProcessorManager
from generators import GeneratorManager


class EduDigestApp:
    """EduDigest 应用主类"""
    
    def __init__(self, config_dir: str = "config"):
        """
        初始化应用
        
        Args:
            config_dir: 配置文件目录
        """
        self.logger = get_logger('EduDigest')
        
        # 加载配置
        self.config_loader = ConfigLoader(config_dir)
        self.config = self.config_loader.load_settings()
        
        # 初始化管理器
        self.crawler_manager = CrawlerManager(self.config_loader)
        self.processor_manager = ProcessorManager(self.config_loader)
        self.generator_manager = GeneratorManager(self.config_loader)
        
        self.logger.info("EduDigest-Automation 应用初始化完成")
    
    def run_full_pipeline(self):
        """运行完整流程"""
        self.logger.info("=" * 60)
        self.logger.info("开始执行完整报告生成流程")
        self.logger.info("=" * 60)
        
        try:
            # 第一步：数据抓取
            self.logger.info("\n[第一步] 数据抓取...")
            articles = self.crawler_manager.crawl_all()
            
            if not articles:
                self.logger.warning("未抓取到任何文章，流程终止")
                return
            
            # 第二步：内容处理
            self.logger.info("\n[第二步] 内容处理（摘要、分类、翻译）...")
            report_data = self.processor_manager.process_from_articles(articles)
            
            # 第三步：PDF 生成
            self.logger.info("\n[第三步] PDF 报告生成...")
            pdf_path = self.generator_manager.generate_report(report_data)
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info(f"报告生成成功！")
            self.logger.info(f"PDF 文件路径: {pdf_path}")
            self.logger.info(f"共处理 {len(articles)} 篇文章")
            self.logger.info(f"生成 {len(report_data.items)} 个报告条目")
            self.logger.info("=" * 60)
            
            return pdf_path
            
        except Exception as e:
            self.logger.error(f"流程执行失败: {e}", exc_info=True)
            raise
    
    def run_crawler_only(self):
        """仅运行爬虫"""
        self.logger.info("开始执行数据抓取...")
        
        try:
            articles = self.crawler_manager.crawl_all()
            self.logger.info(f"爬取完成，共获取 {len(articles)} 篇文章")
            return articles
        except Exception as e:
            self.logger.error(f"爬取失败: {e}", exc_info=True)
            raise
    
    def run_processor_only(self):
        """仅运行处理器"""
        self.logger.info("开始执行内容处理...")
        
        try:
            # 从原始数据处理
            storage_config = self.config.get('storage', {})
            raw_data_file = storage_config.get('raw_data_file', 'raw_data.json')
            
            report_data = self.processor_manager.process_from_raw_data(raw_data_file)
            self.logger.info(
                f"处理完成，生成 {len(report_data.items)} 个报告条目"
            )
            return report_data
        except Exception as e:
            self.logger.error(f"处理失败: {e}", exc_info=True)
            raise
    
    def run_generator_only(self):
        """仅运行生成器"""
        self.logger.info("开始执行 PDF 生成...")
        
        try:
            # 从结构化数据处理
            storage_config = self.config.get('storage', {})
            structured_data_file = storage_config.get(
                'structured_data_file', 
                'structured_report.json'
            )
            
            pdf_path = self.generator_manager.generate_from_file(
                structured_data_file
            )
            self.logger.info(f"PDF 生成成功: {pdf_path}")
            return pdf_path
        except Exception as e:
            self.logger.error(f"生成失败: {e}", exc_info=True)
            raise


def main():
    """主函数"""
    # 设置命令行参数
    parser = argparse.ArgumentParser(
        description='全球职业教育动态自动报告生成系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py                    # 运行完整流程
  python main.py --step crawler    # 仅运行爬虫
  python main.py --step processor  # 仅运行处理器
  python main.py --step generator  # 仅运行生成器
  python main.py --config custom   # 使用自定义配置目录
        """
    )
    
    parser.add_argument(
        '--step',
        choices=['crawler', 'processor', 'generator', 'full'],
        default='full',
        help='执行步骤：crawler(爬虫)、processor(处理)、generator(生成)、full(完整流程)'
    )
    
    parser.add_argument(
        '--config',
        default='config',
        help='配置文件目录（默认：config）'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='显示详细日志'
    )
    
    args = parser.parse_args()
    
    # 检查配置目录
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"错误：配置目录不存在: {config_path}")
        sys.exit(1)
    
    # 创建应用实例
    app = EduDigestApp(config_dir=args.config)
    
    # 设置日志级别
    if args.verbose:
        app.logger.logger.setLevel(10)  # DEBUG
        app.logger.setup_file_handler()
    else:
        app.logger.logger.setLevel(20)  # INFO
        app.logger.setup_file_handler()
    
    # 执行相应步骤
    try:
        if args.step == 'crawler':
            app.run_crawler_only()
        elif args.step == 'processor':
            app.run_processor_only()
        elif args.step == 'generator':
            app.run_generator_only()
        else:  # full
            app.run_full_pipeline()
        
        print("\n✓ 程序执行完成！")
        sys.exit(0)
        
    except KeyboardInterrupt:
        print("\n\n用户中断执行")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 程序执行失败: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
