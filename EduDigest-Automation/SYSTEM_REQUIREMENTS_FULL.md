# EduDigest-Automation 系统完整功能说明

适用于拷贝到其他AI编码工具重新生成项目的完整需求文档。

---

## 项目名称
EduDigest-Automation - 全球职业教育动态自动报告生成系统

## 项目概述
开发一个完整的 Python 自动化系统，实现从多源网站抓取职业教育信息、利用大语言模型进行智能摘要分类、自动生成专业排版 PDF 简报的全流程自动化。

### 目标读者
- **主要读者**：校领导、中层正职干部
- **使用场景**：每月定期生成全球职业教育动态报告，为领导决策提供参考依据

### 报告特点
- **专业性**：内容权威、数据准确、分析深入
- **时效性**：每月定期更新，捕捉最新动态
- **可视化**：彩色图表丰富，直观展示趋势
- **决策价值**：聚焦政策、案例、国际经验，提供可操作的见解

---

## 核心功能需求

### 1. 多源智能爬虫模块

#### 1.1 数据源支持
**国内数据源：**
- 教育部官网 (www.moe.gov.cn)
- 国家发改委 (www.ndrc.gov.cn)
- 人民网教育频道 (edu.people.com.cn)
- 微信公众号：职教圈、中国职业技术教育、职教之音、厦大教育研究院

**国际数据源：**
- Times Higher Education (THE)
- UNESCO-UNEVOC
- OECD Education
- Cedefop
- ILO

#### 1.2 爬虫技术实现
**完整版（生产环境）：**
- Playwright - 用于动态网页抓取（JavaScript渲染）
- Scrapy - 用于静态网页高并发抓取
- 支持反爬虫机制：
  - 随机User-Agent
  - 请求延迟控制
  - Cookie管理
  - IP代理池（可选）

**简化版（演示/测试）：**
- requests + BeautifulSoup
- 模拟数据生成器
- 简单的反爬虫规避

#### 1.3 数据提取规则
- 提取字段：标题、内容、发布日期、来源、URL
- 时间范围过滤（可配置，默认最近30天）
- 关键词匹配过滤
- 自动去重机制：
  - 基于URL去重
  - 基于标题相似性去重（SequenceMatcher > 0.8）

#### 1.4 数据源实施策略

**MVP阶段（核心3-4个数据源）：**
```yaml
mvp_sources:
  domestic:
    - 教育部官网          # 核心政策来源，权威性最高
    - 人民网教育频道      # 媒体权威报道，传播广泛
  international:
    - Times Higher Education (THE)  # 国际权威排名和资讯
    - UNESCO-UNEVOC                # 联合国教科文组织职业教育中心
```

**完整版（10个数据源）：**
- 保留MVP阶段的4个核心数据源
- 增加发改委（补充经济政策视角）
- 增加OECD（经济合作与发展组织）
- 增加微信公众号（职教圈等，需要API支持）
- 增加Cedefop（欧洲职业培训发展中心）
- 增加ILO（国际劳工组织）

**实施优先级：**
- **P0（必须实现）**：教育部、人民网、THE、UNESCO
- **P1（重要但不紧急）**：发改委、OECD、Cedefop、ILO
- **P2（可以后续迭代）**：微信公众号（需要API接口）

---

### 2. 智能内容处理模块

#### 2.1 分类系统
**六大栏目分类：**
1. 最新政策速递 - 国内政府政策文件、通知、方案
2. 产教融合实践案例 - 校企合作、产业学院、实训基地案例
3. 研究与媒体观察 - 学术评论、媒体深度报道、研究分析
4. 国外职业教育动态 - 国际职业教育政策、新闻动态
5. 国外典型案例与经验 - 国外办学模式、成功经验
6. 研究与趋势分析 - 宏观报告、数据预测、行业趋势

**分类算法（简化版）：**
- 关键词评分系统
- 国外来源权重×2
- 政策部门权重×3
- 支持category_hint分类提示

#### 2.2 摘要生成
**要求：**
- 每篇文章摘要至少500字
- 确保摘要完整性和质量
- 包含核心观点、重要数据、结论

**生成策略（简化版规则引擎）：**
1. 标题引导（30-50字）：`本文标题为《{title}》，来源于{source}。`
2. 总述句（50-80字）：提取文章第一句话
3. 关键信息提取（300-400字）：根据关键词匹配提取重要句子
4. 智能扩展（100-150字）：根据类别选择扩展模板
5. 长度控制：500-800字

