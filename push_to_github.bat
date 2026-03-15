@echo off
echo ========================================
echo 推送到 GitHub
echo ========================================
echo.
echo 请使用以下命令手动推送：
echo.
echo cd C:\codes\fin
echo git push -u origin master
echo.
echo 或者使用 GitHub Token:
echo git push https://YOUR_TOKEN@github.com/cty41/fin.git master
echo.
echo ========================================
echo 项目已准备就绪！
echo ========================================
echo.
echo 下一步:
echo 1. 配置 Tushare Token: config\tushare_token.txt
echo 2. 安装依赖：pip install -r requirements.txt
echo 3. 测试运行：python scripts\download_all_tushare.py --codes 000001 --limit 5
echo.
pause
