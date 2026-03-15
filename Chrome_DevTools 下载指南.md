# Chrome DevTools 下载港股 PDF 指南

## 概述

本指南教您如何使用 Chrome DevTools 捕获网络请求，并批量下载港股公告 PDF。

## 准备工作

1. 打开 Google Chrome 浏览器
2. 按 `F12` 打开开发者工具
3. 切换到 **Network（网络）** 标签

## 步骤一：捕获 PDF 请求

### 1.1 访问港交所网站

```
https://www.hkexnews.hk/index_c.htm
```

### 1.2 搜索股票

1. 在搜索框输入股票代码：`01810`（小米集团）
2. 选择日期范围
3. 点击查询

### 1.3 查看 Network 标签

在 Network 标签中，您会看到很多请求。我们需要找到：

- **公告列表 API**：返回 JSON 数据，包含 PDF 链接
- **PDF 文件请求**：实际的 PDF 文件下载

### 1.4 筛选请求

在 Network 标签的过滤器中：
- 点击 **XHR** 或 **Fetch**（查找 API 请求）
- 或在搜索框输入 `.pdf`（查找 PDF 文件）

## 步骤二：复制 cURL 命令

### 2.1 找到正确的请求

找到返回公告列表的 API 请求（通常是 JSON 响应）

### 2.2 复制 cURL

1. **右键点击**该请求
2. 选择 **Copy（复制）**
3. 选择 **Copy as cURL**

### 2.3 保存 cURL 命令

1. 打开记事本
2. 粘贴 cURL 命令
3. 保存为 `request.curl`

## 步骤三：提取配置

### 方法 A：使用提取工具（推荐）

```bash
python scripts/extract_devtools_config.py
```

然后：
1. 输入 cURL 文件路径，或直接粘贴 cURL 命令
2. 工具会自动生成 Python 配置代码
3. 保存到 `devtools_config.py`

### 方法 B：手动复制

1. 从 cURL 命令中提取：
   - **URL**：请求的完整 URL
   - **Headers**：所有 `-H` 参数
   - **Cookies**：Cookie 字段

2. 粘贴到 `scripts/download_from_devtools.py` 中对应的变量

## 步骤四：配置下载脚本

编辑 `scripts/download_from_devtools.py`：

```python
# 1. 配置 API URL
API_URL = "从 DevTools 复制的完整 URL"

# 2. 配置 Headers
HEADERS = {
    "User-Agent": "从 DevTools 复制",
    "Accept": "从 DevTools 复制",
    # ... 其他 headers
}

# 3. 配置 Cookies（如果需要）
COOKIES = {
    # 从 DevTools 复制
}

# 4. 配置下载参数
STOCK_CODE = "01810"  # 股票代码
START_DATE = "2023-01-01"
END_DATE = "2024-12-31"
```

## 步骤五：运行下载

```bash
python scripts/download_from_devtools.py
```

## 常见问题

### Q1: 找不到 API 请求怎么办？

**解决：**
1. 确保 Network 标签在操作前已经打开
2. 刷新页面重新操作
3. 使用过滤器筛选 XHR 或 Fetch 请求
4. 查找返回 JSON 数据的请求

### Q2: 响应中没有 PDF 链接？

**解决：**
1. 检查 JSON 数据结构
2. 可能需要先获取公告列表，再获取每个公告的详情
3. PDF 链接可能在嵌套的对象中

### Q3: 下载时出现 403 错误？

**解决：**
1. 检查 Headers 是否完整
2. 检查 Cookies 是否过期
3. 可能需要更新 Referer 或 Origin 字段

### Q4: 如何知道 JSON 中的字段名？

**解决：**
1. 在 Network 标签中点击该请求
2. 切换到 **Response（响应）** 标签
3. 查看 JSON 数据结构
4. 找到 PDF URL 的字段名（如 `pdfUrl`, `documentUrl` 等）

## 高级技巧

### 技巧 1：直接下载单个 PDF

如果只需要下载几个 PDF：

1. 在 Network 标签中找到 PDF 请求
2. 右键 -> **Open in new tab**
3. 浏览器会自动下载

### 技巧 2：批量下载所有 PDF

1. 找到返回所有公告的 API
2. 使用脚本批量提取所有 PDF 链接
3. 循环下载

### 技巧 3：使用浏览器扩展

安装批量下载扩展：
- **DownThemAll!**
- **Chrono Download Manager**

然后：
1. 在 Network 标签中过滤 `.pdf`
2. 使用扩展批量选择并下载

## 示例配置

以下是示例配置（需要根据实际情况修改）：

```python
# devtools_config.py

API_URL = "https://www.hkexnews.hk/listedco/listconews/sehk/mtgws/listedcoapi/api/search"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://www.hkexnews.hk/index_c.htm",
}

COOKIES = {
    # 从 DevTools 复制实际的 Cookie
}
```

## 文件结构

```
data/
└── hk_share/
    └── announcements/
        └── 01810/
            └── PDF_DevTools/
                ├── 2024-03-20_小米集团 2023 年年度报告.pdf
                ├── 2023-08-29_小米集团 2023 年中期报告.pdf
                └── ...
```

## 相关脚本

- `scripts/download_from_devtools.py` - 主下载脚本
- `scripts/extract_devtools_config.py` - 配置提取工具
- `scripts/download_auto.py` - 自动化下载（备选方案）

## 需要帮助？

如果遇到问题：
1. 检查 Chrome DevTools 中的实际请求
2. 确保复制了完整的 cURL 命令
3. 验证 Headers 和 Cookies 是否正确
4. 查看错误日志获取详细信息
