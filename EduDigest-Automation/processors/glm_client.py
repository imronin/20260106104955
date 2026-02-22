"""
GLM-4.7 API 客户端
封装 GLM API 调用
"""
from typing import Dict, Any, List, Optional
import json
import httpx
from httpx import Timeout

from utils import get_logger


class GLMClient:
    """GLM-4.7 API 客户端"""
    
    def __init__(self, api_key: str, base_url: str = "https://open.bigmodel.cn/api/paas/v4",
                 model: str = "glm-4", temperature: float = 0.3, 
                 max_tokens: int = 2000, timeout: int = 60):
        """
        初始化 GLM 客户端
        
        Args:
            api_key: API 密钥
            base_url: API 基础 URL
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            timeout: 超时时间（秒）
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.logger = get_logger('GLMClient')
        
        if not api_key:
            self.logger.warning("未设置 API Key，请检查环境变量 GLM_API_KEY")
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: Optional[float] = None,
             max_tokens: Optional[int] = None) -> str:
        """
        调用聊天接口
        
        Args:
            messages: 消息列表
            temperature: 温度参数（可选，覆盖默认值）
            max_tokens: 最大 token 数（可选，覆盖默认值）
        
        Returns:
            AI 响应文本
        """
        if not self.api_key:
            raise ValueError("API Key 未设置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
            "max_tokens": max_tokens if max_tokens is not None else self.max_tokens
        }
        
        try:
            with httpx.Client(timeout=Timeout(self.timeout)) as client:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content']
                else:
                    self.logger.error(f"API 响应格式异常: {result}")
                    return ""
                
        except httpx.HTTPError as e:
            self.logger.error(f"HTTP 请求失败: {e}")
            raise
        except Exception as e:
            self.logger.error(f"GLM API 调用失败: {e}")
            raise
    
    def classify(self, title: str, summary: str, source: str, date: str) -> str:
        """
        分类文章
        
        Args:
            title: 文章标题
            summary: 文章摘要
            source: 来源
            date: 日期
        
        Returns:
            分类结果
        """
        system_prompt = """你是一个专业的职业教育内容分类助手。请根据文章的标题、摘要和内容，将其归类到以下六个栏目之一：

1. "最新政策速递" - 国内政府发布的政策文件、通知意见等
2. "产教融合实践案例" - 校企合作、产教融合的具体实践案例
3. "研究与媒体观察" - 学术评论、媒体深度报道、研究分析
4. "国外职业教育动态" - 国外职业教育政策、新闻动态
5. "国外典型案例与经验" - 国外办学模式、成功经验的深度挖掘
6. "研究与趋势分析" - 宏观报告、数据预测、趋势分析

仅返回栏目名称，不要其他内容。"""
        
        user_prompt = f"""标题：{title}
摘要：{summary}
来源：{source}
发布日期：{date}

请将这篇文章归类到最合适的栏目。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            result = self.chat(messages)
            # 清理结果，确保只返回分类名称
            result = result.strip()
            # 移除可能的序号和特殊字符
            if '、' in result:
                result = result.split('、')[-1]
            return result
        except Exception as e:
            self.logger.error(f"分类失败: {e}")
            return "研究与媒体观察"  # 默认分类
    
    def summarize(self, title: str, content: str, language: str = "zh") -> str:
        """
        生成摘要
        
        Args:
            title: 文章标题
            content: 文章内容
            language: 语言（zh/en）
        
        Returns:
            摘要文本
        """
        system_prompt = """你是一个专业的职业教育内容摘要助手。请根据文章的正文内容，撰写一个 300-500 字的深度摘要。

要求：
1. 语言风格严谨专业，使用教育学术语
2. 保留关键数据、政策文件名、重要机构名称
3. 突出文章的核心观点和重要信息
4. 逻辑清晰，层次分明
5. 如果是英文内容，需翻译为流畅的中文"""
        
        # 截取内容，避免超过限制
        if len(content) > 4000:
            content = content[:4000] + "..."
        
        user_prompt = f"""标题：{title}
原始内容：
{content}

请撰写深度摘要（300-500字）。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            return self.chat(messages)
        except Exception as e:
            self.logger.error(f"摘要生成失败: {e}")
            # 如果内容是英文，返回简单的中文翻译
            if language == "en":
                return self.translate(content[:500])
            return content[:500] + "..."
    
    def translate(self, content: str, target_lang: str = "zh") -> str:
        """
        翻译文本
        
        Args:
            content: 原始文本
            target_lang: 目标语言（zh/en）
        
        Returns:
            翻译后的文本
        """
        system_prompt = "你是一个专业的中英翻译助手，擅长教育领域的专业术语翻译。"
        
        target_lang_name = "中文" if target_lang == "zh" else "English"
        user_prompt = f"请将以下内容翻译为流畅的{target_lang_name}，使用专业的教育术语：\n\n{content}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            return self.chat(messages)
        except Exception as e:
            self.logger.error(f"翻译失败: {e}")
            return content
    
    def extract_key_info(self, content: str) -> Dict[str, Any]:
        """
        提取关键信息
        
        Args:
            content: 文章内容
        
        Returns:
            关键信息字典
        """
        system_prompt = """你是一个专业的信息提取助手。请从文章中提取以下关键信息：
1. 主要政策或文件名称
2. 关键数据（如资金、人数、增长率等）
3. 重要机构或组织名称
4. 核心观点或结论
5. 时间节点

以 JSON 格式返回，格式如下：
{
  "policy_names": [],
  "key_data": [],
  "organizations": [],
  "core_points": [],
  "time_points": []
}"""
        
        user_prompt = f"""文章内容：
{content}

请提取关键信息。"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            result = self.chat(messages)
            # 尝试解析 JSON
            try:
                return json.loads(result)
            except json.JSONDecodeError:
                self.logger.warning("关键信息提取结果不是有效的 JSON，返回空字典")
                return {}
        except Exception as e:
            self.logger.error(f"关键信息提取失败: {e}")
            return {}