**完整版（LLM实现）：**
- 使用GLM-4.7 API
- 通过LangChain编排
- Prompt工程优化
- 支持批量异步调用

#### 2.3 质量评分系统
评分维度（0-100分）：
- 标题质量（30分）：长度合适性、关键词匹配
- 内容质量（40分）：内容长度、结构完整性
- 来源权威性（20分）：官方机构、学术机构、普通媒体
- 时效性（10分）：发布时间与当前日期的差异

#### 2.4 国际文章双语处理
**识别规则：**
- 检测来源是否包含：THE、UNESCO、OECD、Cedefop、ILO、Germany、UK、USA、Australia、Japan、Finland、Switzerland
- 检测内容是否为英文（英文字母占比>60%）

**处理流程：**
- 自动识别国际文章
- 保存英文原文到 `original_content` 字段
- 简化版：保留英文原文，PDF中双语显示
- 完整版：调用GLM-4.7进行中文翻译

---

### 3. 数据可视化模块

#### 3.1 可视化需求
**目标**：为校领导提供直观、美观的数据洞察，支持快速决策。

**要求**：
- 每份报告包含7个核心图表
- 彩色图表丰富，支持数据可视化
- 图表样式专业，符合商务报告风格
- 支持PDF嵌入，确保打印质量

#### 3.2 推荐图表清单

**图表1：各栏目文章数量分布（柱状图）**
- **用途**：展示本月六大栏目的内容分布
- **数据维度**：栏目名称、文章数量
- **样式**：水平柱状图，按数量降序排列
- **特色**：重点栏目（政策、案例）使用高亮颜色突出显示
- **配置**：
```python
charts:
  category_distribution:
    type: "bar"
    orientation: "horizontal"
    color_scheme: ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F", "#EDC948"]
    highlight: ["最新政策速递", "产教融合实践案例"]
```

**图表2：国内外来源占比（环形图）**
- **用途**：展示国际化视野，突出权威来源
- **数据维度**：国内来源数量、国际来源数量、占比
- **样式**：环形图，中心显示总数
- **特色**：国际部分使用渐变色，国内使用纯色
- **配置**：
```python
charts:
  domestic_international_ratio:
    type: "doughnut"
    show_total: true
    colors:
      domestic: "#59A14F"
      international: "#F28E2B"
```

**图表3：质量评分TOP10文章（条形图）**
- **用途**：展示高质量内容，便于快速找到重点文章
- **数据维度**：文章标题、质量评分
- **样式**：水平条形图，按评分降序排列
- **特色**：显示评分数值，标注90分以上为"推荐"
- **配置**：
```python
charts:
  top_quality_articles:
    type: "bar"
    top_n: 10
    score_threshold: 90
    label: "推荐"
```

**图表4：本月热词云图（词云）**
- **用途**：展示热点话题，快速了解关注焦点
- **数据维度**：关键词、出现频率
- **样式**：词云图，字体大小代表频率
- **特色**：支持按栏目过滤，显示不同颜色的词汇
- **配置**：
```python
charts:
  word_cloud:
    type: "wordcloud"
    max_words: 100
    min_font_size: 12
    max_font_size: 60
    colors: ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2"]
```

**图表5：文章时间分布（时间线/热力图）**
- **用途**：展示信息时效性，突出重要时间节点
- **数据维度**：日期、文章数量
- **样式**：时间线图或热力图
- **特色**：标注政策发布日、重要事件日
- **配置**：
```python
charts:
  timeline_distribution:
    type: "timeline"
    highlight_events:
      - "2026-01-01": "政策发布"
      - "2026-01-15": "国际会议"
```

**图表6：国际来源国家分布（地图/柱状图）**
- **用途**：展示全球视野，标注重点国家
- **数据维度**：国家名称、文章数量
- **样式**：世界地图或柱状图
- **特色**：重点国家（德国、英国、美国）高亮显示
- **配置**：
```python
charts:
  country_distribution:
    type: "bar"
    highlight_countries: ["Germany", "UK", "USA", "Australia", "Japan"]
    show_percentage: true
```

