"""
PDF 财报解析模块

功能：
- 解析 PDF 文件
- 提取表格数据
- 提取文本内容

使用 camelot-py 进行表格提取，支持扫描版 PDF
"""
import fitz  # PyMuPDF
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Callable
import pandas as pd
from loguru import logger
import re


def print_progress(progress: float, message: str):
    """
    默认进度输出函数 - Cline CLI 友好格式
    
    Args:
        progress: 进度百分比 (0-100)
        message: 进度消息
    """
    print(f"[PROGRESS] {progress:5.1f}% - {message}")


class PDFParser:
    """PDF 解析器"""

    def __init__(self, progress_callback: Optional[Callable[[float, str], None]] = None):
        """
        初始化 PDF 解析器
        
        Args:
            progress_callback: 进度回调函数，签名：callback(progress: float, message: str)
        """
        self.progress_callback = progress_callback

    def _report_progress(self, progress: float, message: str):
        """内部进度报告方法"""
        if self.progress_callback:
            self.progress_callback(progress, message)
        # 同时使用 logger 记录
        logger.info(f"[{progress:5.1f}%] {message}")

    def extract_tables_with_camelot(
        self, 
        pdf_path: str,
        flavor: str = "lattice",
        pages: str = "all",
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[pd.DataFrame]:
        """
        使用 camelot 提取 PDF 中的表格

        Args:
            pdf_path: PDF 文件路径
            flavor: 提取模式
                   - "lattice": 适用于有边框的表格
                   - "stream": 适用于无边框的表格
            pages: 页码范围，如 "1,2,3" 或 "1-10"
            progress_callback: 进度回调函数，签名：callback(progress: float, message: str)

        Returns:
            DataFrame 列表
        """
        tables = []
        
        # 使用传入的回调或实例的默认回调
        callback = progress_callback or self.progress_callback
        
        try:
            import camelot
            
            # 尝试 lattice 模式
            logger.info(f"使用 camelot ({flavor} 模式) 提取表格：{pdf_path}")
            if callback:
                callback(0, f"开始解析 PDF: {Path(pdf_path).name}")
            
            # 获取 PDF 页数
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            doc.close()
            
            if callback:
                callback(5, f"PDF 共 {total_pages} 页，开始 OCR 表格识别")
            
            # 分批处理，每 10 页一批
            batch_size = 10
            total_batches = (total_pages + batch_size - 1) // batch_size
            current_batch = 0
            
            for start_page in range(1, total_pages + 1, batch_size):
                end_page = min(start_page + batch_size - 1, total_pages)
                page_range = f"{start_page}-{end_page}"
                current_batch += 1
                
                # 计算进度（10% 到 80% 用于 OCR 过程）
                progress = 10 + (current_batch / total_batches) * 70
                
                try:
                    if callback:
                        callback(progress, f"OCR 识别第 {start_page}-{end_page} 页 ({current_batch}/{total_batches} 批)")
                    
                    # 首先尝试 lattice 模式
                    if flavor == "lattice":
                        table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='lattice')
                        
                        # 如果 lattice 没提取到，尝试 stream 模式
                        if len(table_list) == 0:
                            table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='stream')
                            if callback:
                                callback(progress, f"第 {start_page}-{end_page} 页：stream 模式识别")
                    else:
                        table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='stream')
                    
                    # 处理提取的表格
                    for i in range(len(table_list)):
                        df = table_list[i].df
                        
                        # 过滤空表格
                        if len(df) >= 2 and len(df.columns) >= 2:
                            # 清理数据
                            df = df.map(lambda x: str(x).strip() if pd.notna(x) else '')
                            
                            tables.append({
                                'page': table_list[i].page,
                                'table_idx': i,
                                'data': df,
                                'accuracy': table_list[i].accuracy if hasattr(table_list[i], 'accuracy') else None
                            })
                    
                except Exception as e:
                    logger.debug(f"  第 {start_page}-{end_page} 页提取失败：{e}")
                    if callback:
                        callback(progress, f"第 {start_page}-{end_page} 页识别失败：{str(e)[:50]}")
            
            logger.info(f"从 {pdf_path} 提取了 {len(tables)} 个表格")
            
            if callback:
                callback(85, f"OCR 完成，共提取 {len(tables)} 个表格")
            
        except ImportError:
            logger.warning("camelot 未安装，使用 pdfplumber 作为后备")
            if callback:
                callback(10, "camelot 未安装，切换到 pdfplumber 模式")
            tables = self._extract_with_pdfplumber(pdf_path, callback)
        except Exception as e:
            logger.error(f"camelot 提取失败 {pdf_path}: {e}")
            if callback:
                callback(0, f"PDF 解析失败：{str(e)[:80]}")
            tables = self._extract_with_pdfplumber(pdf_path, callback)
        
        return tables

    def _extract_with_pdfplumber(
        self,
        pdf_path: str,
        callback: Optional[Callable[[float, str], None]] = None
    ) -> List[pd.DataFrame]:
        """
        使用 pdfplumber 提取表格（后备方案）
        """
        tables = []
        
        try:
            import pdfplumber
            
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    progress = 10 + (page_num / total_pages) * 70
                    
                    if callback:
                        callback(progress, f"pdfplumber 识别第 {page_num}/{total_pages} 页")
                    
                    page_tables = page.extract_tables()
                    
                    for table_idx, table_data in enumerate(page_tables):
                        if not table_data:
                            continue
                        
                        df = pd.DataFrame(table_data)
                        
                        if len(df) < 2 or len(df.columns) < 2:
                            continue
                        
                        df = df.map(lambda x: str(x).strip() if pd.notna(x) else '')
                        
                        tables.append({
                            'page': page_num,
                            'table_idx': table_idx,
                            'data': df
                        })
            
            logger.info(f"从 {pdf_path} 使用 pdfplumber 提取了 {len(tables)} 个表格")
            
            if callback:
                callback(85, f"pdfplumber 完成，共提取 {len(tables)} 个表格")
            
        except Exception as e:
            logger.error(f"pdfplumber 提取失败 {pdf_path}: {e}")
            if callback:
                callback(0, f"pdfplumber 提取失败：{str(e)[:80]}")
        
        return tables

    def extract_text_with_pymupdf(
        self,
        pdf_path: str,
        callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[int, str]:
        """
        使用 PyMuPDF 提取 PDF 文本内容

        Args:
            pdf_path: PDF 文件路径
            callback: 进度回调函数

        Returns:
            每页的文本内容 {页码：文本}
        """
        pages_text = {}
        
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            
            if callback:
                callback(5, f"开始提取文本，共 {total_pages} 页")
            
            for page_num, page in enumerate(doc, 1):
                if callback:
                    progress = (page_num / total_pages) * 80
                    callback(progress, f"提取第 {page_num}/{total_pages} 页文本")
                
                text = page.get_text()
                pages_text[page_num] = text
            
            doc.close()
            
            logger.info(f"从 {pdf_path} 提取了 {len(pages_text)} 页文本")
            
            if callback:
                callback(85, f"文本提取完成，共 {len(pages_text)} 页")
            
        except Exception as e:
            logger.error(f"解析 PDF 文本失败 {pdf_path}: {e}")
            if callback:
                callback(0, f"文本提取失败：{str(e)[:80]}")
        
        return pages_text

    def find_table_by_keywords(
        self,
        tables: List[Dict],
        keywords: List[str],
        search_in_header: bool = True
    ) -> Optional[Dict]:
        """
        根据关键词查找表格

        Args:
            tables: 表格列表
            keywords: 关键词列表
            search_in_header: 是否在表头搜索

        Returns:
            匹配的表格
        """
        for table_info in tables:
            df = table_info['data']
            
            # 搜索表头
            if search_in_header and len(df) > 0:
                header_text = ' '.join(str(x) for x in df.iloc[0] if x)
                if any(kw in header_text for kw in keywords):
                    return table_info
            
            # 搜索整个表格
            for _, row in df.iterrows():
                row_text = ' '.join(str(x) for x in row if x)
                if any(kw in row_text for kw in keywords):
                    return table_info
        
        return None

    def get_pdf_info(self, pdf_path: str) -> Dict[str, Any]:
        """
        获取 PDF 基本信息

        Args:
            pdf_path: PDF 文件路径

        Returns:
            PDF 信息字典
        """
        info = {
            'path': pdf_path,
            'filename': Path(pdf_path).name,
            'pages': 0,
            'tables_count': 0,
        }
        
        try:
            # 获取页数
            doc = fitz.open(pdf_path)
            info['pages'] = len(doc)
            doc.close()
            
            # 获取表格数量
            tables = self.extract_tables_with_camelot(pdf_path)
            info['tables_count'] = len(tables)
            
        except Exception as e:
            logger.error(f"获取 PDF 信息失败 {pdf_path}: {e}")
        
        return info


def parse_financial_pdf(pdf_path: str, progress_callback: Optional[Callable[[float, str], None]] = None) -> Dict[str, Any]:
    """
    解析财报 PDF 的便捷函数

    Args:
        pdf_path: PDF 文件路径
        progress_callback: 进度回调函数

    Returns:
        解析结果
    """
    parser = PDFParser(progress_callback=progress_callback)
    
    # 提取表格（使用 camelot）
    tables = parser.extract_tables_with_camelot(pdf_path, progress_callback=progress_callback)
    
    # 提取文本
    text = parser.extract_text_with_pymupdf(pdf_path, callback=progress_callback)
    
    # 获取基本信息（页数已在上面获取）
    info = {
        'path': pdf_path,
        'filename': Path(pdf_path).name,
        'pages': len(tables) > 0 and max(t['page'] for t in tables) or 0,
        'tables_count': len(tables),
    }
    
    if progress_callback:
        progress_callback(90, "整理解析结果...")
    
    return {
        'info': info,
        'tables': tables,
        'text': text,
    }


if __name__ == "__main__":
    # 测试代码
    import sys
    
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = "Financial_Report/25Q3 CN AC.pdf"
    
    print(f"测试解析：{pdf_file}")
    
    # 使用进度回调进行测试
    def test_progress_callback(progress: float, message: str):
        print(f"[PROGRESS] {progress:5.1f}% - {message}")
    
    result = parse_financial_pdf(pdf_file, progress_callback=test_progress_callback)
    
    print(f"\nPDF 信息:")
    print(f"  文件名：{result['info']['filename']}")
    print(f"  页数：{result['info']['pages']}")
    print(f"  表格数：{result['info']['tables_count']}")
    
    print(f"\n表格预览:")
    for i, table in enumerate(result['tables'][:5], 1):
        print(f"\n表格 {i} (第 {table['page']} 页):")
        print(table['data'].head())