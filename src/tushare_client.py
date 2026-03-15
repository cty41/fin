#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Tushare Pro API 客户端封装
"""
import tushare as ts
import pandas as pd
from pathlib import Path
import time
from loguru import logger

class TushareClient:
    """Tushare API 客户端"""
    
    def __init__(self, token_file: Path = None):
        """
        初始化客户端
        
        Args:
            token_file: Token 文件路径，默认从 config/tushare_token.txt 读取
        """
        if token_file is None:
            # 默认从项目根目录读取
            token_file = Path(__file__).parent.parent / "config" / "tushare_token.txt"
        
        # 读取 Token
        if not token_file.exists():
            raise FileNotFoundError(
                f"Tushare Token 文件不存在：{token_file}\n"
                f"请先在 https://tushare.pro/ 注册并获取 Token，然后保存到 {token_file}"
            )
        
        with open(token_file, 'r', encoding='utf-8') as f:
            token = f.read().strip()
        
        if not token:
            raise ValueError("Tushare Token 为空，请检查配置文件")
        
        # 初始化 Tushare
        ts.set_token(token)
        self.pro = ts.pro_api()
        
        # 请求频率控制
        self.request_count = 0
        self.last_request_time = 0
        self.delay = 1.0  # 默认 1 秒间隔
        
        logger.info("✓ Tushare 客户端初始化成功")
    
    def _rate_limit(self):
        """请求频率限制"""
        now = time.time()
        if now - self.last_request_time < self.delay:
            sleep_time = self.delay - (now - self.last_request_time)
            time.sleep(sleep_time)
        self.last_request_time = time.time()
        self.request_count += 1
    
    def get_announcements(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取公告列表
        
        Args:
            symbol: 股票代码 (如 000001.SZ)
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
        
        Returns:
            DataFrame: 公告列表
        """
        self._rate_limit()
        logger.info(f"正在获取 {symbol} 的公告列表...")
        
        try:
            df = self.pro.news(symbol=symbol, start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条公告")
            return df
        except Exception as e:
            logger.error(f"✗ 获取公告失败：{e}")
            return pd.DataFrame()
    
    def get_disclosure_dates(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取财报披露日期
        
        Args:
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
        
        Returns:
            DataFrame: 披露日期列表
        """
        self._rate_limit()
        logger.info(f"正在获取财报披露日期...")
        
        try:
            df = self.pro.disclosure_date(start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"✗ 获取披露日期失败：{e}")
            return pd.DataFrame()
    
    def get_fina_indicator(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取财务指标
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            DataFrame: 财务指标
        """
        self._rate_limit()
        logger.info(f"正在获取 {ts_code} 的财务指标...")
        
        try:
            df = self.pro.fina_indicator(ts_code=ts_code, start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"✗ 获取财务指标失败：{e}")
            return pd.DataFrame()
    
    def get_balance_sheet(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取资产负债表
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            DataFrame: 资产负债表
        """
        self._rate_limit()
        logger.info(f"正在获取 {ts_code} 的资产负债表...")
        
        try:
            df = self.pro.balancesheet(ts_code=ts_code, start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"✗ 获取资产负债表失败：{e}")
            return pd.DataFrame()
    
    def get_income_statement(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取利润表
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            DataFrame: 利润表
        """
        self._rate_limit()
        logger.info(f"正在获取 {ts_code} 的利润表...")
        
        try:
            df = self.pro.income(ts_code=ts_code, start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"✗ 获取利润表失败：{e}")
            return pd.DataFrame()
    
    def get_cash_flow(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取现金流量表
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            DataFrame: 现金流量表
        """
        self._rate_limit()
        logger.info(f"正在获取 {ts_code} 的现金流量表...")
        
        try:
            df = self.pro.cashflow(ts_code=ts_code, start_date=start_date, end_date=end_date)
            logger.info(f"✓ 成功获取 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"✗ 获取现金流量表失败：{e}")
            return pd.DataFrame()
    
    def get_stock_list(self, exchange: str = '') -> pd.DataFrame:
        """
        获取股票列表
        
        Args:
            exchange: 交易所 (SSE=上交所，SZSE=深交所，BSE=北交所，空=全部)
        
        Returns:
            DataFrame: 股票列表
        """
        self._rate_limit()
        logger.info(f"正在获取股票列表...")
        
        try:
            df = self.pro.stock_basic(exchange=exchange, list_status='L')
            logger.info(f"✓ 成功获取 {len(df)} 只股票")
            return df
        except Exception as e:
            logger.error(f"✗ 获取股票列表失败：{e}")
            return pd.DataFrame()
