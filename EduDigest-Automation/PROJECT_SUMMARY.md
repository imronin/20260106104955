# EduDigest-Automation 项目总览

## 项目完成状态

✅ **所有模块已开发完成**

本项目是一个全流程自动化的职业教育动态报告生成系统，已完成以下核心功能：

## 已实现的功能模块

### 1. 项目架构与配置 ✅
- ✓ 完整的项目目录结构
- ✓ 配置管理系统（`config/settings.yaml`）
- ✓ AI 提示词模板（`config/prompts.yaml`）
- ✓ 环境变量配置（`.env`）
- ✓ 数据模型定义（`utils/data_models.py`）
- ✓ 日志系统（`utils/logger.py`）

### 2. 智能爬虫模块 ✅
- ✓ 基础爬虫抽象类（`crawlers/base_crawler.py`）
- ✓ Scrapy 静态网页爬虫（`crawlers/scrapy_crawler.py`）
  - 教育部官网爬虫（`MoeCrawler`）
  - 发改委官网爬虫（`NdrcCrawler`）
- ✓ Playwright 动态网页爬虫（`crawlers/playwright_crawler.py`）
  - 人民网教育频道爬虫（`PeopleEduCrawler`）
  - Times Higher Education 爬虫（`TheCrawler`）
- ✓ 爬虫管理器（`crawlers/crawler_manager.py`）

### 3. AI 智能处理模块 ✅
- ✓ GLM-4.7 API 客户端（`processors/glm_client.py`）
  - 文章分类功能
  - 智能摘要生成（300-500字）
  - 中英文翻译
  - 关键信息提取
- ✓ 内容处理器（`processors/content_processor.py`）
  - 文章批量处理
  - 参考文献生成
  - 数据结构化
- ✓ 处理器管理器（`processors/processor_manager.py`）

### 4. PDF 生成模块 ✅
- ✓ Jinja2 模板系统
  - 封面模板（`generators/templates/cover.html`）
  - 目录模板（`generators/templates/toc.html`）
  - 内容模板（`generators/templates/content.html`）
- ✓ CSS 样式文件（`generators/styles/report.css`）
  - 专业配色方案（淡蓝色/灰色）
  - 响应式布局
  - 打印优化
- ✓ PDF 生成器（`generators/pdf_generator.py`）
  - 基于 WeasyPrint
  - 支持 HTML 预览
- ✓ 生成器管理器（`generators/generator_manager.py`）

### 5. 主程序与流程集成 ✅
- ✓ 主程序入口（`main.py`）
  - 完整流程自动化
  - 支持分步执行
  - 命令行参数解析
- ✓ 快速启动脚本（`quickstart.py`）
  - 依赖检查
  - 配置验证
  - 环境设置

## 六大栏目分类

系统支持自动将文章分类到以下六大栏目：

1. **最新政策速递** - 国内政府发布的政策文件、通知意见等
2. **产教融合实践案例** - 校企合作、产教融合的具体实践案例
3. **研究与媒体观察** - 学术评论、媒体深度报道、研究分析
4. **国外职业教育动态** - 国外职业教育政策、新闻动态
5. **国外典型案例与经验** - 国外办学模式、成功经验的深度挖掘
6. **研究与趋势分析** - 宏观报告、数据预测、趋势分析

## 数据源支持

### 国内数据源
- 教育部官网（www.moe.gov.cn）
- 国家发改委（www.ndrc.gov.cn）
- 人民网教育频道（edu.people.com.cn）

### 国际数据源
- Times Higher Education (www.timeshighereducation.com)
- UNESCO-UNEVOC (unevoc.unesco.org)
- OECD Education (www.oecd.org/education/)

## 技术栈

- **爬虫引擎**: Playwright + Scrapy
- **AI 处理**: LangChain + GLM-4.7
- **PDF 生成**: WeasyPrint + Jinja2
- **数据处理**: Pandas + BeautifulSoup
- **配置管理**: PyYAML + python-dotenv
- **日志系统**: Python logging

## 使用方法

### 1. 安装依赖
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. 配置环境
```bash
# 编辑 .env 文件，设置 GLM API Key
GLM_API_KEY=your_api_key_here
```

