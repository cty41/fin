"""
PDF 转 Markdown/Word 模块

功能：
- 使用 PyMuPDF 提取 PDF 文本内容
- 使用 camelot 提取表格
- 将内容转换为 Markdown 或 Word 格式保存
"""
import fitz  # PyMuPDF
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable, Tuple
import pandas as pd
from loguru import logger
import re


def print_progress(progress: float, message: str):
    """进度输出函数"""
    print(f"[PROGRESS] {progress:5.1f}% - {message}")


class PDFToMarkdownConverter:
    """PDF 转 Markdown 转换器"""

    def __init__(self, progress_callback: Optional[Callable[[float, str], None]] = None):
        """
        初始化转换器
        
        Args:
            progress_callback: 进度回调函数
        """
        self.progress_callback = progress_callback

    def _report_progress(self, progress: float, message: str):
        """内部进度报告"""
        if self.progress_callback:
            self.progress_callback(progress, message)
        logger.info(f"[{progress:5.1f}%] {message}")

    def extract_text_pages(self, pdf_path: str) -> Dict[int, str]:
        """
        使用 PyMuPDF 提取 PDF 每页文本
        
        Args:
            pdf_path: PDF 文件路径
            
        Returns:
            {页码：文本内容}
        """
        pages_text = {}
        
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            
            self._report_progress(5, f"PDF 共 {total_pages} 页，开始提取文本")
            
            for page_num, page in enumerate(doc, 1):
                progress = (page_num / total_pages) * 80
                self._report_progress(progress, f"提取第 {page_num}/{total_pages} 页")
                
                # 提取文本
                text = page.get_text("text")
                pages_text[page_num] = text
            
            doc.close()
            self._report_progress(85, f"文本提取完成，共 {len(pages_text)} 页")
            
        except Exception as e:
            logger.error(f"提取文本失败：{e}")
            self._report_progress(0, f"文本提取失败：{str(e)[:80]}")
        
        return pages_text

    def extract_tables(self, pdf_path: str) -> Dict[int, List[pd.DataFrame]]:
        """
        提取 PDF 中的表格
        
        Args:
            pdf_path: PDF 文件路径
            
        Returns:
            {页码：[DataFrame 列表]}
        """
        tables_by_page = {}
        
        try:
            import camelot
            
            self._report_progress(5, "开始 OCR 识别表格")
            
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            doc.close()
            
            # 分批处理
            batch_size = 10
            total_batches = (total_pages + batch_size - 1) // batch_size
            
            for batch_idx in range(total_batches):
                start_page = batch_idx * batch_size + 1
                end_page = min((batch_idx + 1) * batch_size, total_pages)
                page_range = f"{start_page}-{end_page}"
                
                progress = 10 + (batch_idx / total_batches) * 70
                self._report_progress(progress, f"识别第 {start_page}-{end_page} 页表格")
                
                try:
                    # 先尝试 lattice 模式
                    table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='lattice')
                    
                    # 如果没有结果，尝试 stream 模式
                    if len(table_list) == 0:
                        table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='stream')
                    
                    for table in table_list:
                        page = table.page
                        df = table.df
                        
                        # 过滤空表格
                        if len(df) >= 2 and len(df.columns) >= 2:
                            if page not in tables_by_page:
                                tables_by_page[page] = []
                            tables_by_page[page].append(df)
                            
                except Exception as e:
                    logger.debug(f"第 {start_page}-{end_page} 页表格提取失败：{e}")
            
            total_tables = sum(len(tables) for tables in tables_by_page.values())
            self._report_progress(85, f"表格识别完成，共 {total_tables} 个表格")
            
        except ImportError:
            logger.warning("camelot 未安装，尝试使用 pdfplumber")
            self._report_progress(10, "使用 pdfplumber 作为后备方案")
            tables_by_page = self._extract_tables_pdfplumber(pdf_path)
        except Exception as e:
            logger.error(f"表格提取失败：{e}")
            self._report_progress(0, f"表格提取失败：{str(e)[:80]}")
        
        return tables_by_page

    def _extract_tables_pdfplumber(self, pdf_path: str) -> Dict[int, List[pd.DataFrame]]:
        """使用 pdfplumber 提取表格（后备方案）"""
        tables_by_page = {}
        
        try:
            import pdfplumber
            
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    progress = 10 + (page_num / total_pages) * 70
                    self._report_progress(progress, f"识别第 {page_num}/{total_pages} 页")
                    
                    page_tables = page.extract_tables()
                    
                    for table_data in page_tables:
                        if not table_data:
                            continue
                        
                        df = pd.DataFrame(table_data)
                        
                        if len(df) < 2 or len(df.columns) < 2:
                            continue
                        
                        if page_num not in tables_by_page:
                            tables_by_page[page_num] = []
                        tables_by_page[page_num].append(df)
            
            total_tables = sum(len(tables) for tables in tables_by_page.values())
            self._report_progress(85, f"pdfplumber 完成，共 {total_tables} 个表格")
            
        except Exception as e:
            logger.error(f"pdfplumber 提取失败：{e}")
        
        return tables_by_page

    def dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        """
        将 DataFrame 转换为 Markdown 表格格式
        
        Args:
            df: pandas DataFrame
            
        Returns:
            Markdown 表格字符串
        """
        if df.empty:
            return ""
        
        # 清理数据 - 使用 map 方法（pandas 2.1+ 推荐使用 map 替代 applymap）
        def clean_cell(x):
            return str(x).strip() if pd.notna(x) else ''
        
        # 使用 applymap 或 map 取决于 pandas 版本
        try:
            df_clean = df.map(clean_cell)
        except AttributeError:
            # pandas < 2.1 使用 applymap
            df_clean = df.applymap(clean_cell)
        
        # 构建 Markdown 表格
        lines = []
        
        # 表头
        headers = [str(col).strip() if col else '' for col in df.columns]
        header_line = '| ' + ' | '.join(headers) + ' |'
        lines.append(header_line)
        
        # 分隔线
        separator = '| ' + ' | '.join(['---'] * len(headers)) + ' |'
        lines.append(separator)
        
        # 数据行
        for _, row in df_clean.iterrows():
            cells = [str(x).replace('|', '\\|') if x else '' for x in row]
            row_line = '| ' + ' | '.join(cells) + ' |'
            lines.append(row_line)
        
        return '\n'.join(lines)

    def convert_to_markdown(self, pdf_path: str, output_path: Optional[str] = None) -> str:
        """
        将 PDF 转换为 Markdown 格式
        
        Args:
            pdf_path: PDF 文件路径
            output_path: 输出文件路径（可选）
            
        Returns:
            Markdown 内容字符串
        """
        pdf_path = Path(pdf_path)
        
        self._report_progress(0, f"开始转换：{pdf_path.name}")
        
        # 提取文本
        pages_text = self.extract_text_pages(str(pdf_path))
        
        # 提取表格
        tables_by_page = self.extract_tables(str(pdf_path))
        
        # 构建 Markdown 文档
        markdown_parts = []
        
        # 标题
        markdown_parts.append(f"# {pdf_path.stem}\n")
        markdown_parts.append(f"源文件：{pdf_path.name}\n")
        markdown_parts.append("---\n")
        
        # 按页组织内容
        total_pages = len(pages_text)
        
        for page_num in range(1, total_pages + 1):
            # 添加页码标记
            markdown_parts.append(f"\n## 第 {page_num} 页\n\n")
            
            # 添加文本内容
            text = pages_text.get(page_num, '')
            if text.strip():
                markdown_parts.append("### 文本内容\n\n")
                markdown_parts.append(text)
                markdown_parts.append("\n\n")
            
            # 添加表格
            if page_num in tables_by_page:
                tables = tables_by_page[page_num]
                for idx, table_df in enumerate(tables, 1):
                    markdown_parts.append(f"### 表格 {idx}\n\n")
                    markdown_table = self.dataframe_to_markdown(table_df)
                    markdown_parts.append(markdown_table)
                    markdown_parts.append("\n\n")
        
        markdown_content = ''.join(markdown_parts)
        
        # 保存文件
        if output_path:
            output_path = Path(output_path)
        else:
            output_path = pdf_path.with_suffix('.md')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        self._report_progress(100, f"已保存到：{output_path}")
        logger.info(f"Markdown 已保存到：{output_path}")
        
        return markdown_content


