# Python 环境配置指南

## 问题说明

您当前使用的是 Windows Store 版本的 Python（位于 `C:\Users\Administrator\AppData\Local\Microsoft\WindowsApps\python.exe`），这个版本：
- ❌ 不包含 `pip` 包管理工具
- ❌ 无法安装第三方库（requests, reportlab等）
- ❌ 无法运行需要依赖包的 Python 项目

## 解决方案

### 方案A：安装完整版 Python（推荐）

#### 步骤1：下载 Python

1. 访问官网：https://www.python.org/downloads/
2. 下载最新稳定版（推荐 Python 3.10 或 3.11）
3. 选择 "Windows installer (64-bit)"

#### 步骤2：安装 Python

1. 运行下载的安装程序
2. **重要**：勾选 "Add Python to PATH"
3. 点击 "Install Now"

#### 步骤3：验证安装

打开新的命令提示符窗口，执行：

```bash
python --version
pip --version
```

应该看到类似输出：
```
Python 3.11.0
pip 23.0.1
```

#### 步骤4：运行项目

```bash
cd c:/Users/Administrator/CodeBuddy/20260106104955/EduDigest-Automation
pip install -r requirements_simple.txt
python simple_main.py
```

---

### 方案B：使用便携版 Python

1. 下载便携版 Python（无需安装）
2. 解压到目录，如 `C:\Python311`
3. 使用完整路径运行：

```bash
C:\Python311\python.exe -m pip install -r requirements_simple.txt
C:\Python311\python.exe simple_main.py
```

---

### 方案C：使用 Conda（推荐数据科学用户）

如果您有 Anaconda 或 Miniconda：

```bash
# 创建新环境
conda create -n edudigest python=3.10

# 激活环境
conda activate edudigest

# 安装依赖
cd c:/Users/Administrator/CodeBuddy/20260106104955/EduDigest-Automation
pip install -r requirements_simple.txt

# 运行项目
python simple_main.py
```

---

## 快速检查命令

执行以下命令检查 Python 环境：

```bash
# 检查 Python 位置
where python

# 检查 Python 版本
python --version

# 检查 pip 是否可用
pip --version

# 如果提示找不到 pip，说明需要安装完整版 Python
```

## 当前环境状态

✅ 项目结构：已创建
✅ 代码文件：已创建
❌ Python 环境：需要安装完整版
❌ 依赖包：待安装

## 下一步操作

1. **安装完整版 Python**（按上述方案A操作）
2. **重新打开命令提示符**（重要！）
3. **运行项目**：

```bash
cd c:/Users/Administrator/CodeBuddy/20260106104955/EduDigest-Automation
pip install -r requirements_simple.txt
python simple_main.py
```

## 如果已安装 Python 但仍然失败

可能是 PATH 环境变量问题：

1. 检查是否有多个 Python：
   ```bash
   where python
   ```

2. 如果输出包含 WindowsApps 路径：
   - 打开"环境变量"设置
   - 在"系统变量"中找到 Path
   - 将完整版 Python 的路径移到最前面
   - 重新打开命令提示符

3. 或使用完整路径指定 Python：
   ```bash
   C:\Python311\python.exe simple_main.py
   ```

---

## 联系支持

如果遇到问题，请提供以下信息：

1. `where python` 的输出
2. `python --version` 的输出
3. 尝试安装依赖时的完整错误信息
