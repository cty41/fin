# Parquet 文件浏览指南

## 📚 什么是 Parquet 文件？

Parquet 是一种**列式存储**的数据文件格式，具有以下特点：
- ✅ 高效压缩（文件小）
- ✅ 快速读取（特别是只读取部分列时）
- ✅ 支持复杂数据结构
- ❌ 无法直接用 Excel 打开

## 🔧 打开 Parquet 文件的方法

### 方法 1：使用 Python 脚本（推荐）⭐

项目已提供专用脚本：

```bash
# 查看文件内容
python scripts/open_parquet.py "文件路径.parquet"

# 查看前 10 行
python scripts/open_parquet.py "文件路径.parquet" --head 10

# 转换为 Excel
python scripts/open_parquet.py "文件路径.parquet" --to-excel

# 转换为 CSV
python scripts/open_parquet.py "文件路径.parquet" --to-csv

# 同时转换为 Excel 和 CSV
python scripts/open_parquet.py "文件路径.parquet" --to-excel --to-csv
```

**示例：**
```bash
# 查看小米集团财报
python scripts/open_parquet.py "data\hk_share\financial_reports\01810\analysis_indicators.parquet" --head 5

# 导出为 Excel
python scripts/open_parquet.py "data\hk_share\financial_reports\01810\analysis_indicators.parquet" --to-excel
```

### 方法 2：使用 Python 交互式环境

```python
import pandas as pd

# 读取 Parquet 文件
df = pd.read_parquet('文件路径.parquet')

# 查看前几行
print(df.head())

# 查看列名
print(df.columns.tolist())

# 查看数据统计
print(df.describe())

# 导出为 Excel
df.to_excel('输出文件.xlsx', index=False)

# 导出为 CSV
df.to_csv('输出文件.csv', index=False, encoding='utf-8-sig')
```

### 方法 3：使用 Jupyter Notebook

```python
import pandas as pd

# 读取并查看
df = pd.read_parquet('文件路径.parquet')
df  # 在 Jupyter 中直接显示
```

### 方法 4：使用 VS Code 插件

1. 安装插件：**Parquet Viewer**
2. 在 VS Code 中打开 `.parquet` 文件
3. 可以预览数据，但功能有限

### 方法 5：使用专业工具

- **DBeaver**（数据库管理工具，支持 Parquet）
- **Apache Parquet Viewer**（在线工具）
- **Parquet Viewer Online**（网页版）

## 📊 已转换的文件

小米集团财报数据已自动转换为多种格式：

```
data\hk_share\financial_reports\01810\
├── analysis_indicators.parquet    # 原始 Parquet 格式（9 年财务指标）
├── analysis_indicators.xlsx       # ✅ Excel 格式（可直接打开）
├── analysis_indicators.csv        # ✅ CSV 格式（文本格式）
├── current_indicators.parquet     # 原始 Parquet 格式（实时指标）
├── current_indicators.xlsx        # ✅ Excel 格式
└── current_indicators.csv         # ✅ CSV 格式
```

## 🎯 快速查看示例

### 查看小米集团财务数据

```bash
# 1. 查看文件内容
python scripts/open_parquet.py "data\hk_share\financial_reports\01810\analysis_indicators.parquet"

# 2. 导出为 Excel（推荐）
python scripts/open_parquet.py "data\hk_share\financial_reports\01810\analysis_indicators.parquet" --to-excel

# 3. 用 Excel 打开
start "data\hk_share\financial_reports\01810\analysis_indicators.xlsx"
```

### 在 Python 中查看

```python
import pandas as pd

# 读取数据
df = pd.read_parquet(r'data\hk_share\financial_reports\01810\analysis_indicators.parquet')

# 选择关键列查看
key_cols = ['SECURITY_NAME_ABBR', 'FISCAL_YEAR', 'OPERATE_INCOME', 'HOLDER_PROFIT', 'BASIC_EPS']
print(df[key_cols])

# 按年份排序
df_sorted = df.sort_values('FISCAL_YEAR', ascending=False)
print(df_sorted[key_cols])
```

## 📋 常用 Pandas 操作

```python
import pandas as pd

df = pd.read_parquet('文件.parquet')

# 查看基本信息
print(df.info())           # 数据类型和非空值数量
print(df.shape)            # 行数和列数
print(df.columns)          # 列名

# 查看数据
print(df.head(10))         # 前 10 行
print(df.tail(5))          # 最后 5 行
print(df.sample(3))        # 随机 3 行

# 数据筛选
result = df[df['BASIC_EPS'] > 0.5]  # 筛选 EPS > 0.5 的记录
result = df[df['FISCAL_YEAR'] == '2024']  # 筛选 2024 年

# 排序
df_sorted = df.sort_values('OPERATE_INCOME', ascending=False)

# 统计
print(df['BASIC_EPS'].mean())   # 平均值
print(df['BASIC_EPS'].sum())    # 总和
print(df['BASIC_EPS'].std())    # 标准差

# 导出
df.to_excel('输出.xlsx', index=False)
df.to_csv('输出.csv', index=False, encoding='utf-8-sig')
```

## 💡 提示

1. **Excel 格式**最适合：
   - 在 Excel 中查看和编辑
   - 与非技术人员分享
   - 制作图表和报表

2. **CSV 格式**最适合：
   - 导入到其他系统
   - 文本编辑器查看
   - 跨平台兼容

3. **Parquet 格式**最适合：
   - 程序化读取
   - 大数据量存储
   - 需要高性能读取的场景

## 🔗 相关资源

- [Pandas Parquet 文档](https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html)
- [Apache Parquet 官网](https://parquet.apache.org/)