**图表7：好文导读质量分布（雷达图）**
- **用途**：从多维度展示好文质量
- **数据维度**：政策性、实用性、创新性、影响力、时效性
- **样式**：雷达图，展示各维度的得分
- **特色**：平均值作为参考线，突出优势维度
- **配置**：
```python
charts:
  best_articles_quality:
    type: "radar"
    dimensions:
      - "政策性"
      - "实用性"
      - "创新性"
      - "影响力"
      - "时效性"
    show_average: true
```

#### 3.3 图表生成技术

**技术选型：**
```python
# 图表生成库
matplotlib==3.8.0          # 学术风格，适合PDF嵌入
seaborn==0.13.0            # 现代样式，美观大方
wordcloud==1.9.2           # 词云生成
plotly==5.18.0             # 交互式图表（可选）

# 数据处理
pandas==2.1.4              # 数据分析
numpy==1.26.0              # 数值计算
```

**实现流程：**
```python
def generate_charts(processed_data):
    """
    根据处理后的数据生成7个图表

    步骤：
    1. 提取统计数据
    2. 生成各栏目的文章分布图
    3. 生成国内外来源占比图
    4. 生成TOP10质量评分文章图
    5. 生成热词云图
    6. 生成时间分布图
    7. 生成国际来源分布图
    8. 生成好文导读雷达图
    9. 保存为PNG/PDF格式
    10. 返回图表文件路径列表
    """
    # 实现代码...
```

#### 3.4 图表样式配置

**配色方案：**
```python
color_schemes:
  professional:  # 专业商务风格
    primary: "#4E79A7"      # 蓝色
    secondary: "#F28E2B"    # 橙色
    accent: "#E15759"       # 红色
    neutral: "#76B7B2"      # 青色
    success: "#59A14F"      # 绿色
    warning: "#EDC948"      # 黄色

  colorful:  # 彩色丰富风格
    - "#4E79A7"
    - "#F28E2B"
    - "#E15759"
    - "#76B7B2"
    - "#59A14F"
    - "#EDC948"
    - "#B07AA1"
    - "#FF9DA7"
```

**字体配置：**
```python
chart_fonts:
  title:
    family: "Microsoft YaHei"
    size: 18
    weight: "bold"
  label:
    family: "Microsoft YaHei"
    size: 12
  legend:
    family: "Microsoft YaHei"
    size: 10
```

**输出格式：**
- DPI：300（确保打印质量）
- 格式：PNG（彩色图表）+ PDF（矢量图）
- 尺寸：宽度800px，高度根据图表类型自适应

---

### 4. PDF生成模块

#### 4.1 版本选择
**完整版（生产环境）：**
- WeasyPrint - HTML/CSS转PDF
- Jinja2 - 模板渲染
- 支持中文字体（思源黑体/Noto Sans CJK）

**简化版（演示/测试）：**
- ReportLab - Python原生PDF库
- 更少的依赖
- 基础排版功能

#### 4.2 PDF排版要求（面向校领导的月度报告）

**页面布局：**

1. **封面**
   - 报告标题：全球职业教育动态
   - 期数：第X期（YYYY年MM月）
   - 日期：生成日期
   - 装饰：淡蓝色/灰色配色，简洁商务风格

2. **目录**
   - 自动生成所有章节
   - 带页码
   - 层级清晰

3. **执行摘要（新增）**
   - 1-2页，本月要点速览
   - 包含关键数据、重要政策、突出趋势
   - 便于领导快速了解本月核心内容
   - 内容要点：
     * 本月新增文章数量
     * 政策动态摘要（3-5条）
     * 重要案例亮点（2-3个）
     * 国际趋势洞察（2-3条）
     * 数据看板（核心图表）

4. **数据概览（新增）**
   - 独立章节，展示7个核心图表
   - 每个图表配以简要解读
   - 便于领导直观了解整体情况

5. **正文（六大栏目）**
   - 按六大栏目分页
   - 每栏开头显示该栏目的统计图表
   - 文章按质量评分降序排列
   - 每篇文章包含：
     * 标题
     * 摘要（≥500字）
     * 来源
     * 日期
     * 参考文献序号
     * 国际文章额外显示英文原文

6. **好文导读**
   - 精选5篇高质量文章
   - 每篇包含：
     * 文章标题
     * 质量评分
     * 深度分析（200-300字）
     * 决策建议（100-150字）
   - 按质量评分排序

