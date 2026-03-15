# 投资者关系网站财报下载指南

## 📖 概述

本工具通过上市公司官网的投资者关系（Investor Relations）页面批量下载财报 PDF。

**优势：**
- ✅ 直接获取官方财报
- ✅ 无需复杂的 Cookie 管理
- ✅ URL 规则相对固定
- ✅ 数据质量更高

## 🚀 快速开始

### 步骤 1：查找投资者关系网站

```bash
python scripts/find_ir_urls.py
```

**功能：**
- 自动搜索公司的投资者关系网站
- 保存到 `config/ir_map.json`
- 支持港股和 A 股

**示例输出：**
```
正在搜索：小米集团 (01810)
  搜索：小米集团 investor relations
  ✓ 找到：https://ir.mi.com
```

### 步骤 2：下载财报

```bash
python scripts/download_from_ir.py
```

**功能：**
- 从 IR 网站下载财报 PDF
- 保存到 `data/ir_downloads/{股票代码}/`
- 支持单家和批量下载

## 📋 详细使用

### 查找 IR 网站

#### 使用预设列表

```bash
python scripts/find_ir_urls.py
```

选择：
1. 港股示例（5 家公司）
2. A 股示例（5 家公司）
3. 全部（10 家公司）
4. 自定义

#### 自定义公司列表

编辑 `scripts/find_ir_urls.py`，添加公司：

```python
HK_STOCKS = [
    ("01810", "小米集团"),
    ("00700", "腾讯控股"),
    ("09988", "阿里巴巴"),
    # 添加更多...
]
```

### 下载财报

#### 模式 1：单家公司

```bash
python scripts/download_from_ir.py
# 选择 1
# 输入股票代码：01810
```

#### 模式 2：批量下载

```bash
python scripts/download_from_ir.py
# 选择 2
# 自动从 ir_map.json 加载所有公司
```

#### 模式 3：自定义列表

```bash
python scripts/download_from_ir.py
# 选择 3
# 输入股票代码（每行一个）
```

## 📁 文件结构

```
c:\codes\fin\
├── scripts/
│   ├── find_ir_urls.py          # 查找 IR 网站
│   └── download_from_ir.py      # 下载财报
├── config/
│   └── ir_map.json              # IR 网站映射表
└── data/
    └── ir_downloads/
        ├── 01810/               # 小米集团财报
        │   ├── 小米集团_2023 年报.pdf
        │   └── 小米集团_2024 中报.pdf
        └── 00700/               # 腾讯控股财报
```

## 🔧 高级配置

### 修改保存目录

编辑 `scripts/download_from_ir.py`：

```python
SAVE_DIR = Path(r"C:\codes\fin\data\ir_downloads")
# 修改为其他路径
```

### 修改下载数量

在下载时输入数量，或编辑默认值：

```python
def download_from_ir(stock_code: str, max_downloads: int = 10):
    # 修改 max_downloads 默认值
```

### 添加更多搜索查询

编辑 `scripts/find_ir_urls.py`：

```python
search_queries = [
    f"{company_name} investor relations",
    f"{company_name} 投资者关系",
    f"{company_name} Investor Relations",
    f"{stock_code} investor relations",
    f"ir.{company_name}.com",
    # 添加更多查询...
]
```

## 💡 常见问题

### Q: 找不到某些公司的 IR 网站？

**A:** 可能的原因：
1. 公司没有专门的 IR 网站
2. IR 网站在官网的子目录下（如 `xxx.com/investor`）
3. 搜索关键词不匹配

**解决方案：**
- 手动查找后添加到 `config/ir_map.json`
- 修改搜索查询添加更多关键词

### Q: 下载失败？

**A:** 检查：
1. 网络连接是否正常
2. IR 网站是否可访问
3. PDF 链接是否有效

**解决方案：**
- 手动访问 IR 网站确认
- 查看错误信息
- 尝试修改 User-Agent

### Q: 如何添加更多公司？

**A:** 三种方式：
1. 运行 `find_ir_urls.py` 时选择"自定义"
2. 直接编辑 `config/ir_map.json`
3. 在 `download_from_ir.py` 中使用自定义列表

## 📊 示例：下载小米集团财报

### 1. 查找 IR 网站

```bash
python scripts/find_ir_urls.py
# 选择 1（港股示例）
# 等待搜索完成
```

输出：
```
[1/5] 搜索进度...

正在搜索：小米集团 (01810)
  搜索：小米集团 investor relations
  ✓ 找到：https://ir.mi.com
```

### 2. 下载财报

```bash
python scripts/download_from_ir.py
# 选择 1
# 输入：01810
# 确认下载
```

输出：
```
======================================================================
下载财报：01810
======================================================================
投资者关系网站：https://ir.mi.com
  正在分析首页：https://ir.mi.com
  找到财报页面：https://ir.mi.com/financial-reports

正在分析页面：https://ir.mi.com/financial-reports
  ✓ 找到 15 个 PDF 文件

前 10 个 PDF 预览:
  1. 2023 年度报告
  2. 2023 中期报告
  3. 2022 年度报告
  ...

确认下载 10 个 PDF 文件？(y/n): y

📥 开始下载...

下载：2023 年度报告
URL: https://ir.mi.com/reports/2023/annual-report.pdf
✓ 已保存：01810_2023 年度报告.pdf (15.23 MB)
```

## 🎯 批量下载港股通成分股

### 1. 准备股票列表

创建 `config/hk_connect_stocks.txt`：

```
01810,小米集团
00700,腾讯控股
09988,阿里巴巴
03690,美团
...
```

### 2. 查找 IR 网站

修改 `scripts/find_ir_urls.py`：

```python
def load_custom_stocks(filepath):
    stocks = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 2:
                stocks.append((parts[0], parts[1]))
    return stocks

# 在 main() 中
if choice == '5':  # 添加新选项
    stocks = load_custom_stocks('config/hk_connect_stocks.txt')
```

### 3. 批量查找和下载

```bash
# 查找 IR 网站
python scripts/find_ir_urls.py
# 选择自定义列表

# 下载财报
python scripts/download_from_ir.py
# 选择批量下载
```

## 📝 下一步

1. **完善 IR 映射表**：添加更多公司的 IR 网站
2. **优化搜索算法**：提高 IR 网站查找准确率
3. **支持更多数据源**：如港交所、上交所官网
4. **添加财报解析**：提取财报中的财务数据

## 🔗 相关资源

- 港交所披露易：https://www.hkexnews.hk/index_c.htm
- 上交所投资者关系：http://www.sse.com.cn/investor/
- 深交所投资者关系：http://www.szse.cn/investor/
