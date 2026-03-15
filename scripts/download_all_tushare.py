#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
批量下载脚本 - 使用 Tushare Pro

功能：
- 批量下载 A 股/港股公告 PDF
- 支持按市场、股票代码筛选
- 自动重试和错误处理
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
from datetime import datetime, timedelta
from config.settings import A_SHARE_DIR, HK_SHARE_DIR, TUSHARE_TOKEN_FILE
from src.tushare_client import TushareClient
from src.downloader_tushare import TusharePDFDownloader
from src.utils import format_stock_code, create_stock_dir
from loguru import logger

@click.command()
@click.option("--market", type=click.Choice(['a', 'hk']), default='a', help="市场（A 股或港股）")
@click.option("--codes", type=str, default=None, help="股票代码列表（逗号分隔），如 000001,600519")
@click.option("--start-date", type=str, default=None, help="开始日期（YYYY-MM-DD），默认 1 年前")
@click.option("--end-date", type=str, default=None, help="结束日期（YYYY-MM-DD），默认今天")
@click.option("--limit-per-stock", type=int, default=50, help="每家公司下载数量")
@click.option("--delay", type=float, default=1.0, help="下载间隔（秒）")
def download_all(market, codes, start_date, end_date, limit_per_stock, delay):
    """批量下载公告 PDF（使用 Tushare Pro）"""
    
    # 检查 Token 文件
    if not TUSHARE_TOKEN_FILE.exists():
        click.echo(f"❌ Tushare Token 文件不存在：{TUSHARE_TOKEN_FILE}")
        click.echo(f"请先在 https://tushare.pro/ 注册并获取 Token")
        click.echo(f"然后保存到：{TUSHARE_TOKEN_FILE}")
        return
    
    # 解析股票代码
    if codes:
        stock_list = [code.strip() for code in codes.split(',')]
    else:
        # 使用示例列表
        if market == 'a':
            stock_list = ['000001', '000002', '600519', '601318']
        else:
            stock_list = ['01810', '00700', '09988']
    
    # 默认日期范围
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    
    # 格式化日期
    start_date_fmt = start_date.replace("-", "")
    end_date_fmt = end_date.replace("-", "")
    
    click.echo(f"\n{'='*60}")
    click.echo(f"📊 批量下载工具 - Tushare Pro")
    click.echo(f"{'='*60}")
    click.echo(f"市场：{'A 股' if market == 'a' else '港股'}")
    click.echo(f"公司数量：{len(stock_list)}")
    click.echo(f"日期范围：{start_date} 至 {end_date}")
    click.echo(f"每家下载：{limit_per_stock} 个")
    click.echo()
    
    # 初始化客户端
    try:
        client = TushareClient(TUSHARE_TOKEN_FILE)
    except Exception as e:
        click.echo(f"❌ 初始化失败：{e}")
        return
    
    total_stats = {
        'total_stocks': len(stock_list),
        'total_announcements': 0,
        'total_success': 0,
        'total_failed': 0,
        'total_skipped': 0,
    }
    
    for i, code in enumerate(stock_list, 1):
        click.echo(f"\n[{i}/{len(stock_list)}] 处理：{code}")
        
        try:
            # 格式化股票代码
            symbol = format_stock_code(code, market)
            
            # 获取公告列表
            click.echo(f"  正在获取公告列表...")
            news_df = client.get_announcements(symbol, start_date_fmt, end_date_fmt)
            
            if news_df.empty:
                click.echo(f"  ⚠️ 未找到公告")
                continue
            
            click.echo(f"  ✓ 找到 {len(news_df)} 条公告")
            
            # 创建保存目录
            base_dir = A_SHARE_DIR if market == 'a' else HK_SHARE_DIR
            stock_dir = create_stock_dir(base_dir, code, market)
            
            # 初始化下载器
            downloader = TusharePDFDownloader(
                stock_dir,
                timeout=60,
                delay=delay,
                max_retries=3
            )
            
            # 转换为下载列表
            pdf_list = []
            for _, row in news_df.head(limit_per_stock).iterrows():
                pdf_list.append({
                    'url': row.get('url', ''),
                    'title': row.get('title', '无标题'),
                    'date': row.get('pub_date', '')[:10].replace('-', '')
                })
            
            # 批量下载
            stats = downloader.batch_download(pdf_list, delay=delay)
            
            # 累计统计
            total_stats['total_announcements'] += stats['total']
            total_stats['total_success'] += stats['success']
            total_stats['total_failed'] += stats['failed']
            total_stats['total_skipped'] += stats['skipped']
            
        except Exception as e:
            click.echo(f"  ❌ 下载失败：{e}")
            import traceback
            traceback.print_exc()
    
    # 显示总统计
    click.echo(f"\n{'='*60}")
    click.echo(f"批量下载完成！")
    click.echo(f"{'='*60}")
    click.echo(f"公司总数：{total_stats['total_stocks']}")
    click.echo(f"公告总数：{total_stats['total_announcements']}")
    click.echo(f"成功：{total_stats['total_success']}")
    click.echo(f"失败：{total_stats['total_failed']}")
    click.echo(f"跳过：{total_stats['total_skipped']}")

if __name__ == "__main__":
    download_all()