7. **参考文献**
   - 标准引用格式
   - 按序号排列

**样式要求：**
- 中文字体：支持中文显示（Microsoft YaHei / SimSun）
- 字体大小：
  * 一级标题：18pt
  * 二级标题：16pt
  * 三级标题：14pt
  * 正文：12pt
  * 摘要：10pt
  * 图表标题：11pt
- 行距：1.2-1.5倍
- 页边距：上下2.5cm、左右2cm
- 页眉：报告标题（每页显示）
- 页脚：页码居中
- 配色：专业商务风格，蓝色系为主

#### 4.3 文章展示格式
```
【文章标题】

摘要：[至少500字的完整摘要]

[国际文章额外显示]
原文（Original Text）：
[英文原文内容]

来源：[来源名称] | 日期：[YYYY-MM-DD] | 参考文献[序号]
```

---

### 4. 配置管理系统

#### 4.1 settings.yaml 配置项
```yaml
# 时间范围配置
time_range:
  start: "2025-12-01"
  end: "2026-01-06"

# 搜索关键词
keywords:
  - "职业教育"
  - "产教融合"
  - "校企合作"
  - "技能人才培养"
  - "双元制"
  - "TVET"

# 数据源配置
data_sources:
  domestic:
    - name: "教育部"
      url: "https://www.moe.gov.cn"
      enabled: true
      category: "policy"
    - name: "发改委"
      url: "https://www.ndrc.gov.cn"
      enabled: true
      category: "policy"
  
  international:
    - name: "Times Higher Education"
      url: "https://www.timeshighereducation.com"
      enabled: true
      category: "international"
  
  wechat:
    - name: "职教圈"
      url: "wechat://zhijiaoquan"
      enabled: true
      category: "media"
      mock_data: true  # 模拟数据标志

# 分类规则
classification:
  policy_keywords: ["政策", "通知", "方案", "意见", "规划"]
  case_keywords: ["案例", "实践", "合作", "基地", "学院"]
  research_keywords: ["研究", "报告", "分析", "趋势", "预测"]
  international_keywords: ["Germany", "UK", "USA", "OECD", "UNESCO", "ILO"]

# AI配置（完整版）
ai:
  provider: "glm"
  model: "glm-4"
  api_key: "${GLM_API_KEY}"
  timeout: 60
  max_tokens: 2000

# PDF配置
pdf:
  output_dir: "output"
  font_path: "fonts/NotoSansCJKsc-Regular.otf"
  page_size: "A4"
  margin:
    top: 2.5
    bottom: 2.5
    left: 2.0
    right: 2.0

# 报告配置
report:
  title: "全球职业教育动态"
  issue_number: "第一期"
  publish_date: "2026年1月"
```

#### 4.2 prompts.yaml（完整版）
```yaml
# 文章分类提示词
classification_prompt: |
  请将以下职业教育相关文章归类到以下六大栏目之一：
  1. 最新政策速递 - 国内政府发布的政策文件、通知意见等
  2. 产教融合实践案例 - 校企合作、产教融合的具体实践案例
  3. 研究与媒体观察 - 学术评论、媒体深度报道、研究分析
  4. 国外职业教育动态 - 国外职业教育政策、新闻动态
  5. 国外典型案例与经验 - 国外办学模式、成功经验的深度挖掘
  6. 研究与趋势分析 - 宏观报告、数据预测、趋势分析
  
  文章标题：{title}
  文章内容：{content}
  
  请直接返回栏目名称。

# 摘要生成提示词
summary_prompt: |
  请为以下职业教育文章生成一个500字的深度摘要，要求：
  1. 包含文章的核心观点和重要结论
  2. 提及关键数据和重要信息
  3. 语言通顺，逻辑清晰
  4. 字数控制在500-800字
  
  文章标题：{title}
  文章内容：{content}
  
  摘要：

# 翻译提示词
translation_prompt: |
  请将以下英文内容翻译成专业的中文，要求：
  1. 保持专业术语的准确性
  2. 语言自然流畅，符合中文表达习惯
  3. 保留原文的格式和结构
  
  原文：
  {content}
  
  译文：
```

---

## 技术栈