class PDFToWordConverter:
    """PDF 转 Word 转换器"""

    def __init__(self, progress_callback: Optional[Callable[[float, str], None]] = None):
        """
        初始化转换器
        
        Args:
            progress_callback: 进度回调函数
        """
        self.progress_callback = progress_callback

    def _report_progress(self, progress: float, message: str):
        """内部进度报告"""
        if self.progress_callback:
            self.progress_callback(progress, message)
        logger.info(f"[{progress:5.1f}%] {message}")

    def extract_text_pages(self, pdf_path: str) -> Dict[int, str]:
        """
        使用 PyMuPDF 提取 PDF 每页文本
        """
        pages_text = {}
        
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            
            self._report_progress(5, f"PDF 共 {total_pages} 页，开始提取文本")
            
            for page_num, page in enumerate(doc, 1):
                progress = (page_num / total_pages) * 80
                self._report_progress(progress, f"提取第 {page_num}/{total_pages} 页")
                
                text = page.get_text("text")
                pages_text[page_num] = text
            
            doc.close()
            self._report_progress(85, f"文本提取完成，共 {len(pages_text)} 页")
            
        except Exception as e:
            logger.error(f"提取文本失败：{e}")
            self._report_progress(0, f"文本提取失败：{str(e)[:80]}")
        
        return pages_text

    def extract_tables(self, pdf_path: str) -> Dict[int, List[pd.DataFrame]]:
        """
        提取 PDF 中的表格
        """
        tables_by_page = {}
        
        try:
            import camelot
            
            self._report_progress(5, "开始 OCR 识别表格")
            
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            doc.close()
            
            batch_size = 10
            total_batches = (total_pages + batch_size - 1) // batch_size
            
            for batch_idx in range(total_batches):
                start_page = batch_idx * batch_size + 1
                end_page = min((batch_idx + 1) * batch_size, total_pages)
                page_range = f"{start_page}-{end_page}"
                
                progress = 10 + (batch_idx / total_batches) * 70
                self._report_progress(progress, f"识别第 {start_page}-{end_page} 页表格")
                
                try:
                    table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='lattice')
                    
                    if len(table_list) == 0:
                        table_list = camelot.read_pdf(pdf_path, pages=page_range, flavor='stream')
                    
                    for table in table_list:
                        page = table.page
                        df = table.df
                        
                        if len(df) >= 2 and len(df.columns) >= 2:
                            if page not in tables_by_page:
                                tables_by_page[page] = []
                            tables_by_page[page].append(df)
                            
                except Exception as e:
                    logger.debug(f"第 {start_page}-{end_page} 页表格提取失败：{e}")
            
            total_tables = sum(len(tables) for tables in tables_by_page.values())
            self._report_progress(85, f"表格识别完成，共 {total_tables} 个表格")
            
        except ImportError:
            logger.warning("camelot 未安装，尝试使用 pdfplumber")
            self._report_progress(10, "使用 pdfplumber 作为后备方案")
            tables_by_page = self._extract_tables_pdfplumber(pdf_path)
        except Exception as e:
            logger.error(f"表格提取失败：{e}")
            self._report_progress(0, f"表格提取失败：{str(e)[:80]}")
        
        return tables_by_page

    def _extract_tables_pdfplumber(self, pdf_path: str) -> Dict[int, List[pd.DataFrame]]:
        """使用 pdfplumber 提取表格（后备方案）"""
        tables_by_page = {}
        
        try:
            import pdfplumber
            
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    progress = 10 + (page_num / total_pages) * 70
                    self._report_progress(progress, f"识别第 {page_num}/{total_pages} 页")
                    
                    page_tables = page.extract_tables()
                    
                    for table_data in page_tables:
                        if not table_data:
                            continue
                        
                        df = pd.DataFrame(table_data)
                        
                        if len(df) < 2 or len(df.columns) < 2:
                            continue
                        
                        if page_num not in tables_by_page:
                            tables_by_page[page_num] = []
                        tables_by_page[page_num].append(df)
            
            total_tables = sum(len(tables) for tables in tables_by_page.values())
            self._report_progress(85, f"pdfplumber 完成，共 {total_tables} 个表格")
            
        except Exception as e:
            logger.error(f"pdfplumber 提取失败：{e}")
        
        return tables_by_page

    def convert_to_word(self, pdf_path: str, output_path: Optional[str] = None) -> str:
        """
        将 PDF 转换为 Word 格式
        
        Args:
            pdf_path: PDF 文件路径
            output_path: 输出文件路径（可选）
            
        Returns:
            输出文件路径
        """
        from docx import Document
        from docx.shared import Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        pdf_path = Path(pdf_path)
        
        self._report_progress(0, f"开始转换：{pdf_path.name}")
        
        # 提取文本
        pages_text = self.extract_text_pages(str(pdf_path))
        
        # 提取表格
        tables_by_page = self.extract_tables(str(pdf_path))
        
        # 创建 Word 文档
        doc = Document()
        
        # 添加标题
        doc.add_heading(pdf_path.stem, 0)
        doc.add_paragraph(f"源文件：{pdf_path.name}")
        doc.add_paragraph()
        
        # 按页组织内容
        total_pages = len(pages_text)
        
        for page_num in range(1, total_pages + 1):
            # 添加页码标题
            doc.add_heading(f"第 {page_num} 页", level=1)
            
            # 添加文本内容
            text = pages_text.get(page_num, '')
            if text.strip():
                doc.add_paragraph(text)
            
            # 添加表格
            if page_num in tables_by_page:
                tables = tables_by_page[page_num]
                for idx, table_df in enumerate(tables, 1):
                    doc.add_heading(f"表格 {idx}", level=2)
                    
                    # 清理数据 - 使用 map 方法（pandas 2.1+）
                    def clean_cell(x):
                        return str(x).strip() if pd.notna(x) else ''
                    
                    # 使用 map 或 applymap 取决于 pandas 版本
                    try:
                        df_clean = table_df.map(clean_cell)
                    except AttributeError:
                        df_clean = table_df.applymap(clean_cell)
                    
                    # 创建表格
                    rows, cols = df_clean.shape
                    word_table = doc.add_table(rows=rows + 1, cols=cols)
                    word_table.style = 'Table Grid'
                    
                    # 填充表头
                    for col_idx, col_name in enumerate(table_df.columns):
                        cell = word_table.rows[0].cells[col_idx]
                        cell.text = str(col_name).strip() if col_name else ''
                        cell.paragraphs[0].runs[0].bold = True
                    
                    # 填充数据
                    for row_idx, row in enumerate(df_clean.iterrows(), 1):
                        for col_idx, value in enumerate(row[1]):
                            word_table.rows[row_idx].cells[col_idx].text = str(value) if value else ''
            
            doc.add_paragraph()
        
        # 保存文件
        if output_path:
            output_path = Path(output_path)
        else:
            output_path = pdf_path.with_suffix('.docx')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output_path)
        
        self._report_progress(100, f"已保存到：{output_path}")
        logger.info(f"Word 文档已保存到：{output_path}")
        
        return str(output_path)