### 3. 运行程序
```bash
# 完整流程
python main.py

# 或使用快速启动脚本检查环境
python quickstart.py
```

## 输出文件

- `data/raw_data.json` - 原始抓取数据
- `data/structured_report.json` - 结构化报告数据
- `output/报告_*.pdf` - 最终生成的 PDF 报告
- `logs/app.log` - 运行日志

## 项目特色

### 1. 模块化设计
- 清晰的模块划分
- 松耦合架构
- 易于扩展和维护

### 2. 配置化驱动
- YAML 配置文件
- 环境变量支持
- 热加载提示词模板

### 3. 智能化处理
- GLM-4.7 深度摘要
- 自动分类识别
- 关键信息提取

### 4. 专业排版
- 仿照官方报告样式
- 自动生成目录
- 规范的参考文献格式

### 5. 完善的错误处理
- 详细的日志记录
- 异常捕获与恢复
- 用户友好的错误提示

## 下一步建议

### 1. 运行前准备
1. 安装所有依赖包
2. 配置 GLM API Key
3. 检查网络连接
4. 确保数据源可访问

### 2. 测试运行
建议先测试单个数据源：
```bash
python main.py --step crawler
```

### 3. 自定义配置
根据实际需求调整：
- `config/settings.yaml` 中的时间范围和关键词
- 启用/禁用特定数据源
- 调整爬虫参数（延迟、并发等）

### 4. 扩展功能
- 添加更多数据源
- 自定义 AI 提示词
- 调整 PDF 样式
- 增加定时任务

## 注意事项

1. **API Key 安全**: 不要将 `.env` 文件提交到版本控制
2. **爬虫礼仪**: 遵守网站的 robots.txt，设置合理的请求延迟
3. **数据隐私**: 抓取的数据仅用于报告生成
4. **网络稳定**: 确保网络连接稳定，避免频繁重试
5. **资源限制**: AI 处理会消耗 API 配额，注意控制调用频率

## 常见问题

### Q: 爬虫抓取不到数据？
A: 检查网络连接、网站是否可访问、是否需要调整解析逻辑

### Q: AI 处理失败？
A: 检查 API Key 是否正确、网络是否正常、配额是否充足

### Q: PDF 生成报错？
A: 检查 WeasyPrint 依赖、中文字体配置、模板语法

### Q: 中文显示异常？
A: 确保系统中已安装中文字体，或在 CSS 中配置字体路径

## 项目文件清单

```
EduDigest-Automation/
├── config/
│   ├── settings.yaml          # 全局配置
│   ├── prompts.yaml           # AI 提示词
│   └── .env.example           # 环境变量示例
├── crawlers/
│   ├── __init__.py
│   ├── base_crawler.py       # 爬虫基类
│   ├── scrapy_crawler.py     # Scrapy 实现
│   ├── playwright_crawler.py  # Playwright 实现
│   └── crawler_manager.py    # 爬虫管理器
├── processors/
│   ├── __init__.py
│   ├── glm_client.py         # GLM 客户端
│   ├── content_processor.py  # 内容处理器
│   └── processor_manager.py  # 处理器管理器
├── generators/
│   ├── __init__.py
│   ├── templates/
│   │   ├── cover.html       # 封面模板
│   │   ├── toc.html         # 目录模板
│   │   └── content.html     # 内容模板
│   ├── styles/
│   │   └── report.css       # 报告样式
│   ├── pdf_generator.py     # PDF 生成器
│   └── generator_manager.py # 生成器管理器
├── utils/
│   ├── __init__.py
│   ├── config_loader.py     # 配置加载器
│   ├── logger.py            # 日志工具
│   └── data_models.py       # 数据模型
├── main.py                  # 主程序入口
├── quickstart.py            # 快速启动脚本
├── requirements.txt         # 依赖列表
├── .env                     # 环境变量
├── .gitignore              # Git 忽略文件
├── README.md               # 项目说明
└── PROJECT_SUMMARY.md      # 项目总览（本文件）
```

## 许可证

MIT License

---

**项目开发完成时间**: 2026-01-06  
**版本**: v1.0.0  
**状态**: 生产就绪 ✅