### 完整版（生产环境）
```python
# 爬虫相关
playwright==1.40.0
scrapy==2.11.0
beautifulsoup4==4.12.2

# AI处理
langchain==0.1.0
zhipuai==4.0.0

# PDF生成
weasyprint==60.0
jinja2==3.1.3

# 数据处理
pandas==2.1.4
pyyaml==6.0.1
python-dotenv==1.0.0

# 任务调度
apscheduler==3.10.4

# 其他
requests==2.31.0
lxml==5.1.0
```

### 简化版（演示/测试）
```python
# 爬虫相关
requests==2.31.0
beautifulsoup4==4.12.2

# PDF生成
reportlab==4.0.8

# 数据处理
pyyaml==6.0.1
python-dotenv==1.0.0

# 其他
openpyxl==3.1.2
```

---

## 项目目录结构

```
EduDigest-Automation/
├── config/
│   ├── settings.yaml          # 全局配置文件
│   ├── prompts.yaml           # AI提示词模板（完整版）
│   └── .env.example           # 环境变量示例
├── crawlers/                  # 爬虫模块
│   ├── __init__.py
│   ├── base_crawler.py        # 爬虫基类
│   ├── scrapy_crawler.py      # Scrapy实现（完整版）
│   ├── playwright_crawler.py  # Playwright实现（完整版）
│   ├── simple_crawler.py      # 简化版爬虫
│   └── crawler_manager.py     # 爬虫管理器
├── processors/                # 处理模块
│   ├── __init__.py
│   ├── glm_client.py          # GLM客户端（完整版）
│   ├── content_processor.py   # 内容处理器（完整版）
│   ├── simple_processor.py    # 简化版处理器
│   └── processor_manager.py   # 处理器管理器
├── generators/                # PDF生成模块
│   ├── __init__.py
│   ├── templates/
│   │   ├── cover.html        # 封面模板（完整版）
│   │   ├── toc.html          # 目录模板（完整版）
│   │   └── content.html      # 内容模板（完整版）
│   ├── styles/
│   │   └── report.css        # 报告样式（完整版）
│   ├── pdf_generator.py      # PDF生成器（完整版）
│   ├── simple_pdf_generator.py  # 简化版PDF生成器
│   └── generator_manager.py   # 生成器管理器
├── utils/                     # 工具模块
│   ├── __init__.py
│   ├── config_loader.py      # 配置加载器
│   ├── logger.py             # 日志工具
│   ├── data_models.py        # 数据模型
│   └── anti_scrape_utils.py  # 反爬虫工具（完整版）
├── data/                      # 数据存储
│   ├── raw_data.json         # 原始抓取数据
│   └── structured_report.json # 结构化报告数据
├── output/                    # PDF输出
│   └── 报告_YYYYMMDD_HHMMSS.pdf
├── logs/                      # 日志目录
│   └── app.log
├── fonts/                     # 字体目录（完整版）
│   └── NotoSansCJKsc-Regular.otf
├── main.py                    # 完整版主程序
├── simple_main.py             # 简化版主程序
├── quickstart.py              # 快速启动脚本
├── requirements.txt           # 完整版依赖
├── requirements_simple.txt    # 简化版依赖
├── .env                       # 环境变量
├── .gitignore
├── README.md
├── SIMPLE_README.md
├── PROJECT_SUMMARY.md
├── CURRENT_STATUS.md
└── NEW_REQUIREMENTS.md        # 新功能需求文档
```

---

## 核心数据模型

### Article 数据结构
```python
class Article(BaseModel):
    title: str                    # 文章标题
    content: str                  # 文章内容
    publish_date: str             # 发布日期 (YYYY-MM-DD)
    source: str                   # 来源名称
    url: str                      # 文章URL
    category_hint: str = None     # 分类提示（可选）
    
class ProcessedArticle(BaseModel):
    title: str                    # 标题
    summary: str                  # 摘要（≥500字）
    content: str                  # 处理后的内容
    publish_date: str             # 发布日期
    source: str                   # 来源
    url: str                      # URL
    reference_index: int          # 参考文献序号
    category: str                 # 归类到六大栏目
    quality_score: int            # 质量评分（0-100）
    is_international: bool = False # 是否为国际文章
    original_content: str = None  # 英文原文（国际文章）
```

### StructuredReport 数据结构
```python
class StructuredReport(BaseModel):
    metadata: dict                # 报告元数据
    categories: dict              # 六大栏目文章
    statistics: dict              # 统计信息
    best_articles: list           # 好文导读
    references: list             # 参考文献列表
```

