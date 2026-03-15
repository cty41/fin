#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Tushare PDF 下载器
"""
import requests
from pathlib import Path
import re
import time
from loguru import logger

class TusharePDFDownloader:
    """Tushare PDF 下载器"""
    
    def __init__(self, save_dir: Path, timeout: int = 60, delay: int = 1, max_retries: int = 3):
        """
        初始化下载器
        
        Args:
            save_dir: 保存目录
            timeout: 超时时间（秒）
            delay: 请求间隔（秒）
            max_retries: 最大重试次数
        """
        self.save_dir = save_dir
        self.timeout = timeout
        self.delay = delay
        self.max_retries = max_retries
        self.save_dir.mkdir(parents=True, exist_ok=True)
        
        # 配置日志
        logger.add(
            self.save_dir / "download.log",
            rotation="1 MB",
            retention="7 days",
            level="INFO"
        )
        
        logger.info(f"✓ Tushare PDF 下载器初始化成功，保存目录：{save_dir}")
    
    def download_pdf(self, url: str, file_name: str) -> bool:
        """
        下载单个 PDF
        
        Args:
            url: PDF URL
            file_name: 文件名
        
        Returns:
            bool: 是否成功
        """
        save_path = self.save_dir / file_name
        
        for attempt in range(self.max_retries):
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                    'Accept': 'application/pdf',
                }
                
                logger.info(f"下载：{file_name}")
                response = requests.get(url, headers=headers, timeout=self.timeout)
                response.raise_for_status()
                
                # 检查是否为 PDF
                content_type = response.headers.get('Content-Type', '')
                if 'pdf' not in content_type.lower() and not url.lower().endswith('.pdf'):
                    logger.warning(f"URL 可能不是 PDF: {url}")
                
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                
                file_size = save_path.stat().st_size / 1024 / 1024
                logger.success(f"✓ 已保存：{file_name} ({file_size:.2f} MB)")
                return True
                
            except Exception as e:
                logger.error(f"✗ 下载失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
        
        return False
    
    def batch_download(self, pdf_list: list, delay: float = 1.0) -> dict:
        """
        批量下载 PDF
        
        Args:
            pdf_list: PDF 列表 [{'url': str, 'title': str, 'date': str}, ...]
            delay: 下载间隔（秒）
        
        Returns:
            dict: 下载统计
        """
        stats = {
            'total': len(pdf_list),
            'success': 0,
            'failed': 0,
            'skipped': 0,
        }
        
        logger.info(f"开始批量下载 {stats['total']} 个 PDF...")
        
        for i, pdf_info in enumerate(pdf_list, 1):
            url = pdf_info.get('url', '')
            title = pdf_info.get('title', '无标题')
            date = pdf_info.get('date', '')
            
            if not url:
                logger.warning(f"跳过：{title}（无 URL）")
                stats['skipped'] += 1
                continue
            
            # 生成文件名
            safe_title = re.sub(r'[^\w\u4e00-\u9fff._-]', '_', title)[:80]
            file_name = f"{date}_{safe_title}.pdf"
            save_path = self.save_dir / file_name
            
            # 检查是否已存在
            if save_path.exists():
                logger.info(f"跳过已存在：{file_name}")
                stats['skipped'] += 1
                continue
            
            # 下载
            if self.download_pdf(url, file_name):
                stats['success'] += 1
            else:
                stats['failed'] += 1
            
            # 延迟
            if i < len(pdf_list):
                time.sleep(delay)
        
        logger.info(f"\n下载完成！")
        logger.info(f"成功：{stats['success']} 个")
        logger.info(f"失败：{stats['failed']} 个")
        logger.info(f"跳过：{stats['skipped']} 个")
        
        return stats
