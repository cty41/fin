"""
股票列表管理模块

功能：
- 获取并缓存 A 股/港股股票列表
- 支持按代码、名称、行业查询
- 支持拼音首字母搜索
"""
import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict, Any
from loguru import logger
from pypinyin import lazy_pinyin

import akshare as ak

from config.settings import (
    A_SHARE_STOCK_LIST_FILE,
    HK_SHARE_STOCK_LIST_FILE,
)


class StockList:
    """股票列表管理器"""

    def __init__(self):
        self.a_share_df: Optional[pd.DataFrame] = None
        self.hk_share_df: Optional[pd.DataFrame] = None

    def update_a_share_list(self) -> pd.DataFrame:
        """
        更新 A 股股票列表

        Returns:
            pd.DataFrame: A 股股票列表
        """
        logger.info("正在获取 A 股股票列表...")
        
        max_retries = 3
        retry_delay = 2  # seconds
        
        for attempt in range(max_retries):
            try:
                # 获取 A 股股票代码和名称
                stock_df = ak.stock_info_a_code_name()
                
                # 验证数据是否有效
                if stock_df is None or len(stock_df) == 0:
                    raise ValueError("获取到的数据为空")
                
                logger.info(f"成功获取 A 股基础数据，共 {len(stock_df)} 条记录")
                
                # 获取 A 股实时行情（包含行业信息）
                logger.info("正在获取 A 股行业信息...")
                try:
                    spot_df = ak.stock_zh_a_spot()
                    # 合并数据
                    if "行业" in spot_df.columns:
                        stock_df = stock_df.merge(
                            spot_df[["代码", "行业"]],
                            left_on="code",
                            right_on="代码",
                            how="left"
                        )
                        logger.info(f"成功获取行业信息，{len([c for c in spot_df.columns if c == '行业'])} 条记录")
                except Exception as e:
                    logger.warning(f"获取行业信息失败：{e}")
                
                # 添加拼音列（用于拼音搜索）
                stock_df["pinyin"] = stock_df["name"].apply(
                    lambda x: "".join([p[0] for p in lazy_pinyin(x)])
                )
                stock_df["pinyin_full"] = stock_df["name"].apply(
                    lambda x: " ".join(lazy_pinyin(x))
                )
                
                # 保存到本地
                stock_df.to_parquet(A_SHARE_STOCK_LIST_FILE, index=False)
                logger.info(f"A 股股票列表已保存到 {A_SHARE_STOCK_LIST_FILE}")
                logger.info(f"共获取 {len(stock_df)} 只 A 股股票")
                
                self.a_share_df = stock_df
                return stock_df
                
            except Exception as e:
                error_msg = f"获取 A 股股票列表失败 (尝试 {attempt + 1}/{max_retries}): {e}"
                logger.error(error_msg)
                
                if attempt < max_retries - 1:
                    logger.info(f"将在 {retry_delay} 秒后重试...")
                    import time
                    time.sleep(retry_delay)
                else:
                    logger.error("已达到最大重试次数，获取 A 股列表失败")
                    raise

    def update_hk_share_list(self) -> pd.DataFrame:
        """
        更新港股股票列表

        Returns:
            pd.DataFrame: 港股股票列表
        """
        logger.info("正在获取港股股票列表...")
        
        max_retries = 3
        retry_delay = 2  # seconds
        
        for attempt in range(max_retries):
            try:
                # 获取港股实时行情
                stock_df = ak.stock_hk_spot()
                
                # 验证数据是否有效
                if stock_df is None or len(stock_df) == 0:
                    raise ValueError("获取到的数据为空")
                
                logger.info(f"成功获取港股数据，共 {len(stock_df)} 条记录")
                
                # 标准化列名
                rename_cols = {}
                if "代码" in stock_df.columns:
                    rename_cols["代码"] = "code"
                # 港股数据中是"中文名称"而不是"名称"
                if "中文名称" in stock_df.columns:
                    rename_cols["中文名称"] = "name"
                elif "名称" in stock_df.columns:
                    rename_cols["名称"] = "name"
                if "行业" in stock_df.columns:
                    rename_cols["行业"] = "industry"
                
                stock_df = stock_df.rename(columns=rename_cols)
                
                # 添加拼音列
                if "name" in stock_df.columns:
                    stock_df["pinyin"] = stock_df["name"].apply(
                        lambda x: "".join([p[0] for p in lazy_pinyin(str(x))])
                    )
                    stock_df["pinyin_full"] = stock_df["name"].apply(
                        lambda x: " ".join(lazy_pinyin(str(x)))
                    )
                
                # 保存到本地
                stock_df.to_parquet(HK_SHARE_STOCK_LIST_FILE, index=False)
                logger.info(f"港股股票列表已保存到 {HK_SHARE_STOCK_LIST_FILE}")
                logger.info(f"共获取 {len(stock_df)} 只港股股票")
                
                self.hk_share_df = stock_df
                return stock_df
                
            except Exception as e:
                error_msg = f"获取港股股票列表失败 (尝试 {attempt + 1}/{max_retries}): {e}"
                logger.error(error_msg)
                
                if attempt < max_retries - 1:
                    logger.info(f"将在 {retry_delay} 秒后重试...")
                    import time
                    time.sleep(retry_delay)
                else:
                    logger.error("已达到最大重试次数，获取港股列表失败")
                    raise

    def load_a_share_list(self) -> pd.DataFrame:
        """
        从本地加载 A 股股票列表

        Returns:
            pd.DataFrame: A 股股票列表
        """
        if self.a_share_df is not None:
            return self.a_share_df
        
        if not A_SHARE_STOCK_LIST_FILE.exists():
            logger.warning("A 股股票列表文件不存在，正在更新...")
            return self.update_a_share_list()
        
        try:
            self.a_share_df = pd.read_parquet(A_SHARE_STOCK_LIST_FILE)
            logger.info(f"已从本地加载 {len(self.a_share_df)} 只 A 股股票")
            return self.a_share_df
        except Exception as e:
            logger.error(f"加载 A 股股票列表失败：{e}")
            return self.update_a_share_list()

    def load_hk_share_list(self) -> pd.DataFrame:
        """
        从本地加载港股股票列表

        Returns:
            pd.DataFrame: 港股股票列表
        """
        if self.hk_share_df is not None:
            return self.hk_share_df
        
        if not HK_SHARE_STOCK_LIST_FILE.exists():
            logger.warning("港股股票列表文件不存在，正在更新...")
            return self.update_hk_share_list()
        
        try:
            self.hk_share_df = pd.read_parquet(HK_SHARE_STOCK_LIST_FILE)
            logger.info(f"已从本地加载 {len(self.hk_share_df)} 只港股股票")
            return self.hk_share_df
        except Exception as e:
            logger.error(f"加载港股股票列表失败：{e}")
            return self.update_hk_share_list()

    def get_by_code(self, code: str, market: str = "a") -> Optional[Dict[str, Any]]:
        """
        按股票代码查询

        Args:
            code: 股票代码
            market: 市场，'a' 为 A 股，'hk' 为港股

        Returns:
            Dict: 股票信息，未找到返回 None
        """
        if market == "a":
            df = self.load_a_share_list()
        else:
            df = self.load_hk_share_list()
        
        # 标准化代码格式（补零）
        if market == "a":
            code = code.zfill(6)
        
        result = df[df["code"] == code]
        if len(result) > 0:
            return result.iloc[0].to_dict()
        return None

    def search_by_name(self, keyword: str, market: str = "a") -> List[Dict[str, Any]]:
        """
        按公司名称模糊搜索

        Args:
            keyword: 搜索关键词
            market: 市场，'a' 为 A 股，'hk' 为港股

        Returns:
            List[Dict]: 匹配的股票列表
        """
        if market == "a":
            df = self.load_a_share_list()
        else:
            df = self.load_hk_share_list()
        
        # 名称模糊匹配
        mask = df["name"].str.contains(keyword, case=False, na=False)
        results = df[mask]
        
        return results.to_dict("records")

    def search_by_pinyin(self, pinyin: str, market: str = "a") -> List[Dict[str, Any]]:
        """
        按拼音首字母搜索

        Args:
            pinyin: 拼音首字母（如 "zg" 搜索"中国"开头的公司）
            market: 市场，'a' 为 A 股，'hk' 为港股

        Returns:
            List[Dict]: 匹配的股票列表
        """
        if market == "a":
            df = self.load_a_share_list()
        else:
            df = self.load_hk_share_list()
        
        # 拼音首字母匹配
        mask = df["pinyin"].str.startswith(pinyin.lower(), na=False)
        results = df[mask]
        
        return results.to_dict("records")

    def filter_by_industry(self, industry: str, market: str = "a") -> List[Dict[str, Any]]:
        """
        按行业筛选

        Args:
            industry: 行业名称
            market: 市场，'a' 为 A 股，'hk' 为港股

        Returns:
            List[Dict]: 该行业的股票列表
        """
        if market == "a":
            df = self.load_a_share_list()
        else:
            df = self.load_hk_share_list()
        
        # 行业列可能名称不同
        industry_cols = ["行业", "industry", "板块"]
        for col in industry_cols:
            if col in df.columns:
                mask = df[col].str.contains(industry, case=False, na=False)
                results = df[mask]
                return results.to_dict("records")
        
        logger.warning(f"未找到行业列：{industry}")
        return []

    def get_all_stocks(self, market: str = "a") -> List[Dict[str, Any]]:
        """
        获取全部股票列表

        Args:
            market: 市场，'a' 为 A 股，'hk' 为港股

        Returns:
            List[Dict]: 全部股票列表
        """
        if market == "a":
            df = self.load_a_share_list()
        else:
            df = self.load_hk_share_list()
        
        return df.to_dict("records")

    def export_to_excel(self, market: str = "a", output_file: Optional[str] = None) -> str:
        """
        导出股票列表为 Excel

        Args:
            market: 市场，'a' 为 A 股，'hk' 为港股
            output_file: 输出文件路径

        Returns:
            str: 输出文件路径
        """
        if market == "a":
            df = self.load_a_share_list()
            default_file = A_SHARE_STOCK_LIST_FILE.with_suffix(".xlsx")
        else:
            df = self.load_hk_share_list()
            default_file = HK_SHARE_STOCK_LIST_FILE.with_suffix(".xlsx")
        
        output_file = output_file or str(default_file)
        
        # 移除拼音列（Excel 中不需要）
        export_cols = [col for col in df.columns if col not in ["pinyin", "pinyin_full"]]
        df[export_cols].to_excel(output_file, index=False)
        
        logger.info(f"股票列表已导出到 {output_file}")
        return output_file


