# yfinance 完整使用指南

## 📋 概述

本指南介绍如何使用 yfinance 获取 A 股和港股的结构化财务数据，包括资产负债表、利润表、现金流量表等详细财务信息。

## 🎯 核心功能

### 1. 获取的财务数据

**年度财务数据：**
- `income_stmt` - 利润表
- `balance_sheet` - 资产负债表
- `cashflow` - 现金流量表

**季度财务数据：**
- `quarterly_income_stmt` - 季度利润表
- `quarterly_balance_sheet` - 季度资产负债表
- `quarterly_cashflow` - 季度现金流量表

**其他数据：**
- `earnings` - 收益数据
- `calendar` - 财报日历
- `news` - 相关新闻

### 2. 股票代码格式

| 市场 | 后缀 | 示例 |
|------|------|------|
| 深交所 A 股 | `.SZ` | `000001.SZ` |
| 上交所 A 股 | `.SS` | `600519.SS` |
| 港股 | `.HK` | `01810.HK` |
| 美股 | 无后缀 | `AAPL` |

## 🚀 快速开始

### 方法 1：使用完整下载工具

```bash
python scripts/yfinance_complete_downloader.py
```

**功能：**
- ✅ 下载所有财务报表（年度 + 季度）
- ✅ 自动保存到 CSV
- ✅ 检查 earnings call 新闻
- ✅ 支持批量下载

### 方法 2：使用 Python 代码

```python
import sys
sys.path.insert(0, r'C:\codes\yfinance')

import yfinance as yf

# 获取小米集团数据
ticker = yf.Ticker('01810.HK')

# 获取资产负债表（季度）
balance_sheet = ticker.quarterly_balance_sheet
print(balance_sheet)

# 获取利润表（季度）
income_stmt = ticker.quarterly_income_stmt
print(income_stmt)
```

## 📁 文件结构

```
scripts/
├── yfinance_complete_downloader.py  # 完整下载工具
├── test_yfinance_news.py            # 新闻测试工具
└── download_via_yfinance.py         # 基础下载工具

data/
└── yfinance/
    ├── 01810.HK/                    # 小米集团
    │   ├── company_info.csv
    │   ├── balance_sheet.csv
    │   ├── quarterly_balance_sheet.csv
    │   ├── income_stmt.csv
    │   ├── quarterly_income_stmt.csv
    │   ├── cashflow.csv
    │   └── quarterly_cashflow.csv
    └── 00700.HK/                    # 腾讯控股
```

## 💡 使用示例

### 示例 1：获取资产负债表详细信息

```python
import yfinance as yf

ticker = yf.Ticker('01810.HK')

# 获取季度资产负债表
balance_sheet = ticker.quarterly_balance_sheet

# 显示所有数据
print(balance_sheet)

# 获取特定科目
total_assets = balance_sheet.loc['Total Assets']
print(f"总资产：{total_assets}")

cash = balance_sheet.loc['Cash And Cash Equivalents']
print(f"现金及等价物：{cash}")
```

### 示例 2：获取利润表详细信息

```python
# 获取季度利润表
income_stmt = ticker.quarterly_income_stmt

# 显示所有数据
print(income_stmt)

# 获取特定科目
revenue = income_stmt.loc['Total Revenue']
print(f"总收入：{revenue}")

net_income = income_stmt.loc['Net Income']
print(f"净利润：{net_income}")
```

### 示例 3：检查 Earnings Call 新闻

```python
# 获取新闻
news_list = ticker.news

# 搜索 earnings call 相关
keywords = ['earnings call', 'conference call', '财报电话会议']

for news in news_list:
    title = news.get('title', '')
    if any(keyword in title.lower() for keyword in keywords):
        print(f"找到相关新闻：{title}")
        print(f"链接：{news.get('link', '')}")
```

## 🔍 数据可用性测试

### 测试港股数据

```bash
python scripts/test_yfinance_news.py
# 选择 1: 小米集团（01810.HK）
```

### 测试 A 股数据

```bash
python scripts/test_yfinance_news.py
# 选择 5: 自定义股票代码
# 输入：600519.SS
```

