# 快速开始：使用 Chrome DevTools 下载 PDF

## 5 分钟快速配置

### 步骤 1：打开 DevTools（30 秒）

1. 打开 Chrome 浏览器
2. 访问：https://www.hkexnews.hk/index_c.htm
3. 按 `F12` 打开开发者工具
4. 切换到 **Network** 标签

### 步骤 2：搜索股票（1 分钟）

1. 在搜索框输入：`01810`
2. 选择日期范围（例如：2023-01-01 到 2024-12-31）
3. 点击查询
4. 在 Network 标签中查看出现的请求

### 步骤 3：找到 API 请求（1 分钟）

在 Network 标签中：
1. 点击 **XHR** 或 **Fetch** 过滤器
2. 找到返回 JSON 数据的请求（通常是公告列表）
3. 点击该请求查看详细信息

### 步骤 4：复制 cURL（30 秒）

1. **右键点击**该请求
2. 选择 **Copy** → **Copy as cURL**

### 步骤 5：提取配置（1 分钟）

运行提取工具：

```bash
python scripts/extract_devtools_config.py
```

- 输入 cURL 文件路径，或
- 直接粘贴 cURL 命令

工具会生成 Python 配置代码。

### 步骤 6：保存配置（30 秒）

将生成的配置保存到 `devtools_config.py`：

```python
API_URL = "生成的 URL"
HEADERS = {
    # 生成的 headers
}
COOKIES = {
    # 生成的 cookies
}
```

### 步骤 7：开始下载（30 秒）

```bash
python scripts/download_from_devtools.py
```

输入 `y` 确认下载。

## 完成！

PDF 文件会保存到：
```
C:\codes\fin\data\hk_share\announcements\01810\PDF_DevTools\
```

## 总计：约 5 分钟

## 下次使用

下次只需要：
```bash
python scripts/download_from_devtools.py
```

## 遇到问题？

查看详细指南：`Chrome_DevTools 下载指南.md`

## 快捷命令

```bash
# 提取配置
python scripts/extract_devtools_config.py

# 下载 PDF
python scripts/download_from_devtools.py

# 查看已下载的 PDF
dir data\hk_share\announcements\01810\PDF_DevTools\*.pdf
```
