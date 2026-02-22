"""
日志工具
提供统一的日志记录功能
"""
import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional


class Logger:
    """日志管理器类"""
    
    _instances = {}
    
    def __new__(cls, name: str = 'EduDigest'):
        """
        获取日志管理器实例（单例模式）
        
        Args:
            name: 日志记录器名称
        
        Returns:
            Logger 实例
        """
        if name not in cls._instances:
            instance = super().__new__(cls)
            cls._instances[name] = instance
        return cls._instances[name]
    
    def __init__(self, name: str = 'EduDigest'):
        """
        初始化日志管理器
        
        Args:
            name: 日志记录器名称
        """
        if hasattr(self, '_initialized'):
            return
        
        self._logger = logging.getLogger(name)
        self._logger.setLevel(logging.DEBUG)
        
        # 避免重复添加 handler
        if not self._logger.handlers:
            self._setup_handlers()
        
        self._initialized = True
    
    def _setup_handlers(self):
        """设置日志处理器"""
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self._logger.addHandler(console_handler)
    
    def setup_file_handler(self, log_file: str = 'logs/app.log', 
                          max_bytes: int = 10485760, backup_count: int = 5):
        """
        设置文件日志处理器
        
        Args:
            log_file: 日志文件路径
            max_bytes: 单个日志文件最大字节数
            backup_count: 保留的日志文件数量
        """
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self._logger.addHandler(file_handler)
    
    def debug(self, message: str):
        """记录调试信息"""
        self._logger.debug(message)
    
    def info(self, message: str):
        """记录信息"""
        self._logger.info(message)
    
    def warning(self, message: str):
        """记录警告"""
        self._logger.warning(message)
    
    def error(self, message: str, exc_info: bool = False):
        """记录错误"""
        self._logger.error(message, exc_info=exc_info)
    
    def critical(self, message: str, exc_info: bool = False):
        """记录严重错误"""
        self._logger.critical(message, exc_info=exc_info)


def get_logger(name: str = 'EduDigest') -> Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称
    
    Returns:
        Logger 实例
    """
    return Logger(name)
