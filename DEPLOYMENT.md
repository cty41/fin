# 部署指南

## 📦 推送到 GitHub

### 方法 1：使用 GitHub Token（推荐）

1. **获取 GitHub Token**
   - 访问 https://github.com/settings/tokens
   - 点击 "Generate new token (classic)"
   - 选择权限：`repo`（全部勾选）
   - 生成并复制 Token

2. **推送代码**
```bash
cd C:\codes\fin
git push https://YOUR_TOKEN@github.com/cty41/fin.git master
```

### 方法 2：使用 SSH

1. **生成 SSH Key**
```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

2. **添加 SSH Key 到 GitHub**
   - 复制公钥：`cat ~/.ssh/id_ed25519.pub`
   - 访问 https://github.com/settings/keys
   - 点击 "New SSH key" 并粘贴

3. **推送代码**
```bash
cd C:\codes\fin
git remote set-url origin git@github.com:cty41/fin.git
git push -u origin master
```

### 方法 3：使用 Git Credential Manager

Windows 用户可以使用 Git Credential Manager 自动处理认证：

```bash
cd C:\codes\fin
git push -u origin master
# 会弹出浏览器进行 GitHub 登录
```

---

## 📥 从 GitHub 安装

### 克隆项目
```bash
git clone https://github.com/cty41/fin.git
cd fin
```

### 安装依赖
```bash
pip install -r requirements.txt
```

### 配置 Token
```bash
# 复制示例文件
cp config/tushare_token.txt.example config/tushare_token.txt

# 编辑文件，填入你的 Token
notepad config/tushare_token.txt
```

### 测试运行
```bash
# 测试下载
python scripts/download_all_tushare.py --codes 000001 --limit 5

# 测试查询
python scripts/query_tool.py info 000001
```

---

## 🔧 常见问题

### Q: 推送失败 "Authentication failed"
A: 使用 GitHub Token 而不是密码。访问 https://github.com/settings/tokens 生成 Token。

### Q: 推送失败 "Permission denied"
A: 确保你是仓库所有者或有写入权限。

### Q: 文件太大无法推送
A: `.gitignore` 已配置忽略大数据文件。如果仍有问题，检查是否有大文件被误提交。

### Q: 如何更新远程仓库
A: 
```bash
git add .
git commit -m "更新说明"
git push
```

---

## 📊 项目统计

- **核心代码**: ~100 KB
- **文件数**: 18 个
- **依赖**: 6 个 Python 包
- **数据源**: Tushare Pro（统一）

---

## ✅ 检查清单

推送前检查：
- [ ] Token 文件已添加到 `.gitignore`
- [ ] 大数据文件已忽略
- [ ] README 文档已更新
- [ ] requirements.txt 已更新
- [ ] 测试通过

推送后检查：
- [ ] GitHub 仓库已更新
- [ ] 文件完整性检查
- [ ] README 显示正常

---

## 🚀 下一步

1. **配置 CI/CD**（可选）
   - GitHub Actions 自动测试
   - 自动发布

2. **添加 Issue 模板**
   - Bug 报告模板
   - 功能请求模板

3. **编写 Wiki**
   - 详细使用教程
   - API 文档
   - 常见问题

---

祝你部署成功！🎉
