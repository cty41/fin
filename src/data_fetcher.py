"""
财报数据获取模块

功能：
- 获取 A 股/港股上市公司财报数据
- 获取财务指标
- 获取年报季报披露信息

数据源：Tushare Pro
"""
import pandas as pd
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
from loguru import logger

from src.tushare_client import TushareClient

from config.settings import (
    A_SHARE_FINANCIAL_DIR,
    HK_SHARE_FINANCIAL_DIR,
    TUSHARE_TOKEN_FILE,
)


class FinancialDataFetcher:
    """财报数据获取器（基于 Tushare Pro）"""

    def __init__(self):
        """初始化 Tushare 客户端"""
        self.client = TushareClient(TUSHARE_TOKEN_FILE)
        logger.info("✓ FinancialDataFetcher 初始化成功（使用 Tushare Pro）")

    def get_a_share_financial_indicators(
        self, 
        code: str,
        start_year: int = 2010,
        end_year: int = None
    ) -> pd.DataFrame:
        """
        获取 A 股上市公司财务指标

        Args:
            code: 股票代码（6 位数字）
            start_year: 起始年份
            end_year: 结束年份（默认为当前年份）

        Returns:
            pd.DataFrame: 财务指标数据
        """
        if end_year is None:
            end_year = datetime.now().year
        
        # 格式化股票代码
        if code.startswith('6'):
            symbol = f"{code}.SH"
        else:
            symbol = f"{code}.SZ"
        
        start_date = f"{start_year}0101"
        end_date = f"{end_year}1231"
        
        logger.info(f"正在获取 A 股 {code} 的财务指标 ({start_year}-{end_year})...")
        
        try:
            return self.client.get_fina_indicator(symbol, start_date, end_date)
        
        except Exception as e:
            logger.error(f"获取财务指标失败：{e}")
            return pd.DataFrame()
    
    def get_a_share_financial_indicators_old(
        self, 
        code: str,
        start_year: int = 2010,
        end_year: int = None
    ) -> pd.DataFrame:
        """
        【旧方法 - 保留作为参考】获取 A 股上市公司财务指标
        """
        if end_year is None:
            end_year = datetime.now().year
        
        logger.info(f"正在获取 A 股 {code} 的财务指标 ({start_year}-{end_year})...")
        
        try:
            # 获取财务分析指标
            df = ak.stock_financial_analysis_indicator(symbol=code)
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的财务指标数据")
                return pd.DataFrame()
            
            # 数据清洗
            df = df.dropna(how="all")
            
            logger.info(f"成功获取 {code} 的财务指标，共 {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 财务指标失败：{e}")
            return pd.DataFrame()

    def get_a_share_report_disclosure(
        self,
        code: str
    ) -> pd.DataFrame:
        """
        获取 A 股上市公司年报季报披露信息

        Args:
            code: 股票代码

        Returns:
            pd.DataFrame: 报告披露信息
        """
        logger.info(f"正在获取 A 股 {code} 的报告披露信息...")
        
        try:
            df = ak.stock_report_disclosure(symbol=code)
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的报告披露信息")
                return pd.DataFrame()
            
            logger.info(f"成功获取 {code} 的报告披露信息，共 {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 报告披露信息失败：{e}")
            return pd.DataFrame()

    def get_a_share_balance_sheet(
        self,
        code: str
    ) -> pd.DataFrame:
        """
        获取 A 股上市公司资产负债表

        Args:
            code: 股票代码

        Returns:
            pd.DataFrame: 资产负债表
        """
        logger.info(f"正在获取 A 股 {code} 的资产负债表...")
        
        try:
            df = ak.stock_financial_report_sina(symbol=code, flag="资产负债表")
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的资产负债表")
                return pd.DataFrame()
            
            logger.info(f"成功获取 {code} 的资产负债表")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 资产负债表失败：{e}")
            return pd.DataFrame()

    def get_a_share_income_statement(
        self,
        code: str
    ) -> pd.DataFrame:
        """
        获取 A 股上市公司利润表

        Args:
            code: 股票代码

        Returns:
            pd.DataFrame: 利润表
        """
        logger.info(f"正在获取 A 股 {code} 的利润表...")
        
        try:
            df = ak.stock_financial_report_sina(symbol=code, flag="利润表")
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的利润表")
                return pd.DataFrame()
            
            logger.info(f"成功获取 {code} 的利润表")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 利润表失败：{e}")
            return pd.DataFrame()

    def get_a_share_cash_flow_statement(
        self,
        code: str
    ) -> pd.DataFrame:
        """
        获取 A 股上市公司现金流量表

        Args:
            code: 股票代码

        Returns:
            pd.DataFrame: 现金流量表
        """
        logger.info(f"正在获取 A 股 {code} 的现金流量表...")
        
        try:
            df = ak.stock_financial_report_sina(symbol=code, flag="现金流量表")
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的现金流量表")
                return pd.DataFrame()
            
            logger.info(f"成功获取 {code} 的现金流量表")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 现金流量表失败：{e}")
            return pd.DataFrame()

    def get_hk_share_financial_report(
        self,
        code: str
    ) -> pd.DataFrame:
        """
        获取港股上市公司财务报告

        Args:
            code: 股票代码（5 位数字，如 00700）

        Returns:
            pd.DataFrame: 财务报告数据
        """
        logger.info(f"正在获取港股 {code} 的财务报告...")
        
        try:
            # 港股财务数据 - 使用正确的接口
            df = ak.stock_financial_hk_report_em(symbol=code)
            
            if df is None or len(df) == 0:
                logger.warning(f"未获取到 {code} 的财务报告")
                return pd.DataFrame()
            
            logger.info(f"成功获取 {code} 的财务报告")
            return df
            
        except Exception as e:
            logger.error(f"获取 {code} 财务报告失败：{e}")
            return pd.DataFrame()

    def get_a_share_annual_report(
        self,
        code: str,
        year: int
    ) -> Dict[str, pd.DataFrame]:
        """
        获取 A 股上市公司年报（完整版）

        Args:
            code: 股票代码
            year: 年份

        Returns:
            Dict[str, pd.DataFrame]: 包含三大报表的字典
        """
        logger.info(f"正在获取 A 股 {code} {year}年年报...")
        
        reports = {}
        
        # 获取三大报表
        reports["balance_sheet"] = self.get_a_share_balance_sheet(code)
        reports["income_statement"] = self.get_a_share_income_statement(code)
        reports["cash_flow"] = self.get_a_share_cash_flow_statement(code)
        
        # 获取财务指标
        reports["indicators"] = self.get_a_share_financial_indicators(code, year, year)
        
        logger.info(f"成功获取 {code} {year}年年报")
        return reports

    def fetch_all_financial_data(
        self,
        code: str,
        market: str = "a",
        start_year: int = 2010
    ) -> Dict[str, pd.DataFrame]:
        """
        获取某只股票的全部财务数据

        Args:
            code: 股票代码
            market: 市场（'a' 或 'hk'）
            start_year: 起始年份

        Returns:
            Dict[str, pd.DataFrame]: 财务数据字典
        """
        logger.info(f"开始获取 {market}股 {code} 的全部财务数据...")
        
        all_data = {}
        
        if market == "a":
            # A 股数据
            all_data["indicators"] = self.get_a_share_financial_indicators(code, start_year)
            all_data["report_disclosure"] = self.get_a_share_report_disclosure(code)
            all_data["balance_sheet"] = self.get_a_share_balance_sheet(code)
            all_data["income_statement"] = self.get_a_share_income_statement(code)
            all_data["cash_flow"] = self.get_a_share_cash_flow_statement(code)
            
        elif market == "hk":
            # 港股数据
            all_data["financial_report"] = self.get_hk_share_financial_report(code)
        
        # 统计成功获取的数据
        success_count = sum(1 for v in all_data.values() if v is not None and len(v) > 0)
        logger.info(f"成功获取 {success_count} 项财务数据")
        
        return all_data


# 便捷函数
def get_financial_data(code: str, market: str = "a") -> Dict[str, pd.DataFrame]:
    """快速获取股票财务数据"""
    fetcher = FinancialDataFetcher()
    return fetcher.fetch_all_financial_data(code, market)


if __name__ == "__main__":
    # 测试代码
    fetcher = FinancialDataFetcher()
    
    # 测试获取 A 股财务数据
    print("测试获取 000001 的财务数据...")
    data = fetcher.fetch_all_financial_data("000001", market="a")
    
    for key, df in data.items():
        if df is not None and len(df) > 0:
            print(f"\n{key}:")
            print(df.head())
            print(f"数据量：{len(df)} 行")
