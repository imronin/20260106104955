# EduDigest-Automation

全球职业教育动态自动报告生成系统

## 项目简介

EduDigest-Automation 是一个全流程自动化的职业教育动态报告生成系统，能够从多源网站抓取职业教育相关信息，利用大语言模型进行智能摘要和分类，最终生成排版精美的专业 PDF 简报。

## 功能特性

- **多源智能爬虫**：支持国内（教育部、发改委、人民网等）和国际（THE、UNESCO、OECD 等）多个数据源的自动抓取
- **智能内容加工**：集成 GLM-4.7，实现自动文本摘要、关键信息提取、内容分类与去重
- **专业 PDF 排版**：仿照《全球职业教育动态》版式设计，自动生成包含封面、目录、六大栏目内容的 PDF 报告
- **全流程自动化**：一键执行从数据抓取到报告生成的完整链路

## 技术栈

- **爬虫引擎**：Playwright + Scrapy
- **AI 处理**：LangChain + GLM-4.7
- **PDF 生成**：WeasyPrint + Jinja2
- **数据处理**：Pandas + BeautifulSoup

## 项目结构

```
EduDigest-Automation/
├── config/                 # 配置文件目录
│   ├── settings.yaml      # 全局配置
│   ├── prompts.yaml       # AI 提示词模板
│   └── .env.example       # 环境变量示例
├── crawlers/              # 爬虫模块
│   ├── __init__.py
│   ├── base_crawler.py    # 爬虫基类
│   ├── scrapy_crawler.py  # Scrapy 爬虫实现
│   ├── playwright_crawler.py  # Playwright 爬虫实现
│   └── crawler_manager.py # 爬虫管理器
├── processors/            # AI 处理模块
│   ├── __init__.py
│   ├── glm_client.py      # GLM API 客户端
│   ├── content_processor.py  # 内容处理器
│   └── processor_manager.py  # 处理器管理器
├── generators/            # PDF 生成模块
│   ├── __init__.py
│   ├── templates/         # Jinja2 HTML 模板
│   │   ├── cover.html    # 封面模板
│   │   ├── toc.html      # 目录模板
│   │   └── content.html  # 内容模板
│   ├── styles/            # CSS 样式文件
│   │   └── report.css    # 报告样式
│   ├── pdf_generator.py   # PDF 生成器
│   └── generator_manager.py  # 生成器管理器
├── utils/                 # 工具模块
│   ├── __init__.py
│   ├── config_loader.py  # 配置加载器
│   ├── logger.py         # 日志工具
│   └── data_models.py    # 数据模型
├── data/                  # 数据存储目录
├── output/                # PDF 输出目录
├── logs/                  # 日志目录
├── main.py               # 程序入口
├── requirements.txt      # 依赖列表
└── README.md            # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium
```

### 2. 配置环境变量

```bash
# 复制环境变量示例文件
cp config/.env.example .env

# 编辑 .env 文件，填入你的 GLM API Key
GLM_API_KEY=your_api_key_here
```

### 3. 配置数据源

编辑 `config/settings.yaml`，根据需要：
- 调整时间范围（`time_range`）
- 修改搜索关键词（`keywords`）
- 启用/禁用数据源（`data_sources`）

### 4. 运行程序

```bash
# 执行完整的报告生成流程
python main.py

# 或者单独执行某个步骤
python main.py --step crawler    # 仅运行爬虫
python main.py --step processor  # 仅运行 AI 处理
python main.py --step generator  # 仅生成 PDF

# 使用详细日志模式
python main.py --verbose
```

## 配置说明

### settings.yaml 主要配置项

- **time_range**: 设置抓取的时间范围（默认：2025-12-01 到 2026-01-06）
- **keywords**: 搜索关键词列表
- **data_sources**: 配置各个数据源的 URL 和启用状态
  - domestic: 国内数据源（教育部、发改委、人民网）
  - international: 国际数据源（THE、UNESCO、OECD）
- **ai**: GLM API 配置
- **pdf**: PDF 输出和样式配置
- **report**: 报告的基本信息（标题、期数等）

