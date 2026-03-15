"""
批量下载全部 A 股/港股数据脚本

功能：
- 下载全部或部分股票的财报数据
- 下载全部或部分股票的公告
- 支持断点续传
- 支持增量更新
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import time

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
from loguru import logger
from tqdm import tqdm

from config.settings import (
    LOG_FORMAT,
    LOG_LEVEL,
    A_SHARE_FINANCIAL_DIR,
    HK_SHARE_FINANCIAL_DIR,
)
from src.stock_list import StockList
from src.data_fetcher import FinancialDataFetcher
from src.downloader import AnnouncementDownloader
from src.storage import DataStorage


# 配置日志
logger.remove()
logger.add(
    sys.stdout,
    format=LOG_FORMAT,
    level=LOG_LEVEL,
)
logger.add(
    "logs/download_{time:YYYY-MM-DD}.log",
    format=LOG_FORMAT,
    level=LOG_LEVEL,
    rotation="1 day",
)


@click.group()
def cli():
    """批量下载 A 股/港股财报和公告"""
    pass


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk", "all"]),
    default="a",
    help="市场选择：a=A 股，hk=港股，all=全部"
)
@click.option(
    "--codes",
    type=str,
    default=None,
    help="指定股票代码（逗号分隔），不填则下载全部"
)
@click.option(
    "--start-year",
    type=int,
    default=2010,
    help="起始年份（默认 2010）"
)
@click.option(
    "--skip-existing",
    is_flag=True,
    default=True,
    help="跳过已存在的数据"
)
@click.option(
    "--download-announcements",
    is_flag=True,
    default=False,
    help="是否下载公告 PDF"
)
def financial(
    market: str,
    codes: Optional[str],
    start_year: int,
    skip_existing: bool,
    download_announcements: bool
):
    """下载财报数据"""
    logger.info("=" * 60)
    logger.info("开始批量下载财报数据")
    logger.info(f"市场：{market}")
    logger.info(f"起始年份：{start_year}")
    logger.info("=" * 60)
    
    # 初始化
    stock_list = StockList()
    fetcher = FinancialDataFetcher()
    storage = DataStorage()
    downloader = AnnouncementDownloader()
    
    # 获取股票列表
    if codes:
        # 使用指定的股票代码
        stock_codes = [c.strip() for c in codes.split(",")]
    else:
        # 获取全部股票
        stock_codes = []
        if market in ["a", "all"]:
            logger.info("获取 A 股列表...")
            a_df = stock_list.load_a_share_list()
            stock_codes.extend(a_df["code"].tolist())
        
        if market in ["hk", "all"]:
            logger.info("获取港股列表...")
            hk_df = stock_list.load_hk_share_list()
            if "code" in hk_df.columns:
                stock_codes.extend(hk_df["code"].astype(str).tolist())
    
    logger.info(f"共获取 {len(stock_codes)} 只股票")
    
    # 统计
    total_stats = {
        "total": len(stock_codes),
        "success": 0,
        "failed": 0,
        "skipped": 0,
    }
    
    # 开始下载
    for i, code in enumerate(tqdm(stock_codes, desc="下载财报")):
        try:
            # 确定市场
            if market == "a":
                stock_market = "a"
            elif market == "hk":
                stock_market = "hk"
            else:
                # 自动判断（A 股 6 位，港股通常 5 位）
                stock_market = "a" if len(code) == 6 else "hk"
            
            # 检查是否已存在
            if skip_existing:
                saved_stocks = storage.get_all_saved_stocks(stock_market)
                if code in saved_stocks:
                    logger.debug(f"跳过已存在的股票：{code}")
                    total_stats["skipped"] += 1
                    continue
            
            # 获取财务数据
            logger.debug(f"处理股票 {i + 1}/{len(stock_codes)}: {code}")
            financial_data = fetcher.fetch_all_financial_data(
                code=code,
                market=stock_market,
                start_year=start_year
            )
            
            # 保存数据
            if financial_data:
                storage.save_financial_data(
                    code=code,
                    market=stock_market,
                    data_dict=financial_data
                )
                total_stats["success"] += 1
            
            # 下载公告（可选）
            if download_announcements:
                try:
                    if stock_market == "a":
                        announcements = downloader.get_a_share_announcements(code)
                    else:
                        announcements = downloader.get_hk_share_announcements(code)
                    
                    if announcements:
                        downloader.download_and_save_announcements(
                            code=code,
                            market=stock_market,
                            announcements=announcements
                        )
                except Exception as e:
                    logger.error(f"下载 {code} 公告失败：{e}")
            
            # 延迟避免请求过快
            if i < len(stock_codes) - 1:
                time.sleep(1)
                
        except Exception as e:
            logger.error(f"处理 {code} 失败：{e}")
            total_stats["failed"] += 1
    
    # 输出统计
    logger.info("=" * 60)
    logger.info("下载完成!")
    logger.info(f"总计：{total_stats['total']} 只股票")
    logger.info(f"成功：{total_stats['success']}")
    logger.info(f"失败：{total_stats['failed']}")
    logger.info(f"跳过：{total_stats['skipped']}")
    logger.info("=" * 60)


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk", "all"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--codes",
    type=str,
    default=None,
    help="指定股票代码（逗号分隔）"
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
def announcements(
    market: str,
    codes: Optional[str],
    start_date: Optional[str],
    end_date: Optional[str]
):
    """下载公告 PDF"""
    logger.info("=" * 60)
    logger.info("开始批量下载公告")
    logger.info(f"市场：{market}")
    logger.info(f"日期范围：{start_date} 至 {end_date}")
    logger.info("=" * 60)
    
    # 初始化
    stock_list = StockList()
    downloader = AnnouncementDownloader()
    
    # 获取股票列表
    if codes:
        stock_codes = [c.strip() for c in codes.split(",")]
    else:
        stock_codes = []
        if market in ["a", "all"]:
            logger.info("获取 A 股列表...")
            a_df = stock_list.load_a_share_list()
            stock_codes.extend(a_df["code"].tolist())
        
        if market in ["hk", "all"]:
            logger.info("获取港股列表...")
            hk_df = stock_list.load_hk_share_list()
            if "code" in hk_df.columns:
                stock_codes.extend(hk_df["code"].astype(str).tolist())
    
    logger.info(f"共获取 {len(stock_codes)} 只股票")
    
    # 批量下载
    total_stats = downloader.download_all_announcements(
        codes=stock_codes,
        market=market if market != "all" else "a",
        start_date=start_date,
        end_date=end_date,
        skip_existing=True
    )
    
    logger.info("=" * 60)
    logger.info("公告下载完成!")
    logger.info(f"总计：{total_stats['total_announcements']} 个公告")
    logger.info(f"成功：{total_stats['total_success']}")
    logger.info(f"失败：{total_stats['total_failed']}")
    logger.info(f"跳过：{total_stats['total_skipped']}")
    logger.info("=" * 60)


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
def stats(market: str):
    """查看存储统计"""
    storage = DataStorage()
    stats = storage.get_storage_stats(market)
    
    logger.info("=" * 60)
    logger.info(f"{market}股市场数据存储统计")
    logger.info("=" * 60)
    logger.info(f"财报数据:")
    logger.info(f"  - 股票数量：{stats['financial_stocks']}")
    logger.info(f"  - 文件数量：{stats['financial_files']}")
    logger.info(f"  - 存储空间：{stats['financial_size_mb']:.2f} MB")
    logger.info(f"公告数据:")
    logger.info(f"  - 股票数量：{stats['announcement_stocks']}")
    logger.info(f"  - 文件数量：{stats['announcement_files']}")
    logger.info(f"  - 存储空间：{stats['announcement_size_mb']:.2f} MB")
    logger.info("=" * 60)


if __name__ == "__main__":
    cli()