## 📊 数据对比

### yfinance vs IR 网站

| 特性 | yfinance | IR 网站 |
|------|----------|---------|
| 数据格式 | ✅ CSV/Excel | ❌ PDF |
| 数据结构 | ✅ 结构化 | ❌ 非结构化 |
| 更新频率 | ✅ 实时 | ⚠️ 手动 |
| 数据范围 | ⚠️ 依赖覆盖 | ✅ 所有公司 |
| 使用难度 | ✅ 简单 | ⚠️ 需配置 |
| 电话会议 | ❌ 无 | ✅ 有记录 |

### 推荐方案

**使用 yfinance：**
- ✅ 需要结构化数据进行量化分析
- ✅ 快速获取财务指标
- ✅ 程序化访问

**使用 IR 网站：**
- ✅ 需要原始 PDF 文件
- ✅ 阅读完整财报
- ✅ 获取官方正式文件

## ⚠️ 注意事项

### 1. 数据覆盖

- **港股**：数据质量较好，覆盖大部分公司
- **A 股**：部分公司数据可能不完整
- **建议**：先测试目标股票的数据可用性

### 2. 数据延迟

- yfinance 数据可能有 1-2 天延迟
- 财报发布后可能需要等待更新

### 3. 股票代码

- 确保使用正确的后缀（.SZ/.SS/.HK）
- 代码格式错误会导致获取失败

## 🎯 最佳实践

### 1. 批量下载前先测试

```python
# 先测试单只股票
ticker = yf.Ticker('01810.HK')
balance = ticker.quarterly_balance_sheet

if balance is not None and not balance.empty:
    print("✓ 数据可用")
    # 然后批量下载
```

### 2. 错误处理

```python
try:
    ticker = yf.Ticker(symbol)
    data = ticker.quarterly_balance_sheet
    
    if data is None or data.empty:
        print(f"❌ {symbol}: 无数据")
    else:
        print(f"✓ {symbol}: {len(data.columns)} 期数据")
except Exception as e:
    print(f"❌ {symbol}: 获取失败 - {e}")
```

### 3. 数据保存

```python
# 保存到 CSV（推荐）
data.to_csv('balance_sheet.csv', encoding='utf-8-sig')

# 保存到 Excel（方便查看）
data.to_excel('balance_sheet.xlsx')

# 保存到 Parquet（高效存储）
data.to_parquet('balance_sheet.parquet')
```

## 📈 实战案例

### 案例：分析小米集团财务状况

```python
import yfinance as yf
import pandas as pd

# 获取数据
ticker = yf.Ticker('01810.HK')

# 获取最近 4 个季度的资产负债表
balance_sheet = ticker.quarterly_balance_sheet

# 分析关键指标
print("总资产变化:")
print(balance_sheet.loc['Total Assets'].head(4))

print("\n现金及等价物:")
print(balance_sheet.loc['Cash And Cash Equivalents'].head(4))

print("\n总负债:")
print(balance_sheet.loc['Total Liabilities Net Minority Interest'].head(4))
```

## 🔗 相关资源

- yfinance 官方文档：https://github.com/ranaroussi/yfinance
- 港交所披露易：https://www.hkexnews.hk/index_c.htm
- 上交所投资者关系：http://www.sse.com.cn/investor/
- 深交所投资者关系：http://www.szse.cn/investor/

## 📞 故障排查

### 问题 1：获取不到数据

**可能原因：**
- 股票代码格式错误
- yfinance 未覆盖该股票
- 网络连接问题

**解决方案：**
1. 检查股票代码格式（.SZ/.SS/.HK）
2. 尝试其他数据源
3. 检查网络连接

### 问题 2：数据不完整

**可能原因：**
- 公司财报披露不完整
- yfinance 数据源问题

**解决方案：**
1. 使用 IR 网站下载官方 PDF
2. 尝试其他财经数据 API

## 🎓 下一步

1. **测试目标股票**：先测试小米集团等目标股票
2. **批量下载**：确认数据可用后批量下载
3. **数据分析**：使用 pandas 进行财务分析
4. **可视化**：使用 matplotlib 绘制财务图表