### prompts.yaml AI 提示词模板

包含以下 AI 任务的提示词模板：
- 内容分类：将文章归类到六大栏目
- 文章摘要：生成 300-500 字深度摘要
- 中英文翻译：专业术语翻译
- 关键信息提取：提取政策、数据、机构等
- 参考文献格式化：生成标准引用格式

## 数据流程

1. **配置加载** → 读取 settings.yaml 和环境变量
2. **数据抓取** → 爬虫从各数据源抓取文章
3. **数据清洗** → 去重、过滤、格式化
4. **AI 处理** → 摘要、分类、翻译、提取关键信息
5. **数据结构化** → 生成 structured_report.json
6. **PDF 生成** → 渲染 HTML 模板 → 转换为 PDF

## 输出说明

- **data/raw_data.json**: 原始抓取数据
- **data/structured_report.json**: 结构化处理后的报告数据
- **output/报告_*.pdf**: 最终生成的 PDF 报告

## 六大栏目说明

1. **最新政策速递** - 国内政府发布的政策文件、通知意见等
2. **产教融合实践案例** - 校企合作、产教融合的具体实践案例
3. **研究与媒体观察** - 学术评论、媒体深度报道、研究分析
4. **国外职业教育动态** - 国外职业教育政策、新闻动态
5. **国外典型案例与经验** - 国外办学模式、成功经验的深度挖掘
6. **研究与趋势分析** - 宏观报告、数据预测、趋势分析

## 日志查看

程序运行日志保存在 `logs/app.log`，可通过以下方式查看：

```bash
# 实时查看日志
tail -f logs/app.log

# 查看错误日志
grep ERROR logs/app.log
```

## 常见问题

### 1. 爬虫抓取失败
- 检查网络连接
- 查看 `logs/app.log` 中的错误信息
- 可能需要调整 `crawler.request_delay` 避免被反爬
- 某些网站可能需要根据实际情况调整爬虫解析逻辑

### 2. AI 处理超时
- 检查 GLM API Key 是否正确
- 调整 `ai.timeout` 和 `ai.max_tokens` 配置
- 考虑减少批量处理的文章数量

### 3. PDF 生成失败
- 确保已安装 WeasyPrint 依赖
- 检查 HTML 模板语法是否正确
- 确保中文字体文件已正确配置

### 4. 中文显示问题
- 确保 `generators/fonts/` 目录下有中文字体文件
- 或者使用系统默认字体

## 开发说明

### 添加新的数据源

1. 在 `config/settings.yaml` 的 `data_sources` 中添加新数据源配置
2. 在 `crawlers/` 目录中创建对应的爬虫类
3. 实现数据提取逻辑，返回统一的数据格式

### 修改 AI 提示词

编辑 `config/prompts.yaml` 中的对应模板，无需修改代码。

### 自定义 PDF 样式

编辑 `generators/styles/report.css` 和 `generators/templates/` 中的 HTML 模板。

### 扩展分类规则

在 `settings.yaml` 的 `classification` 部分添加自定义规则。

## 系统要求

- Python 3.8+
- 现代浏览器（Playwright 依赖）
- 8GB+ RAM（推荐）
- 稳定的网络连接

## 性能优化建议

1. **并发控制**：调整 `crawler.concurrent_requests` 以平衡速度和稳定性
2. **缓存机制**：启用爬虫缓存避免重复请求
3. **批处理**：AI 处理时可调整批次大小
4. **增量更新**：定期运行时可以利用时间范围实现增量更新

## 安全注意事项

1. **API Key 保护**：不要将 `.env` 文件提交到版本控制
2. **数据隐私**：抓取的数据仅用于报告生成，不得用于其他用途
3. **爬虫礼仪**：遵守网站的 robots.txt 规则，设置合理的请求延迟

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

## 更新日志

### v1.0.0 (2026-01-06)
- 初始版本发布
- 实现完整的爬虫、AI 处理、PDF 生成流程
- 支持六大栏目分类
- 支持中英文混合内容处理
