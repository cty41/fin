# 投资者关系网站财报下载系统

## 📋 项目说明

本项目实现了通过上市公司官网的投资者关系（IR）网站批量下载财报 PDF 的完整解决方案。

## 🎯 解决的问题

### 传统方案的痛点
- ❌ 港交所网站需要复杂的 Cookie 管理
- ❌ 有反爬虫机制和 SSL 验证问题
- ❌ 需要维护 stockId 映射表
- ❌ 下载不稳定

### 新方案的优势
- ✅ 直接访问公司官网，更稳定
- ✅ 无需复杂认证
- ✅ 官方数据质量更高
- ✅ URL 规则相对固定

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests beautifulsoup4
```

### 2. 查找投资者关系网站

```bash
# 自动化查找（推荐）
python scripts/find_ir_urls.py

# 或手动测试单家公司
python scripts/test_ir_finder.py
```

### 3. 下载财报

```bash
python scripts/download_from_ir.py
```

## 📁 文件结构

```
c:\codes\fin\
├── scripts/
│   ├── find_ir_urls.py           # 查找 IR 网站
│   ├── download_from_ir.py       # 下载财报 PDF
│   ├── test_ir_finder.py         # 测试脚本
│   └── hkex_batch_download.py    # 港交所下载（备选）
├── config/
│   └── ir_map.json              # IR 网站映射表（自动生成）
├── data/
│   └── ir_downloads/            # 下载的财报（自动生成）
│       ├── 01810/
│       └── 00700/
└── IR 下载指南.md                # 详细使用文档
```

## 🔧 核心功能

### 功能 1：自动查找 IR 网站

```python
from find_ir_urls import search_ir_website

# 搜索小米集团的 IR 网站
ir_url = search_ir_website("01810", "小米集团")
# 返回：https://ir.mi.com
```

**工作原理：**
1. 使用 Bing 搜索多个关键词组合
2. 验证 URL 是否包含投资者关系内容
3. 检查页面是否有财报相关链接
4. 保存有效的 IR 网站 URL

### 功能 2：智能下载财报

```python
from download_from_ir import download_from_ir

# 下载小米集团财报
download_from_ir("01810", max_downloads=10)
```

**工作流程：**
1. 从映射表获取 IR 网站 URL
2. 自动查找财报页面（/financial-reports）
3. 提取页面中的所有 PDF 链接
4. 批量下载并保存到对应目录

## 📊 使用示例

### 示例 1：单家公司

```bash
# 查找 IR 网站
python scripts/find_ir_urls.py
# 选择 4（自定义）
# 输入：01810，小米集团

# 下载财报
python scripts/download_from_ir.py
# 选择 1（单家公司）
# 输入：01810
```

### 示例 2：批量下载港股通成分股

**步骤 1：准备股票列表**

创建 `config/stocks.txt`：
```
01810,小米集团
00700,腾讯控股
09988,阿里巴巴
03690,美团
01024,快手
```

**步骤 2：批量查找 IR 网站**

修改 `scripts/find_ir_urls.py` 添加读取文件的函数，然后运行：
```bash
python scripts/find_ir_urls.py
# 选择自定义列表
```

**步骤 3：批量下载**

```bash
python scripts/download_from_ir.py
# 选择 2（批量下载）
```

## 🎯 支持的股票市场

- ✅ 港股（HKEX）
- ✅ A 股（上交所、深交所）
- ✅ 美股（NYSE、NASDAQ）- 需添加对应公司

## 💡 高级技巧

### 技巧 1：手动补充 IR 映射

如果自动查找失败，可以手动添加到 `config/ir_map.json`：

```json
{
  "01810": "https://ir.mi.com",
  "00700": "https://ir.tencent.com",
  "09988": "https://www.alibabagroup.com/en/ir/home"
}
```

### 技巧 2：自定义下载规则

编辑 `scripts/download_from_ir.py`：

```python
# 修改保存目录
SAVE_DIR = Path(r"C:\your\path\here")

# 修改文件命名规则
file_name = f"{stock_code}_{year}_{safe_title}.pdf"

# 添加文件类型过滤
if 'annual' in title.lower() or '年报' in title:
    # 只下载年报
    download_pdf(...)
```

### 技巧 3：添加更多搜索源

```python
def search_ir_website(stock_code, company_name):
    # 添加更多搜索查询
    search_queries = [
        f"{company_name} investor relations",
        f"{company_name} 投资者关系",
        f"{stock_code} IR website",
        f"site:{company_name}.com investor",
    ]
    
    # 使用多个搜索引擎
    bing_results = bing_search(queries)
    google_results = google_search(queries)  # 需要安装 googlesearch-python
    
    # 合并结果
    all_results = bing_results + google_results
```

## 🔍 故障排查

### 问题 1：找不到 IR 网站

**可能原因：**
- 公司没有专门的 IR 网站
- IR 网站在官网子目录
- 搜索引擎收录不全

**解决方案：**
1. 手动查找公司官网
2. 在官网导航栏找"投资者关系"
3. 手动添加到映射表

### 问题 2：下载失败

**可能原因：**
- 网络问题
- 网站反爬虫
- PDF 链接失效

**解决方案：**
1. 检查网络连接
2. 修改 User-Agent
3. 添加请求延迟
4. 手动访问确认链接有效

### 问题 3：财报页面识别失败

**可能原因：**
- 页面结构特殊
- 使用了 JavaScript 加载
- 路径不常见

**解决方案：**
1. 手动访问 IR 首页
2. 查看财报页面的实际 URL
3. 在代码中添加特殊处理

## 📈 性能优化

### 优化 1：并发下载

```python
from concurrent.futures import ThreadPoolExecutor

def batch_download_parallel(stock_codes):
    with ThreadPoolExecutor(max_workers=3) as executor:
        executor.map(download_from_ir, stock_codes)
```

### 优化 2：缓存机制

```python
# 缓存已访问的页面
from functools import lru_cache

@lru_cache(maxsize=100)
def fetch_page(url):
    return requests.get(url)
```

### 优化 3：增量下载

```python
# 检查文件是否已存在
if save_path.exists():
    print(f"跳过已存在：{file_name}")
    return True
```

## 🎓 扩展阅读

- [投资者关系信息披露规范](http://www.csrc.gov.cn/)
- [港股披露易使用指南](https://www.hkexnews.hk/index_c.htm)
- [Python 网络爬虫实战](https://github.com/taojy123/Python3-Spider)

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 📞 联系方式

如有问题，请提 Issue 或联系开发者。
