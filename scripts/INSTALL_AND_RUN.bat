@echo off
chcp 65001 >nul
echo ============================================================
echo 港股财报 PDF 自动下载工具 - 安装向导
echo ============================================================
echo.

echo [步骤 1/3] 安装 Playwright...
echo.
pip install playwright
if errorlevel 1 (
    echo ❌ Playwright 安装失败
    pause
    exit /b 1
)
echo ✓ Playwright 安装成功
echo.

echo [步骤 2/3] 安装浏览器驱动...
echo.
playwright install chromium
if errorlevel 1 (
    echo ❌ 浏览器驱动安装失败
    pause
    exit /b 1
)
echo ✓ 浏览器驱动安装成功
echo.

echo [步骤 3/3] 验证安装...
echo.
python -c "from playwright.sync_api import sync_playwright; print('✓ 验证成功')"
if errorlevel 1 (
    echo ❌ 验证失败
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✅ 安装完成！
echo ============================================================
echo.
echo 使用方法:
echo   python scripts/download_pdfs_auto.py 01810
echo.
echo 示例:
echo   python scripts/download_pdfs_auto.py 01810 --limit 10
echo   python scripts/download_pdfs_auto.py 01810 --headless --limit 50
echo.
echo 详细说明请查看：自动下载工具安装指南.md
echo.
pause
