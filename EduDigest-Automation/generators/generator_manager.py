"""
生成器管理器
负责管理 PDF 生成流程
"""
from pathlib import Path

from utils import ReportData, get_logger, ConfigLoader
from .pdf_generator import PDFGenerator


class GeneratorManager:
    """生成器管理器"""
    
    def __init__(self, config_loader: ConfigLoader):
        """
        初始化生成器管理器
        
        Args:
            config_loader: 配置加载器
        """
        self.config_loader = config_loader
        self.logger = get_logger('GeneratorManager')
        
        # 初始化 PDF 生成器
        self.pdf_generator = PDFGenerator(config_loader)
    
    def generate_report(self, report_data: ReportData, 
                       output_filename: str = None) -> str:
        """
        生成完整报告（PDF）
        
        Args:
            report_data: 报告数据
            output_filename: 输出文件名（可选）
        
        Returns:
            生成的 PDF 文件路径
        """
        self.logger.info("开始生成报告")
        
        try:
            pdf_path = self.pdf_generator.generate_pdf(
                report_data, 
                output_filename
            )
            
            self.logger.info(f"报告生成成功: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            self.logger.error(f"报告生成失败: {e}")
            raise
    
    def generate_html_preview(self, report_data: ReportData,
                              output_filename: str = None) -> str:
        """
        生成 HTML 预览
        
        Args:
            report_data: 报告数据
            output_filename: 输出文件名（可选）
        
        Returns:
            生成的 HTML 文件路径
        """
        self.logger.info("生成 HTML 预览")
        
        try:
            html_path = self.pdf_generator.generate_html_preview(
                report_data,
                output_filename
            )
            
            self.logger.info(f"HTML 预览生成成功: {html_path}")
            return html_path
            
        except Exception as e:
            self.logger.error(f"HTML 预览生成失败: {e}")
            raise
    
    def generate_from_file(self, structured_data_file: str,
                         output_filename: str = None) -> str:
        """
        从结构化数据文件生成报告
        
        Args:
            structured_data_file: 结构化数据文件路径
            output_filename: 输出文件名（可选）
        
        Returns:
            生成的 PDF 文件路径
        """
        from utils import ConfigLoader
        
        # 加载报告数据
        storage_config = self.config_loader.load_settings().get('storage', {})
        data_dir = storage_config.get('data_dir', 'data')
        data_path = Path(data_dir) / structured_data_file
        
        import json
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        report_data = ReportData(**data)
        
        # 生成报告
        return self.generate_report(report_data, output_filename)
