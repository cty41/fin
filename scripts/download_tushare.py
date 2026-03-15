#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
使用 Tushare Pro 下载上市公司 PDF 财报和公告

功能：
- 获取 A 股/港股上市公司公告列表
- 自动下载 PDF 文件
- 支持批量下载

使用方法：
python scripts/download_tushare.py --code 000001
python scripts/download_tushare.py --code 000001,000002,000003
python scripts/download_tushare.py --market a --all  # 下载全部 A 股
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
import requests
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
import time

from config.settings import (
    A_SHARE_ANNOUNCEMENT_DIR,
    HK_SHARE_ANNOUNCEMENT_DIR,
    TUSHARE_TOKEN_FILE,
)


def load_tushare_token() -> str:
    """加载 Tushare Token"""
    try:
        with open(TUSHARE_TOKEN_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        click.echo(f"❌ Tushare Token 文件不存在：{TUSHARE_TOKEN_FILE}")
        click.echo("请先设置 Token")
        sys.exit(1)


def init_tushare():
    """初始化 Tushare"""
    import tushare as ts
    token = load_tushare_token()
    ts.set_token(token)
    pro = ts.pro_api()
    return pro


def get_announcements_tushare(code: str, market: str = "a", 
                               start_date: str = None, 
                               end_date: str = None) -> list:
    """
    使用 Tushare 获取公告列表
    
    Args:
        code: 股票代码
        market: 市场（'a' 或 'hk'）
        start_date: 开始日期（YYYYMMDD）
        end_date: 结束日期（YYYYMMDD）
    
    Returns:
        公告列表
    """
    pro = init_tushare()
    
    # 默认日期范围（最近 1 年）
    if not end_date:
        end_date = datetime.now().strftime("%Y%m%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
    
    # 转换股票代码格式
    if market == "a":
        if code.startswith("6"):
            symbol = f"{code}.SH"
        else:
            symbol = f"{code}.SZ"
    else:
        # 港股
        symbol = f"{code}.HK"
    
    click.echo(f"正在获取 {symbol} 的公告列表...")
    
    try:
        # 使用 Tushare 公告接口
        df = pro.disclosure_detail(symbol=symbol, 
                                   start_date=start_date, 
                                   end_date=end_date)
        
        if df is None or len(df) == 0:
            click.echo(f"⚠️  未获取到公告")
            return []
        
        click.echo(f"✅ 成功获取 {len(df)} 条公告")
        
        # 转换为字典列表
        announcements = []
        for _, row in df.iterrows():
            ann = {
                'title': row.get('title', ''),
                'date': row.get('announce_date', row.get('date', '')),
                'url': row.get('url', ''),
            }
            announcements.append(ann)
        
        return announcements
        
    except Exception as e:
        click.echo(f"❌ 获取公告失败：{e}")
        return []


def download_pdf(url: str, save_path: Path) -> bool:
    """
    下载 PDF 文件
    
    Args:
        url: PDF 链接
        save_path: 保存路径
    
    Returns:
        是否成功
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/pdf,*/*",
        }
        
        response = requests.get(url, headers=headers, timeout=60, stream=True)
        response.raise_for_status()
        
        # 检查是否为 PDF
        content_type = response.headers.get('Content-Type', '')
        if 'pdf' not in content_type.lower() and not url.lower().endswith('.pdf'):
            click.echo(f"  ⚠️  URL 可能不是 PDF: {url}")
        
        # 保存文件
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = save_path.stat().st_size / 1024 / 1024
        click.echo(f"  ✓ 已保存：{save_path.name} ({file_size:.2f} MB)")
        return True
        
    except Exception as e:
        click.echo(f"  ❌ 下载失败：{e}")
        return False


def download_announcements(code: str, market: str = "a",
                           start_date: str = None,
                           end_date: str = None,
                           limit: int = 50,
                           skip_existing: bool = True):
    """
    下载公告 PDF
    
    Args:
        code: 股票代码
        market: 市场（'a' 或 'hk'）
        start_date: 开始日期
        end_date: 结束日期
        limit: 下载数量限制
        skip_existing: 跳过已存在的文件
    """
    click.echo(f"\n{'='*60}")
    click.echo(f"📥 开始下载 {code} 的公告 PDF")
    click.echo(f"{'='*60}")
    
    # 获取公告列表
    announcements = get_announcements_tushare(code, market, start_date, end_date)
    
    if not announcements:
        click.echo("❌ 没有可下载的公告")
        return
    
    # 确定保存目录
    if market == "a":
        save_dir = A_SHARE_ANNOUNCEMENT_DIR / code / "tushare"
    else:
        save_dir = HK_SHARE_ANNOUNCEMENT_DIR / code / "tushare"
    
    save_dir.mkdir(parents=True, exist_ok=True)
    click.echo(f"📂 保存目录：{save_dir}")
    
    # 限制数量
    if len(announcements) > limit:
        announcements = announcements[:limit]
        click.echo(f"限制下载前 {limit} 个公告")
    
    # 下载统计
    success = 0
    failed = 0
    skipped = 0
    
    click.echo(f"\n开始下载 {len(announcements)} 个 PDF...")
    
    for i, ann in enumerate(announcements, 1):
        title = ann.get('title', '未知标题')
        url = ann.get('url', '')
        date = ann.get('date', '')
        
        click.echo(f"\n[{i}/{len(announcements)}] {title[:50]}")
        
        if not url:
            click.echo("  ⚠️  缺少 URL，跳过")
            skipped += 1
            continue
        
        # 生成文件名
        safe_title = "".join(c for c in title[:50] if c.isalnum() or c in '()-. ')
        safe_title = safe_title.strip()
        if date:
            file_name = f"{date}_{safe_title}.pdf"
        else:
            file_name = f"{safe_title}.pdf"
        
        # 清理文件名
        file_name = file_name.replace(':', '_').replace('/', '_').replace('\\', '_')
        
        save_path = save_dir / file_name
        
        # 检查是否已存在
        if skip_existing and save_path.exists():
            click.echo(f"  ⚠️  文件已存在，跳过")
            skipped += 1
            continue
        
        # 下载
        if download_pdf(url, save_path):
            success += 1
        else:
            failed += 1
        
        # 礼貌延迟
        time.sleep(1)
    
    # 完成统计
    click.echo(f"\n{'='*60}")
    click.echo(f"✅ 下载完成！")
    click.echo(f"成功：{success} 个")
    click.echo(f"失败：{failed} 个")
    click.echo(f"跳过：{skipped} 个")
    click.echo(f"文件保存在：{save_dir}")


@click.command()
@click.option("--code", "-c", multiple=True, help="股票代码（可指定多个）")
@click.option("--market", "-m", type=click.Choice(["a", "hk"]), default="a", 
              help="市场类型（a=A 股，hk=港股）")
@click.option("--start-date", type=str, default=None,
              help="开始日期（YYYY-MM-DD 或 YYYYMMDD）")
@click.option("--end-date", type=str, default=None,
              help="结束日期（YYYY-MM-DD 或 YYYYMMDD）")
@click.option("--limit", "-l", type=int, default=50,
              help="下载数量限制")
@click.option("--all", "-a", "download_all", is_flag=True,
              help="下载全部股票（需要配合 --market 使用）")
def main(code, market, start_date, end_date, limit, download_all):
    """使用 Tushare 下载上市公司公告 PDF"""
    
    click.echo(f"\n{'='*60}")
    click.echo(f"📊 Tushare Pro 公告 PDF 下载器")
    click.echo(f"{'='*60}")
    
    # 检查 Token
    try:
        token = load_tushare_token()
        click.echo(f"✓ Tushare Token 已加载")
    except Exception as e:
        click.echo(f"❌ Token 加载失败：{e}")
        return
    
    # 下载全部股票
    if download_all:
        click.echo(f"\n⚠️  下载全部{market}股需要较长时间，建议分批执行")
        click.echo("此功能暂未实现，请指定具体股票代码")
        return
    
    # 检查股票代码
    if not code:
        click.echo("❌ 请指定股票代码")
        click.echo("使用示例：python scripts/download_tushare.py --code 000001")
        return
    
    # 转换日期格式
    if start_date:
        start_date = start_date.replace('-', '')
    if end_date:
        end_date = end_date.replace('-', '')
    
    # 下载每只股票
    for stock_code in code:
        download_announcements(
            code=stock_code,
            market=market,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        
        # 多只股票时延迟
        if len(code) > 1:
            time.sleep(3)


if __name__ == "__main__":
    main()