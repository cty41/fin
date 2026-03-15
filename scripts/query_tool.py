"""
命令行查询工具

功能：
- 查询股票信息（按代码、名称、行业）
- 查询财务数据
- 查询公告列表
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
import pandas as pd

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
from loguru import logger
from tabulate import tabulate

from src.stock_list import StockList, search_stocks
from src.data_fetcher import FinancialDataFetcher
from src.downloader import AnnouncementDownloader
from src.storage import DataStorage


@click.group()
def cli():
    """A 股港股数据查询工具"""
    pass


@cli.command()
@click.argument("keyword")
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--limit",
    type=int,
    default=10,
    help="显示结果数量限制"
)
def search(keyword: str, market: str, limit: int):
    """搜索股票（支持代码、名称、拼音）"""
    results = search_stocks(keyword, market)
    
    if not results:
        click.echo(f"未找到匹配的股票：{keyword}")
        return
    
    # 显示结果
    click.echo(f"\n找到 {len(results)} 只匹配的股票:\n")
    
    # 准备表格数据
    table_data = []
    for i, stock in enumerate(results[:limit]):
        row = {
            "#": i + 1,
            "代码": stock.get("code", "N/A"),
            "名称": stock.get("name", "N/A"),
        }
        # 添加行业信息（如果有）
        for col in ["行业", "industry", "板块"]:
            if col in stock:
                row["行业"] = stock[col]
                break
        table_data.append(row)
    
    # 打印表格
    if table_data:
        click.echo(tabulate(table_data, headers="keys", tablefmt="grid"))
    
    if len(results) > limit:
        click.echo(f"\n还有 {len(results) - limit} 只股票未显示（使用--limit 调整）")


@cli.command()
@click.argument("code")
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
def info(code: str, market: str):
    """查看股票详细信息"""
    sl = StockList()
    stock_info = sl.get_by_code(code, market)
    
    if not stock_info:
        click.echo(f"未找到股票：{code}")
        return
    
    click.echo(f"\n股票信息 - {stock_info.get('name', 'N/A')} ({code})\n")
    click.echo("=" * 60)
    
    # 显示基本信息
    for key, value in stock_info.items():
        if key not in ["pinyin", "pinyin_full"]:  # 跳过拼音列
            click.echo(f"{key}: {value}")
    
    click.echo("=" * 60)


@cli.command()
@click.argument("code")
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--data-type",
    type=click.Choice(["all", "indicators", "balance", "income", "cashflow", "report"]),
    default="all",
    help="数据类型"
)
@click.option(
    "--start-year",
    type=int,
    default=2020,
    help="起始年份"
)
def financial(code: str, market: str, data_type: str, start_year: int):
    """查询财务数据"""
    fetcher = FinancialDataFetcher()
    storage = DataStorage()
    
    click.echo(f"\n查询 {code} 的财务数据...\n")
    
    # 先尝试从本地加载
    if data_type in ["all", "indicators"]:
        click.echo("财务指标:")
        click.echo("-" * 60)
        df = storage.load_financial_data(code, market, "indicators")
        
        if df is None:
            # 从网络获取
            click.echo("本地无数据，正在从网络获取...")
            df = fetcher.get_a_share_financial_indicators(code, start_year)
            if df is not None and len(df) > 0:
                storage.save_financial_data(code, market, {"indicators": df})
        
        if df is not None and len(df) > 0:
            click.echo(f"获取到 {len(df)} 条记录")
            click.echo("\n最新数据:")
            click.echo(tabulate(df.head(), headers="keys", tablefmt="grid", showindex=False))
        else:
            click.echo("未获取到财务指标数据")
        
        click.echo()
    
    if data_type in ["all", "balance"]:
        click.echo("资产负债表:")
        click.echo("-" * 60)
        df = storage.load_financial_data(code, market, "balance_sheet")
        
        if df is None:
            click.echo("本地无数据，正在从网络获取...")
            df = fetcher.get_a_share_balance_sheet(code)
            if df is not None and len(df) > 0:
                storage.save_financial_data(code, market, {"balance_sheet": df})
        
        if df is not None and len(df) > 0:
            click.echo(f"获取到 {len(df)} 条记录")
            click.echo("\n最新数据:")
            click.echo(tabulate(df.head(), headers="keys", tablefmt="grid", showindex=False))
        else:
            click.echo("未获取到资产负债表数据")
        
        click.echo()
    
    if data_type in ["all", "income"]:
        click.echo("利润表:")
        click.echo("-" * 60)
        df = storage.load_financial_data(code, market, "income_statement")
        
        if df is None:
            click.echo("本地无数据，正在从网络获取...")
            df = fetcher.get_a_share_income_statement(code)
            if df is not None and len(df) > 0:
                storage.save_financial_data(code, market, {"income_statement": df})
        
        if df is not None and len(df) > 0:
            click.echo(f"获取到 {len(df)} 条记录")
            click.echo("\n最新数据:")
            click.echo(tabulate(df.head(), headers="keys", tablefmt="grid", showindex=False))
        else:
            click.echo("未获取到利润表数据")
        
        click.echo()
    
    if data_type in ["all", "cashflow"]:
        click.echo("现金流量表:")
        click.echo("-" * 60)
        df = storage.load_financial_data(code, market, "cash_flow")
        
        if df is None:
            click.echo("本地无数据，正在从网络获取...")
            df = fetcher.get_a_share_cash_flow_statement(code)
            if df is not None and len(df) > 0:
                storage.save_financial_data(code, market, {"cash_flow": df})
        
        if df is not None and len(df) > 0:
            click.echo(f"获取到 {len(df)} 条记录")
            click.echo("\n最新数据:")
            click.echo(tabulate(df.head(), headers="keys", tablefmt="grid", showindex=False))
        else:
            click.echo("未获取到现金流量表数据")


@cli.command()
@click.argument("code")
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--limit",
    type=int,
    default=20,
    help="显示结果数量限制"
)
@click.option(
    "--start-date",
    type=str,
    default=None,
    help="开始日期（YYYY-MM-DD）"
)
@click.option(
    "--end-date",
    type=str,
    default=None,
    help="结束日期（YYYY-MM-DD）"
)
def announcements(code: str, market: str, limit: int, start_date: Optional[str], end_date: Optional[str]):
    """查询公告列表"""
    downloader = AnnouncementDownloader()
    
    click.echo(f"\n查询 {code} 的公告...\n")
    
    # 获取公告列表
    if market == "a":
        announcements = downloader.get_a_share_announcements(code, start_date, end_date)
    else:
        announcements = downloader.get_hk_share_announcements(code, start_date, end_date)
    
    if not announcements:
        click.echo("未找到公告")
        return
    
    click.echo(f"找到 {len(announcements)} 条公告:\n")
    
    # 准备表格数据
    table_data = []
    for i, ann in enumerate(announcements[:limit]):
        row = {
            "#": i + 1,
            "日期": ann.get("公告日期", ann.get("日期", "N/A")),
            "标题": ann.get("公告标题", ann.get("标题", "N/A")),
        }
        table_data.append(row)
    
    # 打印表格
    if table_data:
        click.echo(tabulate(table_data, headers="keys", tablefmt="grid"))
    
    if len(announcements) > limit:
        click.echo(f"\n还有 {len(announcements) - limit} 条公告未显示")


@cli.command()
@click.option(
    "--industry",
    type=str,
    default=None,
    help="行业名称"
)
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--limit",
    type=int,
    default=20,
    help="显示结果数量限制"
)
def industry(industry: str, market: str, limit: int):
    """按行业查询股票"""
    if not industry:
        click.echo("错误：请提供行业名称（--industry）")
        return
    
    sl = StockList()
    results = sl.filter_by_industry(industry, market)
    
    if not results:
        click.echo(f"未在行业 '{industry}' 中找到股票")
        return
    
    click.echo(f"\n行业 '{industry}' 中的股票 (共 {len(results)} 只):\n")
    
    # 准备表格数据
    table_data = []
    for i, stock in enumerate(results[:limit]):
        row = {
            "#": i + 1,
            "代码": stock.get("code", "N/A"),
            "名称": stock.get("name", "N/A"),
        }
        table_data.append(row)
    
    # 打印表格
    if table_data:
        click.echo(tabulate(table_data, headers="keys", tablefmt="grid"))
    
    if len(results) > limit:
        click.echo(f"\n还有 {len(results) - limit} 只股票未显示")


if __name__ == "__main__":
    cli()