---

## 核心功能实现要点

### 1. 简化版爬虫（simple_crawler.py）

**关键方法：**
- `_crawl_domestic_sources()` - 抓取国内数据源（模拟数据）
- `_crawl_international_sources()` - 抓取国际数据源（模拟数据）
- `_mock_wechat_articles()` - 生成微信公众号模拟数据
- `_deduplicate(articles)` - 去重（URL + 标题相似性）
- `crawl_all()` - 主入口，返回所有文章列表

**模拟数据生成规则：**
- 国内文章：生成中文内容，每个数据源2-4篇
- 国际文章：生成英文内容，每个数据源1-2篇
- 微信文章：生成中文内容，带有category_hint
- 发布日期：随机分布在配置的时间范围内

### 2. 简化版处理器（simple_processor.py）

**关键方法：**
- `_classify_article(article)` - 分类到六大栏目（关键词评分系统）
- `_generate_summary_extended(article)` - 生成≥500字摘要（规则引擎）
- `_calculate_quality_score(article, category)` - 计算质量评分
- `_is_international_article(article)` - 判断是否为国际文章
- `_process_article(article, category)` - 处理单篇文章
- `process(articles)` - 主入口，处理所有文章

**分类评分规则：**
```python
category_keywords = {
    '最新政策速递': ['政策', '通知', '方案', '意见', '规划', '文件'],
    '产教融合实践案例': ['案例', '实践', '合作', '基地', '学院', '企业'],
    '研究与媒体观察': ['研究', '报告', '分析', '评论', '观点', '调查'],
    '国外职业教育动态': ['动态', '新闻', '发布', '推出', '启动', '趋势'],
    '国外典型案例与经验': ['模式', '双元制', '经验', '典型', '成功', '做法'],
    '研究与趋势分析': ['趋势', '预测', '发展', '未来', '前景', '展望']
}

# 特殊权重
if 'Germany' in source or 'UK' in source:
    scores['国外典型案例与经验'] *= 2
if 'ILO' in source or 'OECD' in source:
    scores['研究与趋势分析'] *= 3
```

### 3. 简化版PDF生成器（simple_pdf_generator.py）

**关键方法：**
- `_create_styles()` - 创建PDF样式（字体、颜色、大小）
- `_generate_cover()` - 生成封面（标题、期数、日期、装饰框）
- `_generate_toc()` - 生成目录（自动计算页码）
- `_generate_category(category, articles)` - 生成栏目内容
- `_generate_article(article)` - 生成单篇文章（支持双语）
- `_generate_best_articles()` - 生成好文导读
- `_generate_references()` - 生成参考文献
- `generate(report_data, output_path)` - 主入口

**字体设置：**
```python
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 注册中文字体
pdfmetrics.registerFont(TTFont('SimSun', 'C:\\Windows\\Fonts\\simsun.ttc'))
```

**文章双语显示逻辑：**
```python
def _generate_article(self, article):
    # 显示标题
    self.story.append(Paragraph(article['title'], self.styles['ArticleTitle']))
    
    # 显示摘要（≥500字）
    self.story.append(Paragraph(f"<b>摘要：</b>{article['summary']}", self.styles['Summary']))
    
    # 判断是否为国际文章
    is_international = article.get('is_international', False)
    original_content = article.get('original_content')
    
    # 如果是国际文章，显示原文
    if is_international and original_content:
        self.story.append(Spacer(1, 0.3*cm))
        self.story.append(Paragraph("<b>原文（Original Text）：</b>", self.styles['ArticleTitle']))
        self.story.append(Paragraph(original_content, self.styles['Normal']))
        self.story.append(Spacer(1, 0.3*cm))
    
    # 显示来源、日期、参考文献
    source_text = f"<b>来源：</b>{source} | <b>日期：</b>{date} | <b>参考文献[{ref_index}]</b>"
    self.story.append(Paragraph(source_text, self.styles['Source']))
    self.story.append(Spacer(1, 0.3*cm))
```

### 4. 主程序流程（simple_main.py）

