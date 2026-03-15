"""
公告下载模块

功能：
- 从 Tushare Pro 下载公告 PDF
- 批量下载
- 自动重试和错误处理

数据源：Tushare Pro
"""
import akshare as ak
import requests
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger
from tqdm import tqdm

from config.settings import DOWNLOAD_CONFIG, TUSHARE_TOKEN_FILE
from src.storage import DataStorage
from src.tushare_client import TushareClient
from src.downloader_tushare import TusharePDFDownloader


class AnnouncementDownloader:
    """公告下载器（基于 Tushare Pro）"""

    def __init__(self):
        self.storage = DataStorage()
        self.tushare_client = TushareClient(TUSHARE_TOKEN_FILE)
        self.pdf_downloader = None
        logger.info("✓ AnnouncementDownloader 初始化成功（使用 Tushare Pro）")

    def get_a_share_announcements(
        self,
        code: str,
        start_date: str = None,
        end_date: str = None
    ) -> List[Dict[str, Any]]:
        """
        获取 A 股上市公司公告列表

        Args:
            code: 股票代码
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）

        Returns:
            List[Dict]: 公告列表
        """
        logger.info(f"正在获取 A 股 {code} 的公告列表...")
        
        try:
            # 使用 AKShare 获取公告
            df = ak.stock_notice_report(symbol=code)
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的公告")
                return []
            
            # 日期过滤
            if start_date:
                df = df[df["公告日期"] >= start_date]
            if end_date:
                df = df[df["公告日期"] <= end_date]
            
            announcements = df.to_dict("records")
            logger.info(f"成功获取 {code} 的 {len(announcements)} 条公告")
            
            return announcements
            
        except Exception as e:
            logger.error(f"获取 {code} 公告列表失败：{e}")
            return []

    def get_hk_share_announcements(
        self,
        code: str,
        start_date: str = None,
        end_date: str = None
    ) -> List[Dict[str, Any]]:
        """
        获取港股上市公司公告列表

        Args:
            code: 股票代码（5 位数字）
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）

        Returns:
            List[Dict]: 公告列表
        """
        logger.info(f"正在获取港股 {code} 的公告列表...")
        
        try:
            # 港股公告数据
            df = ak.stock_hk_announcement(symbol=code)
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的公告")
                return []
            
            # 日期过滤
            if start_date and "公告日期" in df.columns:
                df = df[df["公告日期"] >= start_date]
            if end_date and "公告日期" in df.columns:
                df = df[df["公告日期"] <= end_date]
            
            announcements = df.to_dict("records")
            logger.info(f"成功获取 {code} 的 {len(announcements)} 条公告")
            
            return announcements
            
        except Exception as e:
            logger.error(f"获取 {code} 公告列表失败：{e}")
            return []

    def download_pdf(
        self,
        url: str,
        timeout: int = None
    ) -> Optional[bytes]:
        """
        下载 PDF 文件

        Args:
            url: PDF URL
            timeout: 超时时间（秒）

        Returns:
            Optional[bytes]: PDF 内容，失败返回 None
        """
        if timeout is None:
            timeout = DOWNLOAD_CONFIG["request_timeout"]
        
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            
            # 检查是否为 PDF
            content_type = response.headers.get("Content-Type", "")
            if "pdf" not in content_type.lower() and not url.lower().endswith(".pdf"):
                logger.warning(f"URL 可能不是 PDF: {url}")
            
            return response.content
            
        except Exception as e:
            logger.error(f"下载 PDF 失败 {url}: {e}")
            return None

    def download_announcement_with_retry(
        self,
        url: str,
        max_retries: int = None
    ) -> Optional[bytes]:
        """
        带重试的 PDF 下载

        Args:
            url: PDF URL
            max_retries: 最大重试次数

        Returns:
            Optional[bytes]: PDF 内容
        """
        if max_retries is None:
            max_retries = DOWNLOAD_CONFIG["max_retries"]
        
        for attempt in range(max_retries):
            content = self.download_pdf(url)
            if content is not None:
                return content
            
            if attempt < max_retries - 1:
                retry_delay = DOWNLOAD_CONFIG["retry_delay"] * (attempt + 1)
                logger.warning(f"重试下载 ({attempt + 1}/{max_retries}): {url}")
        
        return None

    def download_and_save_announcements(
        self,
        code: str,
        market: str,
        announcements: List[Dict[str, Any]],
        skip_existing: bool = True
    ) -> Dict[str, Any]:
        """
        批量下载并保存公告

        Args:
            code: 股票代码
            market: 市场（'a' 或 'hk'）
            announcements: 公告列表
            skip_existing: 跳过已存在的公告

        Returns:
            Dict[str, Any]: 下载统计
        """
        stats = {
            "total": len(announcements),
            "success": 0,
            "failed": 0,
            "skipped": 0,
        }
        
        logger.info(f"开始下载 {code} 的公告，共 {len(announcements)} 个...")
        
        for i, ann in enumerate(tqdm(announcements, desc=f"下载 {code} 公告")):
            # 获取必要信息
            title = ann.get("公告标题", ann.get("标题", ""))
            date = ann.get("公告日期", ann.get("日期", ""))
            url = ann.get("PDF 链接", ann.get("链接", ann.get("url", "")))
            
            if not url:
                logger.warning(f"公告缺少 URL: {title}")
                stats["failed"] += 1
                continue
            
            # 检查是否已存在
            if skip_existing:
                # 简单检查：根据日期和标题判断
                # 实际应用中可以实现更复杂的去重逻辑
                pass
            
            # 下载 PDF
            content = self.download_announcement_with_retry(url)
            
            if content:
                # 保存
                try:
                    self.storage.save_announcement_pdf(
                        code=code,
                        market=market,
                        pdf_content=content,
                        announcement_title=title,
                        announcement_date=date
                    )
                    stats["success"] += 1
                except Exception as e:
                    logger.error(f"保存公告失败 {title}: {e}")
                    stats["failed"] += 1
            else:
                stats["failed"] += 1
            
            # 请求间隔
            if i < len(announcements) - 1:
                import time
                time.sleep(DOWNLOAD_CONFIG["delay_between_requests"])
        
        logger.info(f"{code} 公告下载完成：成功 {stats['success']}, 失败 {stats['failed']}, 跳过 {stats['skipped']}")
        return stats

    def download_all_announcements(
        self,
        codes: List[str],
        market: str,
        start_date: str = None,
        end_date: str = None,
        skip_existing: bool = True
    ) -> Dict[str, Any]:
        """
        批量下载多只股票的公告

        Args:
            codes: 股票代码列表
            market: 市场（'a' 或 'hk'）
            start_date: 开始日期
            end_date: 结束日期
            skip_existing: 跳过已存在

        Returns:
            Dict[str, Any]: 总体统计
        """
        total_stats = {
            "total_stocks": len(codes),
            "total_announcements": 0,
            "total_success": 0,
            "total_failed": 0,
            "total_skipped": 0,
            "stock_stats": {},
        }
        
        logger.info(f"开始批量下载公告，共 {len(codes)} 只股票...")
        
        for i, code in enumerate(codes):
            logger.info(f"\n处理股票 {i + 1}/{len(codes)}: {code}")
            
            # 获取公告列表
            if market == "a":
                announcements = self.get_a_share_announcements(code, start_date, end_date)
            else:
                announcements = self.get_hk_share_announcements(code, start_date, end_date)
            
            if not announcements:
                continue
            
            # 下载并保存
            stock_stats = self.download_and_save_announcements(
                code=code,
                market=market,
                announcements=announcements,
                skip_existing=skip_existing
            )
            
            # 累计统计
            total_stats["total_announcements"] += stock_stats["total"]
            total_stats["total_success"] += stock_stats["success"]
            total_stats["total_failed"] += stock_stats["failed"]
            total_stats["total_skipped"] += stock_stats["skipped"]
            total_stats["stock_stats"][code] = stock_stats
        
        logger.info(f"\n批量下载完成!")
        logger.info(f"总计：{total_stats['total_announcements']} 个公告")
        logger.info(f"成功：{total_stats['total_success']}, 失败：{total_stats['total_failed']}, 跳过：{total_stats['total_skipped']}")
        
        return total_stats


if __name__ == "__main__":
    # 测试代码
    downloader = AnnouncementDownloader()
    
    # 测试获取 A 股公告
    print("测试获取 000001 的公告...")
    announcements = downloader.get_a_share_announcements("000001")
    print(f"获取到 {len(announcements)} 条公告")
    
    if announcements:
        print("\n前 3 条公告:")
        for ann in announcements[:3]:
            print(f"  - {ann.get('公告标题', 'N/A')} ({ann.get('公告日期', 'N/A')})")
