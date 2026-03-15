# 快速开始指南

## 5 分钟快速上手

### 步骤 1: 安装依赖（1 分钟）

打开命令行，进入项目目录：

```bash
cd c:\codes\fin
pip install -r requirements.txt
```

### 步骤 2: 下载股票清单（1 分钟）

```bash
python scripts/manage_stocks.py update
```

这会下载全部 A 股和港股的上市公司清单到本地。

### 步骤 3: 搜索股票（30 秒）

```bash
# 搜索"平安"
python scripts/manage_stocks.py search 平安

# 输出示例：
# 找到 3 只匹配的股票:
# ┌───┬────────┬──────────┬─────────────┐
# │ # │ 代码   │ 名称     │ 行业        │
# ├───┼────────┼──────────┼─────────────┤
# │ 1 │ 000001 │ 平安银行 │ 银行业      │
# │ 2 │ 601318 │ 中国平安 │ 保险业      │
# └───┴────────┴──────────┴─────────────┘
```

### 步骤 4: 下载单只股票数据（1 分钟）

```bash
# 下载平安银行的财报
python scripts/download_all.py financial --codes 000001

# 下载平安银行的公告
python scripts/download_all.py announcements --codes 000001
```

### 步骤 5: 查看财务数据（30 秒）

```bash
python scripts/query_tool.py financial 000001
```

## 常用命令速查

### 股票清单管理

```bash
# 更新股票清单
python scripts/manage_stocks.py update

# 搜索股票
python scripts/manage_stocks.py search 关键词

# 按行业查询
python scripts/manage_stocks.py industry --industry 银行业

# 导出 Excel
python scripts/manage_stocks.py export --format excel
```

### 批量下载

```bash
# 下载全部 A 股财报
python scripts/download_all.py financial --market a

# 下载全部港股财报
python scripts/download_all.py financial --market hk

# 下载指定股票
python scripts/download_all.py financial --codes 000001,00700,600000

# 下载财报 + 公告
python scripts/download_all.py financial --market a --download-announcements

# 下载公告
python scripts/download_all.py announcements --market a
```

### 查询工具

```bash
# 查询股票信息
python scripts/query_tool.py info 000001

# 查询财务数据
python scripts/query_tool.py financial 000001

# 查询公告列表
python scripts/query_tool.py announcements 000001

# 搜索股票
python scripts/query_tool.py search 平安
```

## 数据在哪里？

下载的数据保存在 `data/` 目录：

```
data/
├── stock_lists/           # 股票清单
│   ├── a_share_stocks.parquet
│   └── hk_share_stocks.parquet
├── a_share/
│   ├── financial_reports/  # A 股财报
│   │   └── 000001/
│   │       ├── indicators_2023.parquet
│   │       ├── indicators_2023.xlsx
│   │       └── balance_sheet_2023.parquet
│   └── announcements/      # A 股公告
│       └── 000001/
│           └── 2023/
│               └── 2023-01-01_XXX 公告.pdf
└── hk_share/
    ├── financial_reports/  # 港股财报
    └── announcements/      # 港股公告
```

## 下一步

- 查看完整文档：[README.md](README.md)
- 修改配置：编辑 `config/settings.py`
- 在代码中使用：参考 `src/` 目录下的模块

## 遇到问题？

### 安装失败

```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 数据获取失败

- 检查网络连接
- 稍后重试（可能是数据源临时故障）
- 查看日志文件：`logs/download_*.log`

### 其他问题

查看日志输出，或提交 Issue。