```python
def main():
    print("="*50)
    print("职业教育动态自动报告生成系统 - 简化版")
    print("="*50)
    
    # 步骤1：爬取数据
    print("\n[步骤1] 开始爬取数据...")
    crawler = SimpleCrawler(config)
    articles = crawler.crawl_all()
    print(f"✓ 爬取完成，共获取 {len(articles)} 篇文章")
    
    # 步骤2：处理数据
    print("\n[步骤2] 开始处理数据...")
    processor = SimpleProcessor(config)
    processed_data = processor.process(articles)
    print(f"✓ 处理完成，共生成 {len(processed_data['articles'])} 篇处理后的文章")
    
    # 步骤3：生成PDF
    print("\n[步骤3] 开始生成PDF...")
    generator = SimplePDFGenerator(config)
    output_path = generator.generate(processed_data)
    print(f"✓ PDF生成完成：{output_path}")
    
    # 步骤4：显示统计信息
    print("\n" + "="*50)
    print("运行统计")
    print("="*50)
    print(f"总文章数：{processed_data['statistics']['total_articles']}")
    print(f"国际文章：{processed_data['statistics']['international_articles']}")
    print(f"平均摘要长度：{processed_data['statistics']['avg_summary_length']} 字")
    print("="*50)
```

---

## 新增功能需求（v2.2.0）

### 需求1：国外文章中英文双语呈现
**说明：**对于来源于国外网站的文章（如THE、UNESCO、OECD等），在PDF报告中需要同时呈现中文翻译和英文原文。

**实现要点：**
1. 在数据处理器中识别国际文章（`_is_international_article()`）
2. 保存英文原文到 `original_content` 字段
3. 在PDF生成器中，检测到国际文章时显示双语内容
4. 优化双语排版布局

**国际数据源列表：**
- Times Higher Education (THE)
- UNESCO-UNEVOC
- OECD
- Cedefop
- ILO
- 德国、英国、美国、澳大利亚、日本、芬兰、瑞士等国家的教育部

### 需求2：文章摘要扩展（至少500字）
**说明：**每篇文章的摘要需要完整呈现，字数不低于500字，包含核心观点、重要数据、结论等内容。

**实现要点：**
1. 重构摘要生成逻辑（`_generate_summary_extended()`）
2. 采用多层次提取策略：
   - 标题引导（30-50字）
   - 总述句（50-80字）
   - 关键信息提取（300-400字）
   - 智能扩展（100-150字）
3. 根据文章类别选择适配的扩展模板
4. 控制长度在500-800字范围内

**扩展模板示例：**
```python
extension_templates = {
    '最新政策速递': [
        "该政策文件的出台，标志着我国职业教育发展进入了新的阶段，",
        "为职业院校的教学改革和管理创新提供了制度保障。",
        "政策的实施将有力促进职业教育质量的提升，为培养高素质技能型人才奠定坚实基础。"
    ],
    '产教融合实践案例': [
        "该案例的成功实践，为校企合作提供了可复制、可推广的经验模式，",
        "具有重要的示范意义。",
        "通过深化产教融合，有效实现了教育链、人才链与产业链、创新链的有机衔接。"
    ],
    '国外职业教育动态': [
        "该动态反映了国际职业教育发展的最新趋势，",
        "对我国职业教育改革具有重要借鉴意义。",
        "通过了解国外先进经验，可以为我国职业教育发展提供新的思路和方向。"
    ]
}
```

---

## 环境要求

### 系统要求
- Python 3.8+
- 操作系统：Windows/Linux/macOS
- 现代浏览器（Playwright依赖）
- 8GB+ RAM（推荐）
- 稳定的网络连接

### 简化版依赖安装
```bash
pip install -r requirements_simple.txt
```

### 完整版依赖安装
```bash
pip install -r requirements.txt
playwright install chromium
```

---

## 运行方法

### 简化版运行
```bash
cd EduDigest-Automation
python simple_main.py
```

### 完整版运行
```bash
# 1. 配置环境变量
cp config/.env.example .env
# 编辑 .env 文件，填入 GLM API Key

# 2. 安装依赖
pip install -r requirements.txt
playwright install chromium

# 3. 运行程序
python main.py
```

---

## 输出文件说明

### 1. 数据文件
- `data/raw_data.json` - 原始抓取数据
- `data/structured_report.json` - 结构化处理数据

### 2. PDF报告
- `output/报告_YYYYMMDD_HHMMSS.pdf` - 最终生成的PDF报告

