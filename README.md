# 财报 PDF 数据分析系统

一个基于 **PDF 解析** 的上市公司财报自动分析工具，支持从本地 PDF 财报文件中提取财务数据、计算财务比率并生成分析报告。

## ✨ 功能特性

- ✅ **PDF 自动解析** - 使用 OCR 技术自动识别 PDF 中的表格数据，支持扫描版 PDF
- ✅ **三大报表提取** - 自动提取利润表、资产负债表、现金流量表
- ✅ **财务指标映射** - 智能识别和映射关键财务指标
- ✅ **财务比率计算** - 自动计算毛利率、净利率、ROE、ROA 等 17+ 财务比率
- ✅ **杜邦分析** - 拆解 ROE 为净利率、总资产周转率、权益乘数
- ✅ **多公司比较** - 支持多个公司财报数据对比分析
- ✅ **双格式存储** - Parquet（适合分析）+ Excel（方便查看）
- ✅ **进度回调** - 支持进度显示，适合大批量处理

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 准备 PDF 财报文件

将 PDF 格式的财报文件放入 `Financial_Report/` 目录（或自定义目录）：

```
Financial_Report/
├── 25Q1_CN_Announcement.pdf
├── 25Q2 AC_CHN.pdf
└── 25Q3 CN AC.pdf
```

### 3. 运行分析脚本

```bash
# 使用默认目录运行分析
python scripts/analyze_financial_reports.py

# 指定输入输出目录
python scripts/analyze_financial_reports.py -i Financial_Report -o data/extracted_financials

# 显示详细进度
python scripts/analyze_financial_reports.py -v

# 显示进度条
python scripts/analyze_financial_reports.py -p
```

### 4. 查看分析结果

分析完成后，结果将保存在 `data/extracted_financials/` 目录：

```
data/extracted_financials/
├── summary.parquet              # 汇总数据
├── summary.xlsx                 # 汇总数据（Excel 格式）
├── analysis_reports.json        # 分析报告
├── company_comparison.parquet   # 多公司比较（如有多个文件）
├── company_comparison.xlsx      # 多公司比较（Excel 格式）
├── 25Q1_CN_Announcement_income.parquet    # 利润表
├── 25Q1_CN_Announcement_balance.parquet   # 资产负债表
├── 25Q1_CN_Announcement_cashflow.parquet  # 现金流量表
└── ...
```

## 📊 使用示例

### 示例 1: 分析单个 PDF 财报

```bash
# 将 PDF 文件放入 Financial_Report 目录
# 运行分析
python scripts/analyze_financial_reports.py

# 查看提取的利润表
python -c "import pandas as pd; print(pd.read_parquet('data/extracted_financials/25Q3_CN_AC_income.parquet'))"
```

### 示例 2: 批量分析多个 PDF 财报

```bash
# 将多个 PDF 文件放入同一目录
# 运行分析（自动处理所有 PDF 文件）
python scripts/analyze_financial_reports.py -i Financial_Report -o data/extracted_financials

# 查看汇总数据
python -c "import pandas as pd; df = pd.read_parquet('data/extracted_financials/summary.parquet'); print(df)"

# 查看多公司比较
python -c "import pandas as pd; df = pd.read_excel('data/extracted_financials/company_comparison.xlsx'); print(df)"
```

### 示例 3: 在 Python 代码中使用

```python
from src.financial_extractor import FinancialExtractor
from src.financial_analyzer import FinancialAnalyzer

# 创建提取器
extractor = FinancialExtractor()

# 从 PDF 提取财务数据
result = extractor.extract_all_from_pdf("Financial_Report/25Q3 CN AC.pdf")

# 查看提取的报表
print(f"利润表：{len(result['income_statement'])} 行" if result['income_statement'] else "未找到利润表")
print(f"资产负债表：{len(result['balance_sheet'])} 行" if result['balance_sheet'] else "未找到资产负债表")
print(f"现金流量表：{len(result['cashflow_statement'])} 行" if result['cashflow_statement'] else "未找到现金流量表")

# 创建分析器并生成报告
analyzer = FinancialAnalyzer()
report = analyzer.generate_analysis_report(result['metrics'], "小米集团")

# 查看财务比率
print("\n财务比率:")
for key, ratio in report.get('ratios', {}).items():
    print(f"  {ratio['name']}: {ratio['value']:.4f}" if ratio['value'] else f"  {ratio['name']}: N/A")

# 杜邦分析
if report.get('dupont_analysis'):
    dupont = report['dupont_analysis']
    print(f"\n杜邦分析:")
    print(f"  ROE: {dupont.get('roe', 0):.4f}")
    print(f"  净利率：{dupont.get('net_margin', 0):.4f}")
    print(f"  总资产周转率：{dupont.get('asset_turnover', 0):.4f}")
    print(f"  权益乘数：{dupont.get('equity_multiplier', 0):.4f}")
```

### 示例 4: 使用查询工具查看数据

```bash
# 查询股票信息（需要先在 data/stock_lists/ 中有股票清单数据）
python scripts/query_tool.py info 000001

# 查询财务数据
python scripts/query_tool.py financial 000001

# 搜索股票
python scripts/query_tool.py search 平安
```

## 📁 项目结构

