# 财报 PDF 分析系统

## 📋 系统概述

本系统用于从本地 PDF 财报中提取财务数据，进行分析并存储，支持企业估值分析和资产质量比较。

## 🏗️ 系统架构

```
src/
├── pdf_parser.py           # PDF 解析模块
├── financial_extractor.py  # 财务数据提取模块
└── financial_analyzer.py   # 财务分析模块

scripts/
└── analyze_financial_reports.py  # 主分析脚本

Financial_Report/            # 存放本地 PDF 财报
├── 25Q1_CN_Announcement.pdf
├── 25Q2 AC_CHN.pdf
└── 25Q3 CN AC.pdf
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 准备 PDF 财报

将 PDF 财报文件放入 `Financial_Report` 目录。

### 3. 运行分析

```bash
# 分析 Financial_Report 目录下的所有 PDF
python scripts/analyze_financial_reports.py

# 指定输入输出目录
python scripts/analyze_financial_reports.py -i Financial_Report -o data/extracted_financials
```

## 📁 输出文件

分析完成后，结果保存在 `data/extracted_financials/` 目录：

| 文件 | 说明 |
|------|------|
| `summary.parquet` / `summary.xlsx` | 汇总数据 |
| `*_income.parquet` | 利润表数据 |
| `*_balance.parquet` | 资产负债表数据 |
| `*_cashflow.parquet` | 现金流量表数据 |
| `analysis_reports.json` | 财务分析报告（含比率、杜邦分析、估值指标） |
| `company_comparison.parquet` | 多公司比较数据 |

## 📊 提取的财务指标

### 利润表指标
- 营业收入 (revenue)
- 营业成本 (cost_of_revenue)
- 毛利润 (gross_profit)
- 营业利润 (operating_profit)
- 净利润 (net_profit)
- 归母净利润 (net_profit_parent)
- 每股收益 (eps)

### 资产负债表指标
- 货币资金 (cash)
- 应收账款 (accounts_receivable)
- 存货 (inventory)
- 固定资产 (fixed_assets)
- 总资产 (total_assets)
- 总负债 (total_liabilities)
- 所有者权益 (total_equity)

### 现金流量表指标
- 经营活动现金流 (operating_cf)
- 投资活动现金流 (investing_cf)
- 筹资活动现金流 (financing_cf)
- 资本开支 (capex)
- 自由现金流 (free_cashflow)

## 📈 分析功能

### 财务比率计算

**盈利能力**：
- 毛利率 (gross_margin)
- 净利率 (net_margin)
- 净资产收益率 (roe)
- 总资产收益率 (roa)

**偿债能力**：
- 流动比率 (current_ratio)
- 速动比率 (quick_ratio)
- 资产负债率 (debt_to_asset)
- 产权比率 (debt_to_equity)

**营运能力**：
- 存货周转率 (inventory_turnover)
- 应收账款周转率 (receivables_turnover)
- 总资产周转率 (asset_turnover)

**现金流**：
- 经营现金流比率 (operating_cf_ratio)
- 自由现金流收益率 (fcf_yield)

### 杜邦分析

将 ROE 拆解为：
- 净利率（盈利能力）
- 总资产周转率（营运效率）
- 权益乘数（财务杠杆）

### 估值指标

- 市盈率 (PE)
- 市净率 (PB)
- 市销率 (PS)
- 企业价值倍数 (EV/EBIT)
- 每股收益 (EPS)
- 每股净资产 (BVPS)

## ⚠️ 注意事项

### PDF 格式要求

本系统支持两种 PDF 格式：

1. **文字型 PDF**：可以直接用 pdfplumber 提取表格
2. **扫描版 PDF**：需要 OCR 识别（需额外安装）

如果自动提取失败，系统会尝试以下方法：

```python
# 对于扫描版 PDF，可以使用 OCR 方式
from src.pdf_parser import PDFParser

parser = PDFParser()
tables = parser.extract_tables("财报.pdf", try_ocr=True)
```

### 数据验证

提取的数据应进行人工验证，特别是：
- 数值单位（元/万元/亿元）
- 正负号（括号表示负数）
- 期间数据（当期/累计）

## 🔧 进阶使用

### 在 Python 代码中使用

```python
from src.financial_extractor import FinancialExtractor
from src.financial_analyzer import FinancialAnalyzer

# 提取数据
extractor = FinancialExtractor()
result = extractor.extract_all_from_pdf("财报.pdf")

# 分析数据
analyzer = FinancialAnalyzer()
report = analyzer.generate_analysis_report(
    result['metrics'],
    company_name="公司名称"
)

# 查看结果
print(f"ROE: {report['dupont_analysis']['roe']:.2%}")
print(f"毛利率：{report['ratios']['gross_margin']['value']:.2%}")
```

### 批量处理多家公司

```python
from pathlib import Path
from src.financial_extractor import extract_financials_from_directory

# 批量提取
results = extract_financials_from_directory(
    directory="Financial_Report",
    output_dir="data/extracted_financials"
)
```

## 📝 数据导出格式

### Parquet 格式
- 适合大数据分析
- 压缩率高
- 读取速度快

### Excel 格式
- 方便人工查看
- 支持公式和图表
- 兼容性好

### JSON 格式
- 分析报告
- 便于 Web 应用集成

## 🛠️ 故障排除

### 问题 1：无法提取表格

**原因**：PDF 是扫描版（图片格式）

**解决方案**：
1. 安装 OCR 依赖：`pip install camelot-py[cv]`
2. 或使用文字型 PDF 源

### 问题 2：提取的数据不准确

**原因**：PDF 格式复杂，表格识别有误

**解决方案**：
1. 检查原始 PDF 格式
2. 手动调整关键词映射表
3. 人工验证关键数据

### 问题 3：内存不足

**原因**：PDF 文件太大或太多

**解决方案**：
1. 分批处理
2. 降低 OCR DPI 设置
3. 增加系统内存

## 📄 许可证

MIT License