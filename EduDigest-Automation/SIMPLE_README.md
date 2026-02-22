# EduDigest-Automation 简化版使用说明

## 📋 项目简介

这是 EduDigest-Automation 的简化版本，使用更简单的依赖库实现核心功能，适合在Python环境不完整的情况下运行。

## ⚡ 快速开始

### 1. 安装依赖

```bash
# 进入项目目录
cd c:/Users/Administrator/CodeBuddy/20260106104955/EduDigest-Automation

# 安装简化版依赖包
pip install -r requirements_simple.txt
```

### 2. 运行程序

```bash
# 运行简化版主程序
python simple_main.py
```

## 📂 输出文件

运行成功后，将在以下位置生成文件：

- `data/raw_data.json` - 原始抓取数据（模拟数据）
- `data/structured_report.json` - 结构化处理后的数据
- `output/报告_YYYYMMDD_HHMMSS.pdf` - 最终生成的PDF报告
- `logs/simple_app.log` - 运行日志

## 🎯 功能说明

### 简化版 vs 完整版

| 功能 | 完整版 | 简化版 |
|------|--------|--------|
| 爬虫 | Playwright + Scrapy | requests + 模拟数据 |
| AI处理 | GLM-4.7 API | 规则引擎 |
| PDF生成 | WeasyPrint | ReportLab |
| 网页抓取 | 真实网站抓取 | 模拟数据演示 |
| 翻译 | GLM-4.7 自动翻译 | 保留原文 |

### 当前功能

✅ **数据抓取**
- 使用模拟数据演示多源数据结构
- 支持教育部、发改委、人民网、THE、UNESCO等数据源
- 自动过滤和去重

✅ **智能分类**
- 自动将文章分类到六大栏目：
  1. 最新政策速递
  2. 产教融合实践案例
  3. 研究与媒体观察
  4. 国外职业教育动态
  5. 国外典型案例与经验
  6. 研究与趋势分析

✅ **内容处理**
- 生成文章摘要
- 提取关键信息
- 生成参考文献列表

✅ **PDF生成**
- 专业封面设计
- 自动生成目录
- 分栏排版
- 页眉页脚和页码
- 参考文献列表
- 好文导读板块

## 🔧 故障排查

### 问题1：缺少依赖包

**错误信息**: `ModuleNotFoundError: No module named 'xxx'`

**解决方法**:
```bash
pip install -r requirements_simple.txt
```

### 问题2：PDF生成失败

**错误信息**: PDF生成相关错误

**可能原因**:
- ReportLab未正确安装
- 系统缺少中文字体

**解决方法**:
```bash
# 重新安装 ReportLab
pip install --upgrade reportlab

# 检查中文字体
# Windows 系统通常自动使用 SimHei 字体
# 如果仍然失败，程序会使用英文字体（部分中文可能显示为方框）
```

### 问题3：权限错误

**错误信息**: `PermissionError` 或 `Access denied`

**解决方法**:
- 以管理员身份运行命令提示符
- 检查输出目录是否有写权限

## 📊 自定义配置

### 修改时间范围

编辑 `config/settings.yaml`:

```yaml
crawler:
  days_back: 36  # 从今天往前推多少天
```

### 添加关键词

编辑 `config/settings.yaml`:

```yaml
crawler:
  keywords:
    - 职业教育
    - 产教融合
    - 技能培训
    - 数字化转型
    - 添加新关键词...
```

### 修改数据源

编辑 `config/settings.yaml`:

```yaml
crawler:
  sources:
    - name: "新增数据源"
      url: "https://example.com"
      type: "general"
```

## 🎨 输出样式

PDF报告包含以下样式：
- **封面**: 淡蓝色标题，包含期数和发布日期
- **目录**: 自动生成，包含页码
- **正文**:
  - 栏目标题使用蓝色加粗字体
  - 文章标题使用二级标题样式
  - 摘要使用灰色小字，两端对齐
  - 来源信息使用灰色标注
- **页眉**: 包含报告标题和日期
- **页脚**: 页码居中显示

## 📈 升级到完整版

当您的Python环境配置完整后，可以升级到完整版：

```bash
# 安装完整版依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 配置 GLM API Key
# 编辑 .env 文件，添加:
# GLM_API_KEY=your_api_key_here

# 运行完整版
python main.py
```

完整版特性：
- ✅ 真实网页抓取（而非模拟数据）
- ✅ GLM-4.7 智能摘要和翻译
- ✅ 更美观的 WeasyPrint PDF 排版
- ✅ 支持动态网页抓取

## 💡 使用建议

1. **首次运行**: 建议先运行简化版，了解系统功能
2. **测试环境**: 简化版适合快速测试和演示
3. **生产环境**: 正式使用时建议升级到完整版
4. **数据质量**: 简化版使用模拟数据，完整版抓取真实数据

## 📝 注意事项

- 简化版的英文文章不会自动翻译，会保留原文
- 模拟数据仅用于演示功能，不代表真实内容
- PDF中文字体依赖系统字体，Windows通常自动识别

## 🆘 获取帮助

如遇问题：
1. 查看日志文件: `logs/simple_app.log`
2. 检查错误信息，参考故障排查部分
3. 确认所有依赖包已正确安装

---

祝您使用愉快！🎉
