# 港股公告 PDF 下载 - 完整指南

## ⚠️ 重要说明

**您想要下载的是公告 PDF 原件（年报、季报等原始文件），我之前提供的是财务数据，非常抱歉！**

这是因为：
1. **财务数据** = 从财报中提取的结构化数字（Excel 格式）
2. **公告 PDF** = 原始的 PDF 文档文件（需要手动或特殊工具下载）

---

## 🎯 快速解决方案

### 方法 1：手动下载（最推荐）⭐⭐⭐⭐⭐

**步骤：**

1. 访问港交所披露易：https://www.hkexnews.hk/index_c.htm
2. 搜索股票代码：`01810`
3. 筛选「年报」或「全部公告」
4. 点击 PDF 图标下载
5. 保存到：`C:\codes\fin\data\hk_share\announcements\01810\`

**优点：** 100% 可靠、免费、完整  
**缺点：** 需要手动操作

---

### 方法 2：使用浏览器扩展批量下载 ⭐⭐⭐⭐

**推荐扩展：**
- DownThemAll! (Chrome/Edge)
- Chrono Download Manager

**步骤：**
1. 安装扩展
2. 访问港交所网站搜索 `01810`
3. 使用扩展选择所有 PDF 链接
4. 批量下载

**优点：** 可批量、简单  
**缺点：** 需要安装扩展

---

### 方法 3：使用 Selenium 自动下载 ⭐⭐⭐

**安装依赖：**
```bash
pip install selenium webdriver-manager
```

**运行脚本：**
```bash
# 下载小米集团年报
python scripts/download_hk_announcements_auto.py 01810 --announcement-type annual --limit 10

# 下载所有公告
python scripts/download_hk_announcements_auto.py 01810 --limit 50
```

**优点：** 全自动  
**缺点：** 可能被网站拦截、需要验证码

---

## 📂 文件结构

```
data/
└── hk_share/
    └── announcements/
        └── 01810/              # 小米集团
            ├── PDF/            # 自动下载的 PDF
            ├── manual/         # 手动下载的 PDF（推荐）
            └── 公告索引.txt    # 索引文件
```

---

## 🔧 辅助工具

### 1. 下载工具脚本

```bash
# 查看下载选项
python scripts/download_hk_announcements.py 01810

# 自动下载（需要 Selenium）
python scripts/download_hk_announcements_auto.py 01810 --limit 20

# 整理已下载的 PDF
python scripts/organize_announcements.py "data/hk_share/announcements/01810" --code 01810
```

### 2. 整理工具

自动分类年报、中报、季报：

```bash
# 预览分类结果
python scripts/organize_announcements.py "data/hk_share/announcements/01810" --code 01810 --dry-run

# 执行整理
python scripts/organize_announcements.py "data/hk_share/announcements/01810" --code 01810
```

---

## 📋 完整工作流程

### 步骤 1：下载公告 PDF

**推荐：** 手动从港交所下载
- 访问：https://www.hkexnews.hk/index_c.htm
- 搜索：`01810`
- 下载需要的年报、中报

### 步骤 2：保存到指定目录

```
C:\codes\fin\data\hk_share\announcements\01810\manual\
```

### 步骤 3：整理文件

```bash
python scripts/organize_announcements.py "data/hk_share/announcements/01810/manual" --code 01810
```

### 步骤 4：查看索引

打开生成的 `公告索引.txt` 查看所有文件列表

---

## 💡 实用技巧

### 快速定位年报

在港交所网站搜索时：
- 关键词：「年度报告」或「Annual Report」
- 文件类型：选择「年报」

### 批量重命名

使用整理工具自动添加日期前缀：
```
原始：小米集团 2023 年年度报告.pdf
重命名：20240320_01810_小米集团 2023 年年度报告.pdf
```

### 使用 Everything 搜索

安装 [Everything](https://www.voidtools.com/) 快速查找 PDF 文件

---

## 🔗 相关链接

| 网站 | 链接 | 说明 |
|------|------|------|
| 港交所披露易 | https://www.hkexnews.hk/index_c.htm | **官方下载** |
| 东方财富网 | http://quote.eastmoney.com/hk/01810.html | 可查看所有公告 |
| 小米投资者关系 | https://ir.mi.com/ | 官方投资者关系 |

---

## ❓ 常见问题

### Q: 为什么不能直接自动下载？
A: 港交所网站有反爬虫机制：
- JavaScript 渲染
- 验证码
- IP 限制
- 会话检测

### Q: 下载年报需要付费吗？
A: 不需要，港交所披露易完全免费。

### Q: 如何确认下载的是最新年报？
A: 查看文件标题中的日期，最新年报通常在次年 3-4 月发布。

### Q: 财务数据和公告 PDF 有什么区别？
A: 
- **财务数据** = 从 PDF 中提取的数字（方便分析）
- **公告 PDF** = 原始文件（包含完整信息、附注、管理层讨论等）

---

## 📞 需要帮助？

如果遇到问题：
1. 检查网络连接
2. 确认股票代码正确（01810）
3. 查看错误日志
4. 优先使用手动下载方式

---

## ✅ 总结

**最简单可靠的方法：**
1. 手动从港交所下载 PDF
2. 保存到指定目录
3. 使用整理工具分类
4. 需要分析时使用已下载的财务数据

**已为您准备：**
- ✅ 财务数据（Excel/Parquet 格式）
- ✅ 下载工具脚本
- ✅ 整理工具脚本
- ✅ 完整使用指南