### 3. 日志文件
- `logs/simple_app.log` - 简化版运行日志
- `logs/app.log` - 完整版运行日志

---

## 功能验证清单

### 1. 爬虫功能验证
- [ ] 能够成功抓取国内数据源（或生成模拟数据）
- [ ] 能够成功抓取国际数据源（或生成模拟数据）
- [ ] 能够生成微信公众号模拟数据
- [ ] 去重功能正常工作（基于URL和标题相似性）
- [ ] 提取的字段完整（标题、内容、日期、来源、URL）

### 2. 处理功能验证
- [ ] 文章分类准确（六大栏目）
- [ ] 摘要长度达标（≥500字）
- [ ] 质量评分正常（0-100分）
- [ ] 国际文章识别正确
- [ ] 原文保存完整

### 3. PDF生成验证
- [ ] 封面显示正确（标题、期数、日期）
- [ ] 目录生成正确（页码对应）
- [ ] 六大栏目内容完整
- [ ] 国际文章显示双语
- [ ] 摘要长度达标（≥500字）
- [ ] 中文字体显示正常
- [ ] 页眉页脚和页码正确
- [ ] 参考文献格式正确
- [ ] 好文导读显示正确

### 4. 整体验证
- [ ] 程序能够完整运行（爬取→处理→生成PDF）
- [ ] 没有报错或异常
- [ ] PDF文件大小合理（<5MB）
- [ ] 运行日志记录完整

---

## 常见问题处理

### 1. 爬虫抓取失败
**问题：**无法抓取数据或数据为空
**解决方案：**
- 检查网络连接
- 检查目标网站是否可访问
- 调整 `request_delay` 避免被反爬
- 使用模拟数据作为替代方案

### 2. PDF生成报错
**问题：**WeasyPrint或ReportLab报错
**解决方案：**
- 确保已安装所有依赖
- 检查中文字体配置
- 检查HTML模板或PDF脚本语法
- 查看错误日志定位问题

### 3. 中文显示异常
**问题：**PDF中中文显示为乱码或方框
**解决方案：**
- 确保系统中已安装中文字体
- 在代码中正确注册字体
- 检查字体文件路径
- 使用系统默认中文字体（如SimSun）

### 4. 摘要长度不足
**问题：**摘要字数少于500字
**解决方案：**
- 检查摘要生成逻辑
- 调整扩展模板
- 增加原始内容长度
- 优化关键词匹配规则

---

## 扩展开发建议

### 1. 添加新数据源
1. 在 `config/settings.yaml` 中添加数据源配置
2. 在爬虫模块中实现对应的数据提取逻辑
3. 如果是静态网页，使用Scrapy
4. 如果是动态网页，使用Playwright

### 2. 优化分类算法
1. 使用机器学习模型替代规则引擎
2. 训练自己的分类模型
3. 接入LLM进行智能分类
4. 添加人工审核和反馈机制

### 3. 提升摘要质量
1. 接入LLM生成高质量摘要
2. 使用GLM-4或GPT-4
3. 优化Prompt模板
4. 添加关键信息提取和结构化展示

### 4. 增强PDF功能
1. 添加图片支持
2. 支持图表生成
3. 添加超链接
4. 支持多主题样式

### 5. 定时任务
1. 使用APScheduler实现定时运行
2. 添加邮件通知功能
3. 支持多种运行频率（每日、每周、每月）
4. 添加运行历史记录

---

## 版本历史

### v1.0.0 (2025-01-06)
- 初始版本发布
- 实现基础的爬虫、处理、PDF生成功能
- 支持六大栏目分类
- 支持中英文混合内容处理

### v2.1.0 (2026-01-07)
- 新增微信公众号数据源
- 实现模拟数据生成功能
- 改进分类算法（关键词评分系统）
- 增强去重功能
- 添加质量评分系统

### v2.2.0 (2026-01-07)
- 新增国外文章中英文双语呈现功能
- 实现文章摘要扩展（≥500字）
- 优化PDF排版布局
- 提升数据质量和完整性
- 完善文档和代码注释

---

## 许可证

MIT License

---

## 联系方式

如有问题或建议，请提交Issue或PullRequest。

---

**项目开发完成时间**: 2026年1月7日  
**最新版本**: v2.2.0  
**状态**: 生产就绪 ✅