# 便捷函数
def get_stock_info(code: str, market: str = "a") -> Optional[Dict[str, Any]]:
    """快速获取股票信息"""
    sl = StockList()
    return sl.get_by_code(code, market)


def search_stocks(keyword: str, market: str = "a") -> List[Dict[str, Any]]:
    """快速搜索股票"""
    sl = StockList()
    # 先尝试精确匹配代码
    if keyword.isdigit():
        result = sl.get_by_code(keyword, market)
        if result:
            return [result]
    
    # 再尝试名称模糊匹配
    results = sl.search_by_name(keyword, market)
    if results:
        return results
    
    # 最后尝试拼音匹配
    return sl.search_by_pinyin(keyword, market)


if __name__ == "__main__":
    # 测试代码
    sl = StockList()
    
    # 更新股票列表
    print("更新 A 股列表...")
    a_df = sl.update_a_share_list()
    print(f"A 股数量：{len(a_df)}")
    
    print("\n更新港股列表...")
    hk_df = sl.update_hk_share_list()
    print(f"港股数量：{len(hk_df)}")
    
    # 测试查询
    print("\n测试查询 000001:")
    info = sl.get_by_code("000001")
    print(info)
    
    print("\n测试搜索'平安':")
    results = sl.search_by_name("平安")
    for r in results[:5]:
        print(f"  {r['code']} - {r['name']}")