```
fin/
├── src/                        # 核心模块
│   ├── pdf_parser.py           # PDF 解析器（OCR 表格识别）
│   ├── financial_extractor.py  # 财务数据提取器
│   ├── financial_analyzer.py   # 财务分析器（比率计算、杜邦分析）
│   ├── stock_list.py           # 股票列表管理
│   └── storage.py              # 数据存储
├── scripts/                    # 脚本工具
│   ├── analyze_financial_reports.py  # PDF 财报分析主脚本
│   ├── query_tool.py                 # 查询工具
│   └── manage_stocks.py              # 股票清单管理
├── Financial_Report/           # PDF 财报输入目录
│   ├── 25Q1_CN_Announcement.pdf
│   ├── 25Q2 AC_CHN.pdf
│   └── 25Q3 CN AC.pdf
└── data/                       # 数据存储目录
    ├── extracted_financials/   # 提取和分析结果
    │   ├── summary.parquet
    │   ├── analysis_reports.json
    │   └── *.parquet
    └── stock_lists/            # 股票清单缓存
```

## 📊 数据存储格式

### 财报数据
- **Parquet 格式** (`.parquet`) - 适合大数据分析，压缩率高，读取速度快
- **Excel 格式** (`.xlsx`) - 方便人工查看和小数据分析

### 分析报告
- **JSON 格式** (`.json`) - 存储完整的分析报告，包括财务比率和杜邦分析

## 📈 支持的财务指标

### 利润表指标
| 指标名称 | 英文标识 | 说明 |
|---------|---------|------|
| 营业收入 | revenue | 公司主营业务收入 |
| 营业成本 | cost_of_revenue | 与收入直接相关的成本 |
| 毛利润 | gross_profit | 收入减去成本 |
| 营业利润 | operating_profit | 扣除营业费用后的利润 |
| 净利润 | net_profit | 最终利润 |
| 归母净利润 | net_profit_parent | 归属于母公司股东的净利润 |
| 每股收益 | eps_basic/eps_diluted | 基本/稀释每股收益 |

### 资产负债表指标
| 指标名称 | 英文标识 | 说明 |
|---------|---------|------|
| 货币资金 | cash | 现金及现金等价物 |
| 应收账款 | accounts_receivable | 应收客户款项 |
| 存货 | inventory | 库存商品 |
| 总资产 | total_assets | 全部资产 |
| 总负债 | total_liabilities | 全部负债 |
| 所有者权益 | total_equity | 股东权益 |

### 现金流量表指标
| 指标名称 | 英文标识 | 说明 |
|---------|---------|------|
| 经营现金流净额 | operating_cf | 经营活动产生的现金流净额 |
| 投资现金流净额 | investing_cf | 投资活动产生的现金流净额 |
| 筹资现金流净额 | financing_cf | 筹资活动产生的现金流净额 |
| 资本开支 | capex | 购建固定资产等支出 |
| 自由现金流 | free_cashflow | 经营现金流减去资本开支 |

## 📈 计算的财务比率

### 盈利能力
- **毛利率** (gross_margin) = 毛利润 / 营业收入
- **净利率** (net_margin) = 净利润 / 营业收入
- **净资产收益率** (roe) = 净利润 / 所有者权益
- **总资产收益率** (roa) = 净利润 / 总资产

### 偿债能力
- **流动比率** (current_ratio) = 流动资产 / 流动负债
- **速动比率** (quick_ratio) = (流动资产 - 存货) / 流动负债
- **资产负债率** (debt_to_asset) = 总负债 / 总资产
- **产权比率** (debt_to_equity) = 总负债 / 所有者权益

### 营运能力
- **存货周转率** (inventory_turnover) = 营业成本 / 存货
- **应收账款周转率** (receivables_turnover) = 营业收入 / 应收账款
- **总资产周转率** (asset_turnover) = 营业收入 / 总资产

### 现金流
- **经营现金流比率** (operating_cf_ratio) = 经营现金流净额 / 净利润
- **自由现金流收益率** (fcf_yield) = 自由现金流 / 市值
- **资本开支比率** (capex_ratio) = 资本开支 / 经营现金流净额

## ⚙️ 配置选项

编辑 `config/settings.py` 可以修改：

- 数据存储路径
- 日志配置
- 存储格式

## ⚠️ 注意事项

1. **PDF 格式** - 支持标准 PDF 格式，扫描版 PDF 通过 OCR 识别
2. **数据准确性** - OCR 识别可能存在误差，建议人工核对关键数据
3. **磁盘空间** - 大量 PDF 文件需要足够存储空间
4. **处理时间** - 大批量处理时，单个 PDF 可能需要数秒到数十秒

## 🐛 常见问题

### Q: 提示找不到 PDF 文件？
A: 请确认 PDF 文件路径正确，或检查文件是否存在。

### Q: 某些报表未提取到数据？
A: 可能 PDF 格式特殊，表格识别失败。可以尝试将 PDF 转换为标准格式。

### Q: 提取的数据不准确？
A: OCR 识别可能存在误差，建议人工核对关键数据。可以查看提取的原始表格进行验证。

### Q: 如何处理大量 PDF 文件？
A: 使用 `-p` 参数显示进度条，方便监控处理进度。

## 📈 技术栈

- **Python 3.9+**
- **PyMuPDF (fitz)** - PDF 文件处理
- **camelot-py** - PDF 表格提取（OCR）
- **pdfplumber** - PDF 表格提取（后备方案）
- **pandas** - 数据处理和分析
- **click** - 命令行交互
- **loguru** - 日志管理

## 📄 许可证

MIT License

## 🙏 致谢

本项目使用的开源库：
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF) - PDF 处理库
- [camelot-py](https://github.com/camelot-dev/camelot) - PDF 表格提取库
- [pdfplumber](https://github.com/jsvine/pdfplumber) - PDF 表格提取库

## 📞 联系方式

如有问题，请提 Issue 或联系开发者。