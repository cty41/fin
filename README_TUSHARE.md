# Tushare Pro 集成指南

本项目已集成 **Tushare Pro** 作为主要数据源，用于下载上市公司公告 PDF 和财报数据。

## 📋 快速开始

### 1. 注册 Tushare

访问 https://tushare.pro/ 注册账号，获取 API Token。

### 2. 配置 Token

将 Token 保存到 `config/tushare_token.txt`：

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

### 3. 安装依赖

```bash
pip install tushare
```

### 4. 开始下载

```bash
# 下载单家公司公告
python scripts/download_all_tushare.py --codes 000001 --market a

# 批量下载多家公司
python scripts/download_all_tushare.py --codes 000001,600519,01810 --market a

# 指定日期范围
python scripts/download_all_tushare.py --codes 000001 --start-date 2024-01-01 --end-date 2024-12-31
```

## 📊 功能对比

### 旧方案（AKShare）
- ✅ 免费，无需 Token
- ❌ 数据稳定性一般
- ❌ 部分接口不稳定

### 新方案（Tushare Pro）
- ✅ 数据稳定可靠
- ✅ 接口丰富
- ✅ 支持更多市场
- ⚠️ 需要 Token（免费注册）

## 🔄 迁移说明

### 已替换的模块

| 旧模块 | 新模块 | 状态 |
|--------|--------|------|
| `src/data_fetcher.py` (AKShare) | `src/data_fetcher.py` (Tushare) | ✅ 已替换 |
| `src/downloader.py` (AKShare) | `src/downloader.py` (Tushare) | ✅ 已替换 |
| - | `src/tushare_client.py` | ✅ 新增 |
| - | `src/downloader_tushare.py` | ✅ 新增 |

### 使用新脚本

**推荐使用新脚本**：
```bash
python scripts/download_all_tushare.py --codes 000001
```

**旧脚本仍然可用**（使用 AKShare）：
```bash
python scripts/download_all.py --codes 000001
```

## 📁 目录结构

```
C:\codes\fin\
├── src/
│   ├── tushare_client.py        # Tushare API 封装
│   ├── downloader_tushare.py    # Tushare PDF 下载器
│   ├── data_fetcher.py          # 财报数据获取（已改用 Tushare）
│   └── downloader.py            # 公告下载（已改用 Tushare）
├── scripts/
│   └── download_all_tushare.py  # 批量下载脚本（Tushare）
├── config/
│   ├── settings.py              # 配置文件（已添加 Tushare 配置）
│   ├── tushare_token.txt        # Token 文件（需自行创建）
│   └── tushare_token.txt.example # Token 示例
└── data/
    └── a_share/                 # 下载目录
        └── 000001_SZ/
            └── *.pdf
```

## ⚠️ 常见问题

### Q: Token 文件在哪里？
A: `C:\codes\fin\config\tushare_token.txt`

### Q: 如何获取 Token？
A: 访问 https://tushare.pro/ → 注册 → 登录 → 个人中心 → 复制 API Token

### Q: 下载失败怎么办？
A: 
1. 检查 Token 是否正确
2. 检查网络连接
3. 查看日志文件：`data/a_share/xxx/download.log`

### Q: 可以切换回 AKShare 吗？
A: 可以，使用旧脚本：
```bash
python scripts/download_all.py --codes 000001
```

## 📝 API 积分说明

Tushare Pro 采用积分制：
- **注册送 100 积分**
- **公告接口**：免费（无需积分）
- **财报数据接口**：需要 120 积分

**获取积分**：
- 每日签到：+5 积分
- 邀请好友：+50 积分/人
- 完善资料：+100 积分

**对于下载公告 PDF**：免费注册即可使用！

## 🎯 下一步

1. **注册 Tushare** - 5 分钟
2. **配置 Token** - 1 分钟
3. **测试下载** - 1 分钟
4. **批量下载** - 开始使用！

祝你使用愉快！🚀
