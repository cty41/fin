"""
财务数据提取模块

功能：
- 从解析后的 PDF 数据中提取三大报表
- 识别和映射财务指标
- 数据清洗和标准化
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Callable
from loguru import logger
import re
from datetime import datetime

from src.pdf_parser import PDFParser, parse_financial_pdf


# 财务指标关键词映射表
FINANCIAL_METRICS_MAP = {
    # 利润表
    'income_statement': {
        'revenue': ['营业收入', '收入', 'Revenue', 'Turnover'],
        'cost_of_revenue': ['营业成本', '成本', 'Cost of Revenue'],
        'gross_profit': ['毛利润', '毛利', 'Gross Profit'],
        'operating_expenses': ['营业费用', 'Operating Expenses'],
        'selling_expenses': ['销售费用', 'Selling Expenses'],
        'admin_expenses': ['管理费用', 'Administrative Expenses'],
        'rd_expenses': ['研发费用', 'R&D Expenses'],
        'operating_profit': ['营业利润', 'Operating Profit', 'EBIT'],
        'interest_expense': ['财务费用', '利息费用', 'Interest Expense'],
        'total_profit': ['利润总额', 'Total Profit'],
        'income_tax': ['所得税', 'Income Tax'],
        'net_profit': ['净利润', 'Net Profit'],
        'net_profit_parent': ['归母净利润', '归属于母公司股东的净利润', 'Net Profit to Parent'],
        'eps_basic': ['基本每股收益', 'Basic EPS'],
        'eps_diluted': ['稀释每股收益', 'Diluted EPS'],
        'roe': ['净资产收益率', 'ROE'],
    },
    
    # 资产负债表
    'balance_sheet': {
        # 资产
        'cash': ['货币资金', '现金及现金等价物', 'Cash'],
        'accounts_receivable': ['应收账款', 'Accounts Receivable'],
        'inventory': ['存货', 'Inventory'],
        'other_current_assets': ['其他流动资产', 'Other Current Assets'],
        'total_current_assets': ['流动资产合计', 'Total Current Assets'],
        'fixed_assets': ['固定资产', 'Fixed Assets'],
        'intangible_assets': ['无形资产', 'Intangible Assets'],
        'goodwill': ['商誉', 'Goodwill'],
        'total_assets': ['资产总计', 'Total Assets'],
        # 负债
        'short_term_debt': ['短期借款', 'Short-term Debt'],
        'accounts_payable': ['应付账款', 'Accounts Payable'],
        'other_current_liabilities': ['其他流动负债', 'Other Current Liabilities'],
        'total_current_liabilities': ['流动负债合计', 'Total Current Liabilities'],
        'long_term_debt': ['长期借款', '长期负债', 'Long-term Debt'],
        'total_liabilities': ['负债合计', 'Total Liabilities'],
        # 所有者权益
        'share_capital': ['股本', 'Share Capital'],
        'capital_reserve': ['资本公积', 'Capital Reserve'],
        'retained_earnings': ['未分配利润', 'Retained Earnings'],
        'total_equity': ['所有者权益合计', 'Total Equity'],
    },
    
    # 现金流量表
    'cashflow_statement': {
        # 经营活动
        'operating_cf': ['经营活动现金流净额', 'Net Operating Cash Flow'],
        'depreciation': ['折旧与摊销', 'Depreciation and Amortization'],
        # 投资活动
        'investing_cf': ['投资活动现金流净额', 'Net Investing Cash Flow'],
        'capex': ['资本开支', '购建固定资产', 'CAPEX'],
        # 筹资活动
        'financing_cf': ['筹资活动现金流净额', 'Net Financing Cash Flow'],
        # 其他
        'free_cashflow': ['自由现金流', 'Free Cash Flow'],
        'net_cash_change': ['现金及等价物净增加额', 'Net Cash Change'],
    }
}


class FinancialExtractor:
    """财务数据提取器"""

    def __init__(self, progress_callback: Optional[Callable[[float, str], None]] = None):
        """
        初始化财务数据提取器
        
        Args:
            progress_callback: 进度回调函数，签名：callback(progress: float, message: str)
        """
        self.progress_callback = progress_callback
        self.parser = PDFParser(progress_callback=progress_callback)

    def _report_progress(self, progress: float, message: str):
        """内部进度报告方法"""
        if self.progress_callback:
            self.progress_callback(progress, message)
        logger.info(f"[{progress:5.1f}%] {message}")

    def _find_best_table_for_statement(
        self,
        tables: List[Dict],
        statement_keywords: List[str],
        item_keywords: List[str]
    ) -> Optional[Dict]:
        """
        查找最适合的报表表格

        Args:
            tables: 表格列表
            statement_keywords: 报表名称关键词
            item_keywords: 报表项目关键词

        Returns:
            最佳匹配的表格
        """
        best_table = None
        best_score = 0
        
        for table_info in tables:
            df = table_info['data']
            score = 0
            
            # 检查表头是否包含报表名称
            if len(df) > 0:
                header_text = ' '.join(str(x) for x in df.iloc[0] if x)
                for kw in statement_keywords:
                    if kw in header_text:
                        score += 10
            
            # 检查表格内容是否包含关键项目
            full_text = ''
            for _, row in df.iterrows():
                row_text = ' '.join(str(x) for x in row if x)
                full_text += row_text + ' '
            
            for kw in item_keywords:
                if kw in full_text:
                    score += 5
            
            if score > best_score:
                best_score = score
                best_table = table_info
        
        return best_table if best_score > 0 else None

    def extract_income_statement(
        self,
        tables: List[Dict],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Optional[pd.DataFrame]:
        """
        从表格中提取利润表数据

        Args:
            tables: PDF 解析得到的表格列表
            progress_callback: 进度回调函数

        Returns:
            利润表 DataFrame
        """
        callback = progress_callback or self.progress_callback
        
        if callback:
            callback(90, "正在提取利润表...")
        
        # 搜索利润表 - 使用更广泛的关键词
        statement_keywords = [
            '利润表', '损益表', 'Income Statement', 
            '综合收益', '经营业绩', '业绩'
        ]
        
        # 关键项目关键词
        item_keywords = [
            '营业收入', '收入', '营业成本', '成本',
            '毛利润', '毛利', '营业利润', '净利润',
            '每股收益', 'EPS', '综合收益总额'
        ]
        
        table_info = self._find_best_table_for_statement(tables, statement_keywords, item_keywords)
        
        # 如果没找到，尝试直接搜索包含关键项目的表格
        if not table_info:
            for table_info in tables:
                df = table_info['data']
                full_text = ''
                for _, row in df.iterrows():
                    row_text = ' '.join(str(x) for x in row if x)
                    full_text += row_text + ' '
                
                # 检查是否包含足够的利润表项目
                match_count = sum(1 for kw in item_keywords if kw in full_text)
                if match_count >= 3:
                    logger.info(f"通过关键项目匹配找到利润表，匹配 {match_count} 个项目")
                    break
            else:
                logger.warning("未找到利润表")
                if callback:
                    callback(90, "未找到利润表")
                return None
        
        df = table_info['data'].copy()
        
        # 清理和转换数据
        cleaned_df = self._clean_financial_table(df)
        
        logger.info(f"提取利润表：{len(cleaned_df)} 行")
        
        if callback:
            callback(92, f"利润表提取完成，共 {len(cleaned_df)} 行")
        
        return cleaned_df

    def extract_balance_sheet(
        self,
        tables: List[Dict],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Optional[pd.DataFrame]:
        """
        从表格中提取资产负债表数据

        Args:
            tables: PDF 解析得到的表格列表
            progress_callback: 进度回调函数

        Returns:
            资产负债表 DataFrame
        """
        callback = progress_callback or self.progress_callback
        
        if callback:
            callback(93, "正在提取资产负债表...")
        
        # 搜索资产负债表 - 增强关键词覆盖
        statement_keywords = [
            '资产负债表', 'Balance Sheet', '财务状况表',
            '财务状况', '资产情况', '综合财务状况表',
            'Consolidated Statement of Financial Position',
            'Statement of Financial Position', 'Financial Position'
        ]
        
        # 增强资产关键词，支持更广泛的术语
        item_keywords = [
            # 资产类
            '资产', '非流动资产', '流动资产',
            '货币资金', '现金', '银行存款',
            '应收账款', '应收帐款', '其他应收',
            '存货', '库存股', '持有待售',
            '固定资产', '物业', '厂房', '设备',
            '无形资产', '商誉', '投资物业',
            '长期股权投资', '金融资产', '递延所得税',
            '使用权资产', '租赁',
            # 负债类
            '负债', '借款', '贷款',
            '应付账款', '应付帐款', '其他应付',
            '合同负债', '递延收入',
            '应付债券', '长期应付款',
            '租赁负债', '递延所得税负债',
            # 权益类
            '所有者权益', '股东权益', '权益合计',
            '股本', '普通股', '库存股',
            '资本公积', '股份溢价',
            '盈余公积', '法定储备',
            '未分配利润', '留存收益',
            '其他综合收益', '汇兑差额',
            # 合计项
            '资产总计', '总资产',
            '负债合计', '总负债',
            '权益总额', '股东权益总额'
        ]
        
        table_info = self._find_best_table_for_statement(tables, statement_keywords, item_keywords)
        
        # 如果没找到，尝试直接搜索包含关键项目的表格
        if not table_info:
            for table_info in tables:
                df = table_info['data']
                full_text = ''
                for _, row in df.iterrows():
                    row_text = ' '.join(str(x) for x in row if x)
                    full_text += row_text + ' '
                
                match_count = sum(1 for kw in item_keywords if kw in full_text)
                if match_count >= 3:
                    logger.info(f"通过关键项目匹配找到资产负债表，匹配 {match_count} 个项目")
                    break
            else:
                logger.warning("未找到资产负债表")
                if callback:
                    callback(93, "未找到资产负债表")
                return None
        
        df = table_info['data'].copy()
        
        # 清理和转换数据
        cleaned_df = self._clean_financial_table(df)
        
        logger.info(f"提取资产负债表：{len(cleaned_df)} 行")
        
        if callback:
            callback(95, f"资产负债表提取完成，共 {len(cleaned_df)} 行")
        
        return cleaned_df

    def extract_cashflow_statement(
        self,
        tables: List[Dict],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Optional[pd.DataFrame]:
        """
        从表格中提取现金流量表数据

        Args:
            tables: PDF 解析得到的表格列表
            progress_callback: 进度回调函数

        Returns:
            现金流量表 DataFrame
        """
        callback = progress_callback or self.progress_callback
        
        if callback:
            callback(96, "正在提取现金流量表...")
        
        # 搜索现金流量表 - 增强关键词覆盖
        statement_keywords = [
            '现金流量表', 'Cash Flow', '现金流',
            '综合现金流量表', 'Consolidated Cash Flow Statement',
            'Cash Flow Statement'
        ]
        
        # 增强现金流量表关键词，支持更广泛的术语
        item_keywords = [
            # 经营活动
            '经营活动', '经营所得现金', '经营业务现金',
            '经营活动现金流', '经营现金流', '经营现金',
            '客户存款', '存放央行', '同业存放',
            '贷款垫款', '已收保费', '再保险业务',
            # 投资活动
            '投资活动', '投资现金流', '投资现金',
            '购建固定', '处置固定', '取得投资', '处置投资',
            '投资收益', '利息收入', '股息收入',
            # 筹资活动
            '筹资活动', '筹资现金流', '筹资现金',
            '吸收投资', '发行股票', '发行债券',
            '偿还债务', '分配股利', '支付利息',
            # 现金变动
            '现金及现金等价物', '现金增加', '现金减少',
            '汇率变动', '汇兑损益',
            # 补充资料
            '折旧', '摊销', '财务费用', '汇兑收益'
        ]
        
        table_info = self._find_best_table_for_statement(tables, statement_keywords, item_keywords)
        
        # 如果没找到，尝试直接搜索包含关键项目的表格
        if not table_info:
            for table_info in tables:
                df = table_info['data']
                full_text = ''
                for _, row in df.iterrows():
                    row_text = ' '.join(str(x) for x in row if x)
                    full_text += row_text + ' '
                
                match_count = sum(1 for kw in item_keywords if kw in full_text)
                if match_count >= 2:
                    logger.info(f"通过关键项目匹配找到现金流量表，匹配 {match_count} 个项目")
                    break
            else:
                logger.warning("未找到现金流量表")
                if callback:
                    callback(96, "未找到现金流量表")
                return None
        
        df = table_info['data'].copy()
        
        # 清理和转换数据
        cleaned_df = self._clean_financial_table(df)
        
        logger.info(f"提取现金流量表：{len(cleaned_df)} 行")
        
        if callback:
            callback(98, f"现金流量表提取完成，共 {len(cleaned_df)} 行")
        
        return cleaned_df

    def _clean_financial_table(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        清理财务表格数据

        Args:
            df: 原始 DataFrame

        Returns:
            清理后的 DataFrame
        """
        # 清理空白行和列
        df = df.replace('', pd.NA)
        df = df.dropna(how='all')
        
        # 清理列名
        if len(df) > 0:
            # 尝试识别表头
            header_row = self._find_header_row(df)
            if header_row > 0:
                df.columns = df.iloc[header_row]
                df = df.iloc[header_row + 1:].reset_index(drop=True)
        
        # 清理数值中的单位和符号
        for col in df.columns:
            if df[col].dtype == object:
                df[col] = df[col].apply(self._parse_financial_value)
        
        return df

    def _find_header_row(
        self,
        df: pd.DataFrame
    ) -> int:
        """
        查找表头行

        Args:
            df: DataFrame

        Returns:
            表头行索引
        """
        # 简单策略：查找包含"项目"或"Item"的行
        for idx, row in df.iterrows():
            row_text = ' '.join(str(x) for x in row if x)
            if any(kw in row_text for kw in ['项目', 'Item', '科目', 'Note']):
                return idx
        return 0

    def _parse_financial_value(
        self,
        value: Any
    ) -> Any:
        """
        解析财务数值

        Args:
            value: 原始值

        Returns:
            解析后的值
        """
        if pd.isna(value):
            return None
        
        if isinstance(value, (int, float)):
            return float(value)
        
        # 转换为字符串
        text = str(value).strip()
        
        # 移除千位分隔符和货币符号
        text = re.sub(r'[¥$€，]', '', text)
        text = text.replace(',', '')
        
        # 处理括号表示负数
        is_negative = '(' in text and ')' in text
        text = text.replace('(', '').replace(')', '')
        
        # 处理单位
        multiplier = 1
        if '亿' in text:
            multiplier = 1e8
            text = text.replace('亿', '')
        elif '万' in text:
            multiplier = 1e4
            text = text.replace('万', '')
        elif '千' in text:
            multiplier = 1e3
            text = text.replace('千', '')
        
        try:
            result = float(text) * multiplier
            return -result if is_negative else result
        except ValueError:
            return value

    def map_metrics(
        self,
        df: pd.DataFrame,
        statement_type: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        映射财务指标

        Args:
            df: 财务表格 DataFrame
            statement_type: 报表类型
            progress_callback: 进度回调函数

        Returns:
            指标字典
        """
        callback = progress_callback or self.progress_callback
        
        if statement_type not in FINANCIAL_METRICS_MAP:
            return {}
        
        metrics_config = FINANCIAL_METRICS_MAP[statement_type]
        result = {}
        
        if callback:
            callback(88, f"正在映射{statement_type}指标...")
        
        # 遍历每个指标
        for metric_name, keywords in metrics_config.items():
            # 在 DataFrame 中查找匹配的行
            for idx, row in df.iterrows():
                if len(row) == 0:
                    continue
                
                # 在第一列查找指标名称
                item_name = str(row.iloc[0]) if len(row) > 0 else ''
                
                if any(kw in item_name for kw in keywords):
                    # 获取数值（通常是后面的列）
                    for col_idx in range(1, len(row)):
                        value = row.iloc[col_idx]
                        if value and not pd.isna(value):
                            result[metric_name] = {
                                'name': item_name,
                                'value': self._parse_financial_value(value),
                                'row': idx
                            }
                            break
        
        if callback:
            callback(89, f"已映射 {len(result)} 个{statement_type}指标")
        
        return result

    def extract_all_from_pdf(
        self,
        pdf_path: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        从 PDF 文件中提取所有财务数据

        Args:
            pdf_path: PDF 文件路径
            progress_callback: 进度回调函数

        Returns:
            包含所有提取数据的字典
        """
        callback = progress_callback or self.progress_callback
        
        logger.info(f"开始提取财务数据：{pdf_path}")
        
        if callback:
            callback(0, f"开始处理：{Path(pdf_path).name}")
        
        # 解析 PDF（已包含进度回调）
        result = parse_financial_pdf(pdf_path, progress_callback=callback)
        tables = result['tables']
        
        if callback:
            callback(88, f"PDF 解析完成，发现 {len(tables)} 个表格，开始提取报表")
        
        # 提取三大报表
        income_statement = self.extract_income_statement(tables, callback)
        balance_sheet = self.extract_balance_sheet(tables, callback)
        cashflow_statement = self.extract_cashflow_statement(tables, callback)
        
        # 映射指标
        metrics = {}
        if income_statement is not None:
            metrics['income'] = self.map_metrics(income_statement, 'income_statement', callback)
        if balance_sheet is not None:
            metrics['balance'] = self.map_metrics(balance_sheet, 'balance_sheet', callback)
        if cashflow_statement is not None:
            metrics['cashflow'] = self.map_metrics(cashflow_statement, 'cashflow_statement', callback)
        
        if callback:
            callback(100, f"财务数据提取完成")
        
        return {
            'source_file': pdf_path,
            'pdf_info': result['info'],
            'income_statement': income_statement,
            'balance_sheet': balance_sheet,
            'cashflow_statement': cashflow_statement,
            'metrics': metrics,
            'extracted_at': datetime.now().isoformat()
        }


def extract_financials_from_directory(
    directory: str,
    output_dir: str = None,
    progress_callback: Optional[Callable[[float, str], None]] = None
) -> Dict[str, Any]:
    """
    从目录中提取所有 PDF 财报

    Args:
        directory: PDF 文件目录
        output_dir: 输出目录
        progress_callback: 进度回调函数

    Returns:
        提取结果
    """
    directory = Path(directory)
    pdf_files = list(directory.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"目录 {directory} 中没有找到 PDF 文件")
        return {}
    
    logger.info(f"找到 {len(pdf_files)} 个 PDF 文件")
    
    if progress_callback:
        progress_callback(0, f"找到 {len(pdf_files)} 个 PDF 文件")
    
    extractor = FinancialExtractor(progress_callback=progress_callback)
    all_results = {}
    
    for i, pdf_file in enumerate(pdf_files):
        try:
            # 计算整体进度
            overall_progress = ((i + 1) / len(pdf_files)) * 100
            
            if progress_callback:
                progress_callback(overall_progress - 10, f"处理文件 {i+1}/{len(pdf_files)}: {pdf_file.name}")
            
            result = extractor.extract_all_from_pdf(str(pdf_file), progress_callback)
            all_results[pdf_file.name] = result
            
            if progress_callback:
                progress_callback(overall_progress, f"完成：{pdf_file.name}")
                
        except Exception as e:
            logger.error(f"处理 {pdf_file.name} 失败：{e}")
            if progress_callback:
                progress_callback(0, f"处理 {pdf_file.name} 失败：{str(e)[:60]}")
    
    # 保存结果
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if progress_callback:
            progress_callback(95, "正在保存结果...")
        
        # 保存为 parquet 和 JSON
        for file_name, result in all_results.items():
            base_name = Path(file_name).stem
            
            # 保存报表
            if result['income_statement'] is not None:
                result['income_statement'].to_parquet(
                    output_path / f"{base_name}_income.parquet",
                    index=False
                )
            if result['balance_sheet'] is not None:
                result['balance_sheet'].to_parquet(
                    output_path / f"{base_name}_balance.parquet",
                    index=False
                )
            if result['cashflow_statement'] is not None:
                result['cashflow_statement'].to_parquet(
                    output_path / f"{base_name}_cashflow.parquet",
                    index=False
                )
        
        # 保存汇总数据
        summary = []
        for file_name, result in all_results.items():
            metrics = result.get('metrics', {})
            row = {
                'file': file_name,
                'extracted_at': result.get('extracted_at', '')
            }
            
            # 提取关键指标
            if 'income' in metrics:
                if 'revenue' in metrics['income']:
                    row['revenue'] = metrics['income']['revenue']['value']
                if 'net_profit' in metrics['income']:
                    row['net_profit'] = metrics['income']['net_profit']['value']
            
            if 'balance' in metrics:
                if 'total_assets' in metrics['balance']:
                    row['total_assets'] = metrics['balance']['total_assets']['value']
                if 'total_equity' in metrics['balance']:
                    row['total_equity'] = metrics['balance']['total_equity']['value']
            
            if 'cashflow' in metrics:
                if 'operating_cf' in metrics['cashflow']:
                    row['operating_cf'] = metrics['cashflow']['operating_cf']['value']
            
            summary.append(row)
        
        summary_df = pd.DataFrame(summary)
        summary_df.to_parquet(output_path / "summary.parquet", index=False)
        summary_df.to_excel(output_path / "summary.xlsx", index=False)
        
        logger.info(f"结果已保存到：{output_path}")
        
        if progress_callback:
            progress_callback(100, f"所有结果已保存到：{output_path}")
    
    return all_results


if __name__ == "__main__":
    # 测试代码
    import sys
    
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = "Financial_Report/25Q3 CN AC.pdf"
    
    print(f"测试提取：{pdf_file}")
    
    # 使用进度回调进行测试
    def test_progress_callback(progress: float, message: str):
        print(f"[PROGRESS] {progress:5.1f}% - {message}")
    
    extractor = FinancialExtractor(progress_callback=test_progress_callback)
    result = extractor.extract_all_from_pdf(pdf_file, test_progress_callback)
    
    print(f"\nPDF 信息:")
    print(f"  文件名：{result['pdf_info']['filename']}")
    print(f"  页数：{result['pdf_info']['pages']}")
    
    print(f"\n提取的报表:")
    if result['income_statement'] is not None:
        print(f"  利润表：{len(result['income_statement'])} 行")
    if result['balance_sheet'] is not None:
        print(f"  资产负债表：{len(result['balance_sheet'])} 行")
    if result['cashflow_statement'] is not None:
        print(f"  现金流量表：{len(result['cashflow_statement'])} 行")
    
    print(f"\n关键指标:")
    metrics = result.get('metrics', {})
    for statement, items in metrics.items():
        print(f"  {statement}:")
        for key, value in list(items.items())[:5]:
            print(f"    {key}: {value.get('value', 'N/A')}")