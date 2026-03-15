# A 股港股财报下载系统

一个基于 **Tushare Pro** 的 A 股港股上市公司财报和公告自动下载工具，支持批量获取全部上市公司数据并存储到本地。

## ✨ 功能特性

- ✅ **快速查询** - 支持按股票代码、公司名称、拼音首字母、行业查询
- ✅ **财报下载** - 自动获取年报、季报、财务指标、三大报表
- ✅ **公告下载** - 自动下载公司公告 PDF 到本地
- ✅ **批量处理** - 支持批量下载全部 A 股/港股数据
- ✅ **本地缓存** - 股票清单本地缓存，支持离线查询
- ✅ **双格式存储** - Parquet（适合分析）+ Excel（方便查看）
- ✅ **断点续传** - 智能跳过已下载数据，支持增量更新
- ✅ **单一数据源** - 统一使用 Tushare Pro，稳定可靠

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Tushare Token

访问 https://tushare.pro/ 注册账号，获取 Token 后保存到 `config/tushare_token.txt`：

```bash
# 复制示例文件
cp config/tushare_token.txt.example config/tushare_token.txt

# 编辑文件，填入你的 Token
# Windows: notepad config\tushare_token.txt
# Linux/Mac: nano config/tushare_token.txt
```

**Token 文件内容**：
```
你的 token（一行，不要有空格）
```

### 3. 更新股票清单

首次使用前，先下载股票清单：

```bash
# 更新全部股票清单（A 股 + 港股）
python scripts/manage_stocks.py update

# 只更新 A 股
python scripts/manage_stocks.py update --market a

# 只更新港股
python scripts/manage_stocks.py update --market hk
```

### 4. 查询股票

```bash
# 搜索股票（支持代码、名称、拼音）
python scripts/manage_stocks.py search 平安
python scripts/manage_stocks.py search 000001
python scripts/manage_stocks.py search zg  # 拼音搜索"中国"开头的公司

# 按行业查询
python scripts/manage_stocks.py industry --industry 银行业

# 导出股票清单为 Excel
python scripts/manage_stocks.py export --format excel
```

### 5. 下载财报数据

```bash
# 下载全部 A 股财报
python scripts/download_all_tushare.py --market a

# 下载全部港股财报
python scripts/download_all_tushare.py --market hk

# 下载指定股票的财报
python scripts/download_all_tushare.py --codes 000001,00700,600000

# 下载财报 + 公告
python scripts/download_all_tushare.py --codes 000001 --limit-per-stock 50
```

### 6. 下载公告 PDF

```bash
# 下载全部 A 股公告
python scripts/download_all_tushare.py --market a --limit-per-stock 20

# 下载指定股票的公告
python scripts/download_all_tushare.py --codes 000001

# 按日期范围下载
python scripts/download_all_tushare.py --codes 000001 --start-date 2024-01-01 --end-date 2024-12-31
```

### 7. 查询财务数据

```bash
# 查询股票信息
python scripts/query_tool.py info 000001

# 查询财务数据
python scripts/query_tool.py financial 000001
python scripts/query_tool.py financial 000001 --data-type balance  # 只查资产负债表

# 查询公告列表
python scripts/query_tool.py announcements 000001

# 搜索股票
python scripts/query_tool.py search 平安
```

## 📊 使用示例

### 示例 1: 下载中国平安的全部数据

```bash
# 1. 搜索股票代码
python scripts/manage_stocks.py search 中国平安

# 2. 下载财报数据
python scripts/download_all_tushare.py --codes 601318 --market a

# 3. 下载公告
python scripts/download_all_tushare.py --codes 601318 --limit-per-stock 20

# 4. 查询财务数据
python scripts/query_tool.py financial 601318
```

### 示例 2: 批量下载银行业全部股票数据

```bash
# 1. 获取银行业股票列表
python scripts/manage_stocks.py industry --industry 银行业 > banks.txt

# 2. 提取股票代码并批量下载
python scripts/download_all_tushare.py --market a --limit-per-stock 10
```

### 示例 3: 在 Python 代码中使用

