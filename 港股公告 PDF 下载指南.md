# 港股公告 PDF 下载指南

## ⚠️ 重要说明

您想要下载的是**公告 PDF 原件**（年报、季报等原始文件），而不是财务数据。

由于港交所网站采用 JavaScript 渲染且有反爬虫机制，**自动下载较为困难**。以下是几种可行的方法：

---

## 📋 方法对比

| 方法 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| **手动下载** | 最可靠、免费 | 耗时、无法批量 | ⭐⭐⭐⭐⭐ |
| **浏览器扩展** | 可批量、简单 | 需要安装扩展 | ⭐⭐⭐⭐ |
| **Selenium 自动** | 全自动、可编程 | 配置复杂、可能被拦截 | ⭐⭐⭐ |
| **专业数据终端** | 最方便、功能强 | 需要付费 | ⭐⭐⭐⭐ |

---

## 方法 1：手动下载（推荐）⭐⭐⭐⭐⭐

### 步骤：

1. **访问港交所披露易网站**
   ```
   https://www.hkexnews.hk/index_c.htm
   ```

2. **搜索股票**
   - 在搜索框输入股票代码：`01810`（小米集团）
   - 或输入股票名称：`小米集团`

3. **筛选公告**
   - 选择日期范围
   - 选择公告类型：
     - 年报（Annual Report）
     - 中报/半年报（Interim Report）
     - 季报（Quarterly Report）
     - 其他公告（Announcements）

4. **下载 PDF**
   - 点击公告标题旁的 PDF 图标
   - 或点击公告标题查看后下载

5. **保存位置**
   ```
   C:\codes\fin\data\hk_share\announcements\01810\
   ```

### 优点：
- ✅ 100% 可靠
- ✅ 无需编程
- ✅ 可以看到所有公告
- ✅ 免费

### 缺点：
- ❌ 需要手动操作
- ❌ 批量下载耗时

---

## 方法 2：使用浏览器扩展批量下载 ⭐⭐⭐⭐

### 推荐扩展：

**Chrome/Edge 浏览器：**
- **DownThemAll!**
- **Simple Mass Downloader**
- **Chrono Download Manager**

### 使用步骤：

1. **安装扩展**
   - Chrome 网上应用店搜索扩展名称
   - 点击"添加到 Chrome"

2. **访问港交所网站**
   ```
   https://www.hkexnews.hk/sdw/search/mutualmarket.aspx?t=sdw
   ```

3. **搜索并筛选**
   - 输入股票代码：`01810`
   - 设置日期范围
   - 选择公告类型

4. **使用扩展批量下载**
   - 点击扩展图标
   - 选择所有 PDF 链接
   - 设置下载目录
   - 开始批量下载

### 优点：
- ✅ 可批量下载
- ✅ 操作简单
- ✅ 免费

### 缺点：
- ❌ 需要安装扩展
- ❌ 仍然需要手动筛选

---

## 方法 3：使用 Selenium 自动下载 ⭐⭐⭐

### 安装依赖：

```bash
pip install selenium webdriver-manager
```

### 使用脚本：

```bash
# 下载小米集团近 1 年的年报
python scripts/download_hk_announcements_auto.py 01810 --announcement-type annual --limit 10

# 下载所有公告（无头模式）
python scripts/download_hk_announcements_auto.py 01810 --limit 50 --headless

# 指定日期范围
python scripts/download_hk_announcements_auto.py 01810 --start-date 2023-01-01 --end-date 2024-12-31
```

### 参数说明：

```bash
--code              股票代码（如 01810）
--start-date        开始日期（YYYY-MM-DD）
--end-date          结束日期（YYYY-MM-DD）
--limit             下载数量限制
--announcement-type 公告类型（all/annual/interim/quarterly）
--headless          无头模式（不显示浏览器）
```

### 优点：
- ✅ 全自动
- ✅ 可编程控制
- ✅ 免费

### 缺点：
- ❌ 配置复杂
- ❌ 可能被网站拦截
- ❌ 需要验证码时无法处理
- ❌ 下载速度慢

---

## 方法 4：使用东方财富网 ⭐⭐⭐⭐

### 步骤：

1. **访问东方财富网**
   ```
   http://quote.eastmoney.com/hk/01810.html
   ```

2. **点击「公告」标签**

3. **查看和下载**
   - 可以看到所有公告列表
   - 点击公告标题查看
   - 部分公告提供直接下载链接

### 优点：
- ✅ 界面友好
- ✅ 加载速度快
- ✅ 可以批量查看

### 缺点：
- ❌ 部分公告无下载链接
- ❌ 数据可能不如港交所完整

---

## 📂 文件保存结构

```
data/
└── hk_share/
    └── announcements/
        └── 01810/              # 小米集团
            ├── PDF/            # 自动下载的 PDF
            │   ├── 2024-03-20_2023 年年报.pdf
            │   ├── 2023-08-29_2023 年中报.pdf
            │   └── ...
            └── manual/         # 手动下载的 PDF（建议）
                ├── 2024-03-20_小米集团 2023 年年度报告.pdf
                ├── 2023-08-29_小米集团 2023 年中期报告.pdf
                └── ...
```

---

## 💡 实用技巧

### 1. 快速找到年报/中报

在港交所网站搜索时，使用关键词筛选：
- 年报：输入「年度报告」或「Annual Report」
- 中报：输入「中期报告」或「Interim Report」

### 2. 批量重命名文件

使用 Python 脚本批量重命名：

```python
from pathlib import Path

folder = Path("data/hk_share/announcements/01810/manual")
for file in folder.iterdir():
    if file.suffix == '.pdf':
        # 添加日期前缀等
        new_name = f"2024_{file.name}"
        file.rename(folder / new_name)
```

### 3. 使用 Everything 快速查找

安装 [Everything](https://www.voidtools.com/) 快速搜索 PDF 文件

---

## 🚀 推荐工作流程

### 少量下载（< 10 份）：
1. 直接手动从港交所下载
2. 保存到指定目录
3. 使用 `scripts/view_financials.py` 查看数据

### 批量下载（> 10 份）：
1. 使用浏览器扩展批量下载
2. 或使用 Selenium 脚本（如果成功）
3. 整理文件并分类保存

### 长期监控：
1. 设置 RSS 订阅（如果支持）
2. 定期访问港交所网站
3. 使用专业数据终端

---

## 🔗 相关链接

- **港交所披露易**：https://www.hkexnews.hk/index_c.htm
- **东方财富网港股**：http://quote.eastmoney.com/hk/
- **小米集团投资者关系**：https://ir.mi.com/

---

## ❓ 常见问题

### Q: 为什么自动下载脚本经常失败？
A: 港交所网站有反爬虫机制，包括：
- JavaScript 渲染
- 验证码
- IP 限制
- 会话检测

### Q: 下载 PDF 需要登录吗？
A: 不需要，港交所披露易网站完全开放。

### Q: 如何确认下载的是年报/中报？
A: 查看文件标题：
- 年报包含「年度报告」或「Annual Report」
- 中报包含「中期报告」或「Interim Report」

### Q: 下载的 PDF 打不开怎么办？
A: 可能是下载不完整，尝试重新下载。

---

## 📞 需要帮助？

如果遇到问题：
1. 检查网络连接
2. 确认股票代码正确
3. 查看错误日志
4. 尝试手动下载方式
