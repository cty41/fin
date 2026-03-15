"""
数据存储模块

功能：
- 保存数据为 Parquet 和 Excel 格式
- 按市场/数据类型/年份组织目录结构
- 支持增量更新
"""
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger

from config.settings import (
    A_SHARE_FINANCIAL_DIR,
    A_SHARE_ANNOUNCEMENT_DIR,
    HK_SHARE_FINANCIAL_DIR,
    HK_SHARE_ANNOUNCEMENT_DIR,
    STORAGE_FORMATS,
)


class DataStorage:
    """数据存储管理器"""

    def __init__(self):
        pass

    def save_financial_data(
        self,
        code: str,
        market: str,
        data_dict: Dict[str, pd.DataFrame],
        year: Optional[int] = None
    ) -> Dict[str, str]:
        """
        保存财务数据

        Args:
            code: 股票代码
            market: 市场（'a' 或 'hk'）
            data_dict: 财务数据字典
            year: 年份（可选）

        Returns:
            Dict[str, str]: 保存的文件路径
        """
        if year is None:
            year = datetime.now().year
        
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_FINANCIAL_DIR
        else:
            base_dir = HK_SHARE_FINANCIAL_DIR
        
        # 创建股票目录
        stock_dir = base_dir / code
        stock_dir.mkdir(parents=True, exist_ok=True)
        
        saved_files = {}
        
        for data_type, df in data_dict.items():
            if df is None or len(df) == 0:
                logger.warning(f"跳过保存空数据：{data_type}")
                continue
            
            # 保存为配置的格式
            for fmt in STORAGE_FORMATS:
                try:
                    if fmt == "parquet":
                        file_path = stock_dir / f"{data_type}_{year}.parquet"
                        df.to_parquet(file_path, index=False)
                        saved_files[f"{data_type}_{fmt}"] = str(file_path)
                    
                    elif fmt == "excel":
                        file_path = stock_dir / f"{data_type}_{year}.xlsx"
                        df.to_excel(file_path, index=False)
                        saved_files[f"{data_type}_{fmt}"] = str(file_path)
                
                except Exception as e:
                    logger.error(f"保存 {data_type} 为 {fmt} 格式失败：{e}")
        
        logger.info(f"股票 {code} 的财务数据已保存到 {stock_dir}")
        return saved_files

    def load_financial_data(
        self,
        code: str,
        market: str,
        data_type: str,
        year: Optional[int] = None
    ) -> Optional[pd.DataFrame]:
        """
        加载财务数据

        Args:
            code: 股票代码
            market: 市场（'a' 或 'hk'）
            data_type: 数据类型
            year: 年份（可选）

        Returns:
            Optional[pd.DataFrame]: 财务数据
        """
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_FINANCIAL_DIR
        else:
            base_dir = HK_SHARE_FINANCIAL_DIR
        
        stock_dir = base_dir / code
        
        if not stock_dir.exists():
            logger.warning(f"股票目录不存在：{stock_dir}")
            return None
        
        # 优先读取 Parquet 格式
        if year:
            parquet_file = stock_dir / f"{data_type}_{year}.parquet"
        else:
            # 查找最新的文件
            parquet_files = list(stock_dir.glob(f"{data_type}_*.parquet"))
            if not parquet_files:
                return None
            parquet_file = sorted(parquet_files)[-1]
        
        if parquet_file.exists():
            try:
                df = pd.read_parquet(parquet_file)
                logger.info(f"已从 {parquet_file} 加载数据")
                return df
            except Exception as e:
                logger.error(f"加载 Parquet 文件失败：{e}")
        
        # 尝试 Excel 格式
        if year:
            excel_file = stock_dir / f"{data_type}_{year}.xlsx"
        else:
            excel_files = list(stock_dir.glob(f"{data_type}_*.xlsx"))
            if not excel_files:
                return None
            excel_file = sorted(excel_files)[-1]
        
        if excel_file.exists():
            try:
                df = pd.read_excel(excel_file)
                logger.info(f"已从 {excel_file} 加载数据")
                return df
            except Exception as e:
                logger.error(f"加载 Excel 文件失败：{e}")
        
        return None

    def save_announcement_pdf(
        self,
        code: str,
        market: str,
        pdf_content: bytes,
        announcement_title: str,
        announcement_date: str
    ) -> str:
        """
        保存公告 PDF

        Args:
            code: 股票代码
            market: 市场（'a' 或 'hk'）
            pdf_content: PDF 文件内容（二进制）
            announcement_title: 公告标题
            announcement_date: 公告日期

        Returns:
            str: 保存的文件路径
        """
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_ANNOUNCEMENT_DIR
        else:
            base_dir = HK_SHARE_ANNOUNCEMENT_DIR
        
        # 创建年份目录
        year = announcement_date[:4] if len(announcement_date) >= 4 else str(datetime.now().year)
        year_dir = base_dir / code / year
        year_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成文件名（清理标题中的非法字符）
        safe_title = "".join([c for c in announcement_title if c.isalnum() or c in "._- "])
        safe_title = safe_title[:50]  # 限制文件名长度
        file_name = f"{announcement_date}_{safe_title}.pdf"
        file_path = year_dir / file_name
        
        # 保存 PDF
        with open(file_path, "wb") as f:
            f.write(pdf_content)
        
        logger.info(f"公告已保存到 {file_path}")
        return str(file_path)

    def check_data_exists(
        self,
        code: str,
        market: str,
        data_type: str,
        year: int
    ) -> bool:
        """
        检查数据是否已存在

        Args:
            code: 股票代码
            market: 市场
            data_type: 数据类型
            year: 年份

        Returns:
            bool: 是否存在
        """
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_FINANCIAL_DIR
        else:
            base_dir = HK_SHARE_FINANCIAL_DIR
        
        stock_dir = base_dir / code
        
        if not stock_dir.exists():
            return False
        
        # 检查是否存在该年份的数据
        for fmt in STORAGE_FORMATS:
            if fmt == "parquet":
                file_path = stock_dir / f"{data_type}_{year}.parquet"
            else:
                file_path = stock_dir / f"{data_type}_{year}.xlsx"
            
            if file_path.exists():
                return True
        
        return False

    def get_all_saved_stocks(self, market: str) -> list:
        """
        获取已保存数据的全部股票代码

        Args:
            market: 市场（'a' 或 'hk'）

        Returns:
            list: 股票代码列表
        """
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_FINANCIAL_DIR
        else:
            base_dir = HK_SHARE_FINANCIAL_DIR
        
        if not base_dir.exists():
            return []
        
        return [d.name for d in base_dir.iterdir() if d.is_dir()]

    def get_storage_stats(self, market: str) -> Dict[str, Any]:
        """
        获取存储统计信息

        Args:
            market: 市场（'a' 或 'hk'）

        Returns:
            Dict[str, Any]: 统计信息
        """
        # 确定基础目录
        if market == "a":
            base_dir = A_SHARE_FINANCIAL_DIR
            ann_dir = A_SHARE_ANNOUNCEMENT_DIR
        else:
            base_dir = HK_SHARE_FINANCIAL_DIR
            ann_dir = HK_SHARE_ANNOUNCEMENT_DIR
        
        stats = {
            "financial_stocks": 0,
            "financial_files": 0,
            "financial_size_mb": 0,
            "announcement_stocks": 0,
            "announcement_files": 0,
            "announcement_size_mb": 0,
        }
        
        # 统计财务数据
        if base_dir.exists():
            stock_dirs = [d for d in base_dir.iterdir() if d.is_dir()]
            stats["financial_stocks"] = len(stock_dirs)
            
            for stock_dir in stock_dirs:
                for f in stock_dir.rglob("*"):
                    if f.is_file():
                        stats["financial_files"] += 1
                        stats["financial_size_mb"] += f.stat().st_size / (1024 * 1024)
        
        # 统计公告数据
        if ann_dir.exists():
            stock_dirs = [d for d in ann_dir.iterdir() if d.is_dir()]
            stats["announcement_stocks"] = len(stock_dirs)
            
            for stock_dir in stock_dirs:
                for f in stock_dir.rglob("*"):
                    if f.is_file():
                        stats["announcement_files"] += 1
                        stats["announcement_size_mb"] += f.stat().st_size / (1024 * 1024)
        
        return stats


if __name__ == "__main__":
    # 测试代码
    storage = DataStorage()
    
    # 创建测试数据
    test_df = pd.DataFrame({
        "date": ["2023-01-01", "2023-01-02"],
        "value": [100, 200]
    })
    
    # 测试保存
    print("测试保存数据...")
    saved = storage.save_financial_data(
        code="000001",
        market="a",
        data_dict={"test_data": test_df},
        year=2023
    )
    print(f"保存的文件：{saved}")
    
    # 测试加载
    print("\n测试加载数据...")
    loaded = storage.load_financial_data(
        code="000001",
        market="a",
        data_type="test_data",
        year=2023
    )
    print(loaded)
    
    # 测试统计
    print("\n存储统计:")
    stats = storage.get_storage_stats(market="a")
    print(stats)