def convert_pdf_to_markdown(pdf_path: str, output_path: Optional[str] = None, 
                           progress_callback: Optional[Callable[[float, str], None]] = None) -> str:
    """
    将 PDF 转换为 Markdown 格式的便捷函数
    
    Args:
        pdf_path: PDF 文件路径
        output_path: 输出文件路径（可选）
        progress_callback: 进度回调函数
        
    Returns:
        Markdown 内容字符串
    """
    converter = PDFToMarkdownConverter(progress_callback=progress_callback)
    return converter.convert_to_markdown(pdf_path, output_path)


def convert_pdf_to_word(pdf_path: str, output_path: Optional[str] = None,
                       progress_callback: Optional[Callable[[float, str], None]] = None) -> str:
    """
    将 PDF 转换为 Word 格式的便捷函数
    
    Args:
        pdf_path: PDF 文件路径
        output_path: 输出文件路径（可选）
        progress_callback: 进度回调函数
        
    Returns:
        输出文件路径
    """
    converter = PDFToWordConverter(progress_callback=progress_callback)
    return converter.convert_to_word(pdf_path, output_path)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = "Financial_Report/25Q3 CN AC.pdf"
    
    print(f"测试 PDF 转换：{pdf_file}")
    print("=" * 50)
    
    # 测试 Markdown 转换
    print("\n【1】转换为 Markdown 格式")
    print("-" * 50)
    
    def print_progress_cb(progress: float, message: str):
        print(f"[PROGRESS] {progress:5.1f}% - {message}")
    
    try:
        md_output = convert_pdf_to_markdown(pdf_file, progress_callback=print_progress_cb)
        print(f"\nMarkdown 转换完成！")
        print(f"输出文件：{Path(pdf_file).with_suffix('.md')}")
    except Exception as e:
        print(f"Markdown 转换失败：{e}")
    
    print("\n" + "=" * 50)
    print("\n【2】转换为 Word 格式")
    print("-" * 50)
    
    try:
        word_output = convert_pdf_to_word(pdf_file, progress_callback=print_progress_cb)
        print(f"\nWord 转换完成！")
        print(f"输出文件：{word_output}")
    except Exception as e:
        print(f"Word 转换失败：{e}")