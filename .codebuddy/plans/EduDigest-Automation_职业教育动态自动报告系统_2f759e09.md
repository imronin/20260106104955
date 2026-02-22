---
name: EduDigest-Automation 职业教育动态自动报告系统
overview: 开发一个完整的 Python 自动化系统，实现从多源网站抓取职业教育信息、利用 GLM-4.7 进行智能摘要分类、自动生成专业排版 PDF 简报的全流程自动化。包含爬虫、AI 处理、PDF 排版三大核心模块。
todos:
  - id: init-project
    content: 初始化项目目录结构与基础配置文件
    status: completed
  - id: dev-crawler
    content: 基于 Playwright 和 Scrapy 开发多源数据爬虫模块
    status: completed
    dependencies:
      - init-project
  - id: integrate-ai
    content: 集成 LangChain 与 GLM-4.7 API，实现摘要与分类逻辑
    status: completed
    dependencies:
      - dev-crawler
  - id: create-templates
    content: 使用 WeasyPrint 与 Jinja2 创建 PDF 生成模块及排版模板
    status: completed
    dependencies:
      - integrate-ai
  - id: assemble-pipeline
    content: 组装主流程代码，实现端到端自动化报告生成
    status: completed
    dependencies:
      - create-templates
---

## Product Overview

EduDigest-Automation 是一个全流程自动化的职业教育动态报告生成系统，旨在替代人工收集、整理和排版的工作。系统通过自动化爬虫获取多源数据，利用大模型进行智能内容加工，最终生成排版精美的专业 PDF 简报。

## Core Features

- **多源智能爬虫**：基于 Playwright/Scrapy 定制爬取策略，支持动态网页抓取，具备反爬虫机制与异常重试能力，自动提取六大栏目（最新政策速递、产教融合实践案例、研究与媒体观察、国外职业教育动态、国外典型案例与经验、研究与趋势分析）相关内容。
- **智能内容加工**：集成 GLM-4.7 与 LangChain，实现自动文本摘要、关键信息提取、内容分类与去重，确保生成内容的专业性与逻辑性。
- **专业 PDF 排版**：基于 HTML+CSS 模板与 WeasyPrint 引擎，仿照参考样本《全球职业教育动态》的版式设计，自动生成包含封面、目录、分栏内容和封底的 PDF 报告。
- **全流程自动化**：支持一键执行从数据抓取到报告生成的完整链路，提供配置化选项以控制执行频率与数据源。

## 技术栈

- **爬虫引擎**：Playwright (用于动态页面渲染) + Scrapy (用于高并发抓取)
- **AI 处理**：LangChain (编排) + GLM-4.7 API (大模型)
- **PDF 生成**：WeasyPrint (HTML/CSS 转 PDF) + Jinja2 (模板渲染)
- **数据处理**：Pandas (数据清洗) + BeautifulSoup (HTML 解析)
- **任务调度**：APScheduler (定时任务)

## 系统架构

### 系统架构模式

采用分层架构与流水线模式，包含数据获取层、智能处理层和表现层。各模块松耦合，通过中间数据格式（JSON/Markdown）传递信息。

### 架构图

```mermaid
graph TD
    A[配置管理模块] --> B[爬虫调度器]
    B --> C[数据获取层]
    C --> C1[Playwright 动态爬虫]
    C --> C2[Scrapy 静态爬虫]
    C --> C3[数据清洗与去重]
    C3 --> D[智能处理层]
    D --> D1[LangChain 链路编排]
    D --> D2[GLM-4.7 API 调用]
    D --> D3[摘要与分类逻辑]
    D3 --> E[表现层]
    E --> E1[Jinja2 模板渲染]
    E --> E2[HTML/CSS 样式注入]
    E --> E3[WeasyPrint PDF 生成]
```

### 模块划分

- **config_module**：负责读取系统配置（API Key、数据源 URL、输出路径）。
- **crawler_module**：负责执行具体抓取任务，包含 Scrapy Spiders 和 Playwright Page Objects。
- **processor_module**：负责 AI 处理逻辑，封装 LangChain Chains 和 Prompt 模板。
- **generator_module**：负责 PDF 生成，管理 Jinja2 模板和 CSS 样式文件。

### 数据流

配置加载 -> 爬虫调度 -> 原始数据提取 -> 清洗去重 -> AI 摘要分类 -> 结构化数据组装 -> HTML 模板渲染 -> WeasyPrint 转换 -> PDF 输出

## 实现细节

### 目录结构

```
EduDigest-Automation/
├── config/
│   ├── settings.yaml       # 全局配置文件
│   └── prompts.yaml        # AI 提示词模板
├── crawlers/
│   ├── spiders/            # Scrapy 爬虫脚本
│   └── playwright_utils/   # Playwright 辅助工具
├── processors/
│   ├── chains.py           # LangChain 链路定义
│   └── glm_client.py       # GLM-4.7 API 封装
├── generators/
│   ├── templates/          # Jinja2 HTML 模板
│   │   ├── cover.html
│   │   └── content.html
│   └── styles/             # CSS 样式文件
│       └── report.css
├── data/                   # 原始数据与中间结果存储
├── output/                 # 最终生成的 PDF 报告
└── main.py                 # 程序入口
```

### 关键代码结构

**ReportItem 数据结构**：定义了传递给模板的数据实体。

```python
class ReportItem(BaseModel):
    title: str
    category: str  # 对应六大栏目
    summary: str
    source_url: str
    date: str
```

**PDF 生成器接口**：核心生成逻辑。

```python
class ReportGenerator:
    def __init__(self, template_dir: str, css_path: str):
        pass
    
    def render_html(self, items: List[ReportItem]) -> str:
        # 使用 Jinja2 渲染 HTML
        pass
    
    def generate_pdf(self, html_content: str, output_path: str):
        # 使用 WeasyPrint 生成 PDF
        pass
```

### 技术实施计划

1. **爬虫开发**：建立 Scrapy 项目框架，编写针对目标网站的 Spider，集成 Playwright 处理 JavaScript 渲染。
2. **AI 集成**：配置 LangChain 环境，设计 Prompt 以适配 GLM-4.7 的摘要与分类需求，实现批量异步调用。
3. **模板制作**：基于参考样本编写 HTML/CSS 模板，重点处理分栏、页眉页脚及字体嵌入。
4. **管道串联**：编写主控制流，串联数据抓取、处理和生成环节，加入异常处理与日志记录。

### 集成点

- **数据交换**：模块间通过 JSON 文件或内存对象传递 `ReportItem` 列表。
- **外部服务**：通过 HTTPS 调用智谱 AI GLM-4.7 接口。
- **文件依赖**：WeasyPrint 依赖本地字体文件以支持中文显示。

## 技术考量

- **日志记录**：使用 Python logging 模块，按模块划分日志级别与文件存储。
- **性能优化**：爬虫采用异步 IO（asyncio）与并发控制；AI 调用实施速率限制与缓存机制，避免超额消耗 Token。
- **安全措施**：API Key 存储在环境变量或加密配置文件中；对抓取内容进行 XSS 过滤。
- **可扩展性**：采用配置化爬虫策略，新增数据源仅需修改 YAML 配置，无需改写代码；Prompt 模板支持热加载。

## Agent Extensions

### Skill

- **skill-creator**
- Purpose: 指导创建有效的技能定义
- Expected outcome: 确保 GLM-4.7 处理模块的 Prompt 设计合理，能够准确提取摘要并分类内容