```python
from src.stock_list import StockList
from src.data_fetcher import FinancialDataFetcher
from src.storage import DataStorage

# 初始化
sl = StockList()
fetcher = FinancialDataFetcher()
storage = DataStorage()

# 查询股票信息
stock = sl.get_by_code("000001")
print(f"股票：{stock['name']}")

# 获取财务数据
data = fetcher.fetch_all_financial_data("000001", market="a")

# 保存数据
storage.save_financial_data(
    code="000001",
    market="a",
    data_dict=data
)

# 搜索股票
results = sl.search_by_name("平安")
for r in results:
    print(f"{r['code']} - {r['name']}")
```

## 📁 项目结构

```
fin/
├── src/                        # 核心模块
│   ├── tushare_client.py       # Tushare API 封装
│   ├── downloader_tushare.py   # Tushare PDF 下载器
│   ├── utils.py                # 工具函数
│   ├── data_fetcher.py         # 财报数据获取
│   ├── downloader.py           # 公告下载
│   ├── stock_list.py           # 股票列表管理
│   └── storage.py              # 数据存储
├── scripts/                    # 脚本工具
│   ├── download_all_tushare.py # 批量下载脚本
│   ├── download_all.py         # 批量下载（旧版）
│   ├── query_tool.py           # 查询工具
│   └── manage_stocks.py        # 股票清单管理
├── config/                     # 配置文件
│   ├── settings.py             # 系统配置
│   └── tushare_token.txt       # Tushare Token
└── data/                       # 数据存储目录
    ├── stock_lists/            # 股票清单缓存
    ├── a_share/                # A 股数据
    │   ├── financial_reports/  # 财报数据
    │   └── announcements/      # 公告 PDF
    └── hk_share/               # 港股数据
        ├── financial_reports/
        └── announcements/
```

## 📊 数据存储格式

### 财报数据
- **Parquet 格式** (`.parquet`) - 适合大数据分析，压缩率高，读取速度快
- **Excel 格式** (`.xlsx`) - 方便人工查看和小数据分析

### 公告数据
- **PDF 格式** - 原始公告文件
- 按 `股票代码/年份/公告类型` 组织目录

## ⚙️ 配置选项

编辑 `config/settings.py` 可以修改：

- 数据存储路径
- 日志配置
- 下载配置（重试次数、并发限制、请求间隔等）
- 存储格式

## ⚠️ 注意事项

1. **Token 安全**: 不要将 `config/tushare_token.txt` 提交到 Git
2. **请求频率**: 默认每秒 1 次请求，请勿修改过快
3. **磁盘空间**: 全量下载可能需要数十 GB 空间
4. **网络环境**: 需要访问国内财经网站
5. **数据用途**: 数据仅供学术研究参考，不构成投资建议

## 🐛 常见问题

### Q: 提示 Token 文件不存在？
A: 请先创建 `config/tushare_token.txt` 文件，填入你的 Tushare Token。

### Q: 下载速度慢？
A: 可以修改 `config/settings.py` 中的 `DOWNLOAD_CONFIG` 配置，增加并发限制和减少请求间隔。

### Q: 某些股票获取不到数据？
A: 部分股票可能数据源不支持，或者股票代码已变更。可以先更新股票清单。

### Q: 如何获取历史公告？
A: 使用 `--start-date` 和 `--end-date` 参数指定日期范围。

### Q: Tushare 积分不够怎么办？
A: 
- 每日签到获取积分
- 邀请好友获取积分
- 完善个人资料获取积分
- 下载公告 PDF 不需要积分（免费接口）

## 📈 技术栈

- **Python 3.9+**
- **Tushare Pro** - 财经数据接口库
- **pandas** - 数据处理
- **click** - 命令行交互
- **loguru** - 日志管理
- **requests** - HTTP 请求

## 📄 许可证

MIT License

## 🙏 致谢

本项目基于以下开源项目：
- [Tushare](https://github.com/waditu/tushare) - 财经数据接口库

数据源：
- Tushare Pro
- 巨潮资讯网
- 上海证券交易所
- 深圳证券交易所
- 港交所披露易

## 📞 联系方式

如有问题，请提 Issue 或联系开发者。
