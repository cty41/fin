#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
使用东方财富网 API 下载上市公司 PDF 财报和公告

功能：
- 获取 A 股/港股上市公司公告列表
- 自动下载 PDF 文件
- 支持批量下载

数据来源：东方财富网（免费，无需 Token）

使用方法：
python scripts/download_pdf_cninfo.py --code 000001
python scripts/download_pdf_cninfo.py --code 000001,000002,000003
python scripts/download_pdf_cninfo.py --code 000001 --type annual  # 只下载年报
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
import re
import json


# 配置
SAVE_BASE_DIR = Path("./data/announcements")
SAVE_BASE_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/javascript, */*; q=0.01',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'http://quote.eastmoney.com/',
}


def get_announcements_cninfo(code: str, 
                              start_date: str = None, 
                              end_date: str = None,
                              page_size: int = 100) -> list:
    """
    使用东方财富网 API 获取公告列表
    
    Args:
        code: 股票代码（6 位数字）
        start_date: 开始日期（YYYY-MM-DD）
        end_date: 结束日期（YYYY-MM-DD）
        page_size: 每页数量
    
    Returns:
        公告列表
    """
    # 默认日期范围（最近 1 年）
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    
    # 转换日期格式
    start_date_fmt = start_date.replace('-', '')
    end_date_fmt = end_date.replace('-', '')
    
    click.echo(f"正在获取 {code} 的公告列表 ({start_date} 至 {end_date})...")
    
    all_announcements = []
    page_number = 1
    
    while True:
        try:
            # 东方财富网公告 API
            url = 'https://datacenter.eastmoney.com/securities/api/data/v1/get'
            params = {
                'reportName': 'RPT_ANSYS_SECURITIES_INFO',
                'columns': 'SECUCODE,SECURITY_CODE,SECURITY_NAME_ABBR,ANN_TITLE,ANN_DATE,ANN_TYPE,PDF_URL,ANN_DETAIL_URL',
                'filter': f'(SECURITY_CODE="{code}")(ANN_DATE>"{start_date_fmt}")(ANN_DATE<="{end_date_fmt}")',
                'pageSize': str(page_size),
                'pageNumber': str(page_number),
                'sortTypes': '-1',
                'sortColumns': 'ANN_DATE',
            }
            
            response = requests.get(url, params=params, headers=HEADERS, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('success') and data.get('result'):
                records = data['result'].get('data', [])
                
                if not records:
                    break
                
                # 转换数据格式
                for record in records:
                    ann = {
                        'code': record.get('SECURITY_CODE', ''),
                        'name': record.get('SECURITY_NAME_ABBR', ''),
                        'title': record.get('ANN_TITLE', ''),
                        'date': record.get('ANN_DATE', ''),
                        'type': record.get('ANN_TYPE', ''),
                        'url': record.get('PDF_URL', ''),
                        'detail_url': record.get('ANN_DETAIL_URL', ''),
                    }
                    all_announcements.append(ann)
                
                click.echo(f"  第 {page_number} 页：获取 {len(records)} 条公告")
                
                # 如果返回数据少于页大小，说明已经是最后一页
                if len(records) < page_size:
                    break
                
                page_number += 1
            else:
                click.echo(f"  API 返回失败：{data}")
                break
                
        except Exception as e:
            click.echo(f"  获取公告失败：{e}")
            break
        
        # 防止请求过快
        time.sleep(0.5)
    
    click.echo(f"✅ 成功获取 {len(all_announcements)} 条公告")
    return all_announcements


def filter_announcements(announcements: list, 
                         ann_type: str = None,
                         keywords: list = None) -> list:
    """
    筛选公告
    
    Args:
        announcements: 公告列表
        ann_type: 公告类型（annual=年报，interim=中报，quarterly=季报）
        keywords: 关键词列表
    
    Returns:
        筛选后的公告列表
    """
    if not ann_type and not keywords:
        return announcements
    
    filtered = []
    
    for ann in announcements:
        title = ann.get('title', '').lower()
        ann_type_field = ann.get('type', '').lower()
        
        # 按类型筛选
        if ann_type:
            if ann_type == 'annual':
                if '年报' not in ann.get('title', '') and '年度报告' not in ann.get('title', ''):
                    continue
            elif ann_type == 'interim':
                if '中报' not in ann.get('title', '') and '半年度报告' not in ann.get('title', ''):
                    continue
            elif ann_type == 'quarterly':
                if '季报' not in ann.get('title', '') and '季度报告' not in ann.get('title', ''):
                    continue
        
        # 按关键词筛选
        if keywords:
            if not any(kw.lower() in title for kw in keywords):
                continue
        
        filtered.append(ann)
    
    click.echo(f"筛选后剩余 {len(filtered)} 条公告")
    return filtered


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
        response = requests.get(url, headers=HEADERS, timeout=60, stream=True)
        response.raise_for_status()
        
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


def download_announcements(code: str,
                           start_date: str = None,
                           end_date: str = None,
                           ann_type: str = None,
                           keywords: list = None,
                           limit: int = 50,
                           skip_existing: bool = True):
    """
    下载公告 PDF
    
    Args:
        code: 股票代码
        start_date: 开始日期
        end_date: 结束日期
        ann_type: 公告类型
        keywords: 关键词列表
        limit: 下载数量限制
        skip_existing: 跳过已存在的文件
    """
    click.echo(f"\n{'='*60}")
    click.echo(f"📥 开始下载 {code} 的公告 PDF")
    click.echo(f"{'='*60}")
    
    # 获取公告列表
    announcements = get_announcements_cninfo(code, start_date, end_date)
    
    if not announcements:
        click.echo("❌ 没有可下载的公告")
        return
    
    # 筛选公告
    announcements = filter_announcements(announcements, ann_type, keywords)
    
    if not announcements:
        click.echo("❌ 筛选后没有可下载的公告")
        return
    
    # 确定保存目录
    save_dir = SAVE_BASE_DIR / code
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
        
        click.echo(f"\n[{i}/{len(announcements)}] {title[:60]}")
        
        if not url:
            click.echo("  ⚠️  缺少 URL，跳过")
            skipped += 1
            continue
        
        # 生成文件名
        safe_title = re.sub(r'[^\w\u4e00-\u9fff().\-\s]', '_', title[:50])
        safe_title = safe_title.strip()
        
        # 格式化日期
        if date:
            date_formatted = date[:10].replace('/', '-')
            file_name = f"{date_formatted}_{safe_title}.pdf"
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
        time.sleep(0.5)
    
    # 完成统计
    click.echo(f"\n{'='*60}")
    click.echo(f"✅ 下载完成！")
    click.echo(f"成功：{success} 个")
    click.echo(f"失败：{failed} 个")
    click.echo(f"跳过：{skipped} 个")
    click.echo(f"文件保存在：{save_dir}")


@click.command()
@click.option("--code", "-c", multiple=True, help="股票代码（可指定多个）")
@click.option("--start-date", type=str, default=None,
              help="开始日期（YYYY-MM-DD），默认 1 年前")
@click.option("--end-date", type=str, default=None,
              help="结束日期（YYYY-MM-DD），默认今天")
@click.option("--type", "-t", "ann_type", 
              type=click.Choice(["all", "annual", "interim", "quarterly"]),
              default="all", help="公告类型")
@click.option("--keyword", "-k", multiple=True, help="关键词筛选（可指定多个）")
@click.option("--limit", "-l", type=int, default=50, help="下载数量限制")
@click.option("--no-skip", is_flag=True, help="不跳过已存在的文件")
def main(code, start_date, end_date, ann_type, keyword, limit, no_skip):
    """使用东方财富网 API 下载上市公司公告 PDF"""
    
    click.echo(f"\n{'='*60}")
    click.echo(f"📊 上市公司公告 PDF 下载器（东方财富网 API）")
    click.echo(f"{'='*60}")
    click.echo(f"数据来源：东方财富网（免费，无需 Token）")
    
    # 检查股票代码
    if not code:
        click.echo("❌ 请指定股票代码")
        click.echo("\n使用示例:")
        click.echo("  python scripts/download_pdf_cninfo.py --code 000001")
        click.echo("  python scripts/download_pdf_cninfo.py -c 000001 -c 000002 -c 600000")
        click.echo("  python scripts/download_pdf_cninfo.py --code 000001 --type annual")
        click.echo("  python scripts/download_pdf_cninfo.py --code 000001 -k 年报 -k 财务")
        return
    
    # 处理关键词
    keywords = list(keyword) if keyword else None
    
    # 处理公告类型
    if ann_type == 'all':
        ann_type = None
    
    # 下载每只股票
    for stock_code in code:
        download_announcements(
            code=stock_code,
            start_date=start_date,
            end_date=end_date,
            ann_type=ann_type,
            keywords=keywords,
            limit=limit,
            skip_existing=not no_skip
        )
        
        # 多只股票时延迟
        if len(code) > 1:
            time.sleep(2)
    
    click.echo(f"\n✅ 全部完成！")


if __name__ == "__main__":
    main()