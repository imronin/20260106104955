"""
配置加载器
负责加载 YAML 配置文件和环境变量
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class ConfigLoader:
    """配置加载器类"""
    
    def __init__(self, config_dir: str = "config"):
        """
        初始化配置加载器
        
        Args:
            config_dir: 配置文件目录
        """
        self.config_dir = Path(config_dir)
        self._settings = None
        self._prompts = None
        self._load_env()
    
    def _load_env(self):
        """加载环境变量"""
        env_file = self.config_dir / ".env"
        env_example = self.config_dir / ".env.example"
        
        if env_file.exists():
            load_dotenv(env_file)
        elif env_example.exists():
            load_dotenv(env_example)
    
    def load_settings(self) -> Dict[str, Any]:
        """
        加载 settings.yaml 配置
        
        Returns:
            配置字典
        """
        if self._settings is None:
            settings_file = self.config_dir / "settings.yaml"
            with open(settings_file, 'r', encoding='utf-8') as f:
                self._settings = yaml.safe_load(f)
        
        return self._settings
    
    def load_prompts(self) -> Dict[str, Any]:
        """
        加载 prompts.yaml 配置
        
        Returns:
            提示词字典
        """
        if self._prompts is None:
            prompts_file = self.config_dir / "prompts.yaml"
            with open(prompts_file, 'r', encoding='utf-8') as f:
                self._prompts = yaml.safe_load(f)
        
        return self._prompts
    
    def get_env(self, key: str, default: str = None) -> str:
        """
        获取环境变量
        
        Args:
            key: 环境变量名
            default: 默认值
        
        Returns:
            环境变量值
        """
        return os.getenv(key, default)
    
    def get_ai_config(self) -> Dict[str, Any]:
        """
        获取 AI 配置（从环境变量覆盖）
        
        Returns:
            AI 配置字典
        """
        settings = self.load_settings()
        ai_config = settings.get('ai', {}).copy()
        
        # 从环境变量覆盖 API Key
        api_key = self.get_env('GLM_API_KEY')
        if api_key:
            ai_config['api_key'] = api_key
        
        base_url = self.get_env('GLM_BASE_URL')
        if base_url:
            ai_config['base_url'] = base_url
        
        return ai_config
    
    def get_time_range(self) -> tuple:
        """
        获取时间范围
        
        Returns:
            (start_date, end_date) 元组
        """
        settings = self.load_settings()
        time_range = settings.get('time_range', {})
        return time_range.get('start_date'), time_range.get('end_date')
    
    def get_keywords(self) -> list:
        """
        获取搜索关键词
        
        Returns:
            关键词列表
        """
        settings = self.load_settings()
        return settings.get('keywords', [])
    
    def get_data_sources(self) -> Dict[str, list]:
        """
        获取数据源配置
        
        Returns:
            数据源字典
        """
        settings = self.load_settings()
        return settings.get('data_sources', {})
