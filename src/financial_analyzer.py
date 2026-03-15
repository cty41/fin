"""
财务分析模块

功能：
- 计算财务比率
- 趋势分析
- 企业间比较
- 估值模型基础数据
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from loguru import logger
from datetime import datetime
import json


# 财务比率计算公式
FINANCIAL_RATIOS = {
    # 盈利能力
    'gross_margin': {
        'name': '毛利率',
        'formula': 'gross_profit / revenue',
        'category': 'profitability'
    },
    'net_margin': {
        'name': '净利率',
        'formula': 'net_profit / revenue',
        'category': 'profitability'
    },
    'roe': {
        'name': '净资产收益率',
        'formula': 'net_profit / total_equity',
        'category': 'profitability'
    },
    'roa': {
        'name': '总资产收益率',
        'formula': 'net_profit / total_assets',
        'category': 'profitability'
    },
    'roic': {
        'name': '投入资本回报率',
        'formula': 'nopat / invested_capital',
        'category': 'profitability'
    },
    
    # 偿债能力
    'current_ratio': {
        'name': '流动比率',
        'formula': 'total_current_assets / total_current_liabilities',
        'category': 'solvency'
    },
    'quick_ratio': {
        'name': '速动比率',
        'formula': '(total_current_assets - inventory) / total_current_liabilities',
        'category': 'solvency'
    },
    'debt_to_asset': {
        'name': '资产负债率',
        'formula': 'total_liabilities / total_assets',
        'category': 'solvency'
    },
    'debt_to_equity': {
        'name': '产权比率',
        'formula': 'total_liabilities / total_equity',
        'category': 'solvency'
    },
    'interest_coverage': {
        'name': '利息保障倍数',
        'formula': 'operating_profit / interest_expense',
        'category': 'solvency'
    },
    
    # 营运能力
    'inventory_turnover': {
        'name': '存货周转率',
        'formula': 'cost_of_revenue / inventory',
        'category': 'efficiency'
    },
    'receivables_turnover': {
        'name': '应收账款周转率',
        'formula': 'revenue / accounts_receivable',
        'category': 'efficiency'
    },
    'asset_turnover': {
        'name': '总资产周转率',
        'formula': 'revenue / total_assets',
        'category': 'efficiency'
    },
    
    # 现金流
    'operating_cf_ratio': {
        'name': '经营现金流比率',
        'formula': 'operating_cf / net_profit',
        'category': 'cashflow'
    },
    'fcf_yield': {
        'name': '自由现金流收益率',
        'formula': 'free_cashflow / market_cap',
        'category': 'cashflow'
    },
    'capex_ratio': {
        'name': '资本开支比率',
        'formula': 'capex / operating_cf',
        'category': 'cashflow'
    },
}


class FinancialAnalyzer:
    """财务分析器"""

    def __init__(self):
        pass

    def calculate_ratios(
        self,
        metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        计算财务比率

        Args:
            metrics: 财务指标字典

        Returns:
            比率字典
        """
        ratios = {}
        
        # 合并所有指标
        all_metrics = {}
        for statement in ['income', 'balance', 'cashflow']:
            if statement in metrics:
                for key, value in metrics[statement].items():
                    if isinstance(value, dict):
                        all_metrics[key] = value.get('value')
                    else:
                        all_metrics[key] = value
        
        # 计算每个比率
        for ratio_key, ratio_info in FINANCIAL_RATIOS.items():
            try:
                value = self._calculate_single_ratio(ratio_key, all_metrics)
                if value is not None:
                    ratios[ratio_key] = {
                        'name': ratio_info['name'],
                        'value': value,
                        'category': ratio_info['category']
                    }
            except Exception as e:
                logger.debug(f"计算 {ratio_info['name']} 失败：{e}")
        
        return ratios

    def _calculate_single_ratio(
        self,
        ratio_key: str,
        metrics: Dict[str, Any]
    ) -> Optional[float]:
        """
        计算单个比率

        Args:
            ratio_key: 比率键
            metrics: 指标字典

        Returns:
            比率值
        """
        def get_value(key: str) -> Optional[float]:
            return metrics.get(key)
        
        if ratio_key == 'gross_margin':
            gross_profit = get_value('gross_profit')
            revenue = get_value('revenue')
            if gross_profit and revenue and revenue != 0:
                return gross_profit / revenue
        
        elif ratio_key == 'net_margin':
            net_profit = get_value('net_profit')
            revenue = get_value('revenue')
            if net_profit and revenue and revenue != 0:
                return net_profit / revenue
        
        elif ratio_key == 'roe':
            net_profit = get_value('net_profit')
            total_equity = get_value('total_equity')
            if net_profit and total_equity and total_equity != 0:
                return net_profit / total_equity
        
        elif ratio_key == 'roa':
            net_profit = get_value('net_profit')
            total_assets = get_value('total_assets')
            if net_profit and total_assets and total_assets != 0:
                return net_profit / total_assets
        
        elif ratio_key == 'current_ratio':
            current_assets = get_value('total_current_assets')
            current_liabilities = get_value('total_current_liabilities')
            if current_assets and current_liabilities and current_liabilities != 0:
                return current_assets / current_liabilities
        
        elif ratio_key == 'quick_ratio':
            current_assets = get_value('total_current_assets')
            inventory = get_value('inventory')
            current_liabilities = get_value('total_current_liabilities')
            if current_assets and current_liabilities and current_liabilities != 0:
                return (current_assets - (inventory or 0)) / current_liabilities
        
        elif ratio_key == 'debt_to_asset':
            total_liabilities = get_value('total_liabilities')
            total_assets = get_value('total_assets')
            if total_liabilities and total_assets and total_assets != 0:
                return total_liabilities / total_assets
        
        elif ratio_key == 'debt_to_equity':
            total_liabilities = get_value('total_liabilities')
            total_equity = get_value('total_equity')
            if total_liabilities and total_equity and total_equity != 0:
                return total_liabilities / total_equity
        
        elif ratio_key == 'operating_cf_ratio':
            operating_cf = get_value('operating_cf')
            net_profit = get_value('net_profit')
            if operating_cf and net_profit and net_profit != 0:
                return operating_cf / net_profit
        
        return None

    def trend_analysis(
        self,
        historical_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        趋势分析

        Args:
            historical_data: 历史数据列表

        Returns:
            趋势分析结果
        """
        if not historical_data:
            return {}
        
        # 转换为 DataFrame
        df = pd.DataFrame(historical_data)
        
        # 计算增长率
        growth_rates = {}
        key_metrics = ['revenue', 'net_profit', 'total_assets', 'total_equity', 'operating_cf']
        
        for metric in key_metrics:
            if metric in df.columns:
                values = df[metric].dropna()
                if len(values) > 1:
                    # 计算复合增长率
                    first_value = values.iloc[0]
                    last_value = values.iloc[-1]
                    periods = len(values)
                    
                    if first_value > 0:
                        cagr = (last_value / first_value) ** (1 / (periods - 1)) - 1
                        growth_rates[metric] = {
                            'cagr': cagr,
                            'total_growth': (last_value - first_value) / first_value,
                            'values': values.tolist()
                        }
        
        return {
            'growth_rates': growth_rates,
            'data_points': len(historical_data)
        }

    def compare_companies(
        self,
        company_data: Dict[str, Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        多公司比较

        Args:
            company_data: {公司名：指标字典}

        Returns:
            比较 DataFrame
        """
        comparison_data = []
        
        for company_name, metrics in company_data.items():
            row = {'company': company_name}
            
            # 计算比率
            analyzer = FinancialAnalyzer()
            ratios = analyzer.calculate_ratios(metrics)
            
            # 添加关键指标
            for statement in ['income', 'balance', 'cashflow']:
                if statement in metrics:
                    for key, value in metrics[statement].items():
                        if isinstance(value, dict):
                            row[f"{statement}_{key}"] = value.get('value')
                        else:
                            row[f"{statement}_{key}"] = value
            
            # 添加比率
            for ratio_key, ratio_info in ratios.items():
                row[f"ratio_{ratio_key}"] = ratio_info['value']
            
            comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)

    def generate_valuation_metrics(
        self,
        metrics: Dict[str, Any],
        market_cap: float = None,
        shares_outstanding: float = None
    ) -> Dict[str, Any]:
        """
        生成估值相关指标

        Args:
            metrics: 财务指标字典
            market_cap: 市值
            shares_outstanding: 总股本

        Returns:
            估值指标
        """
        valuation = {}
        
        # 合并指标
        all_metrics = {}
        for statement in ['income', 'balance', 'cashflow']:
            if statement in metrics:
                for key, value in metrics[statement].items():
                    if isinstance(value, dict):
                        all_metrics[key] = value.get('value')
                    else:
                        all_metrics[key] = value
        
        # 每股收益
        net_profit = all_metrics.get('net_profit')
        if shares_outstanding and shares_outstanding > 0:
            valuation['eps'] = net_profit / shares_outstanding
        
        # 每股净资产
        total_equity = all_metrics.get('total_equity')
        if shares_outstanding and shares_outstanding > 0:
            valuation['bvps'] = total_equity / shares_outstanding
        
        # 市盈率 (PE)
        if market_cap and net_profit and net_profit > 0:
            valuation['pe'] = market_cap / net_profit
        
        # 市净率 (PB)
        if market_cap and total_equity and total_equity > 0:
            valuation['pb'] = market_cap / total_equity
        
        # 市销率 (PS)
        revenue = all_metrics.get('revenue')
        if market_cap and revenue and revenue > 0:
            valuation['ps'] = market_cap / revenue
        
        # 企业价值倍数 (EV/EBIT)
        ebit = all_metrics.get('operating_profit')
        if ebit and ebit > 0:
            # 简化计算，假设 EV ≈ 市值
            if market_cap:
                valuation['ev_ebit'] = market_cap / ebit
        
        # 自由现金流收益率
        fcf = all_metrics.get('free_cashflow')
        if fcf and market_cap:
            valuation['fcf_yield'] = fcf / market_cap
        
        return valuation

    def dupont_analysis(
        self,
        metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        杜邦分析 - 拆解 ROE

        Args:
            metrics: 财务指标字典

        Returns:
            杜邦分析结果
        """
        all_metrics = {}
        for statement in ['income', 'balance', 'cashflow']:
            if statement in metrics:
                for key, value in metrics[statement].items():
                    if isinstance(value, dict):
                        all_metrics[key] = value.get('value')
                    else:
                        all_metrics[key] = value
        
        net_profit = all_metrics.get('net_profit')
        revenue = all_metrics.get('revenue')
        total_assets = all_metrics.get('total_assets')
        total_equity = all_metrics.get('total_equity')
        
        if not all([net_profit, revenue, total_assets, total_equity]):
            return {}
        
        # ROE = 净利率 × 总资产周转率 × 权益乘数
        net_margin = net_profit / revenue  # 净利率
        asset_turnover = revenue / total_assets  # 总资产周转率
        equity_multiplier = total_assets / total_equity  # 权益乘数
        
        roe = net_margin * asset_turnover * equity_multiplier
        
        return {
            'roe': roe,
            'net_margin': net_margin,
            'asset_turnover': asset_turnover,
            'equity_multiplier': equity_multiplier,
            'breakdown': {
                'profitability': net_margin,
                'efficiency': asset_turnover,
                'leverage': equity_multiplier
            }
        }

    def generate_analysis_report(
        self,
        metrics: Dict[str, Any],
        company_name: str = "Unknown"
    ) -> Dict[str, Any]:
        """
        生成完整分析报告

        Args:
            metrics: 财务指标字典
            company_name: 公司名称

        Returns:
            分析报告
        """
        analyzer = FinancialAnalyzer()
        
        # 计算比率
        ratios = analyzer.calculate_ratios(metrics)
        
        # 杜邦分析
        dupont = analyzer.dupont_analysis(metrics)
        
        # 估值指标
        valuation = analyzer.generate_valuation_metrics(metrics)
        
        # 合并指标
        all_metrics = {}
        for statement in ['income', 'balance', 'cashflow']:
            if statement in metrics:
                for key, value in metrics[statement].items():
                    if isinstance(value, dict):
                        all_metrics[key] = {
                            'name': value.get('name', key),
                            'value': value.get('value')
                        }
                    else:
                        all_metrics[key] = {'value': value}
        
        return {
            'company': company_name,
            'generated_at': datetime.now().isoformat(),
            'metrics': all_metrics,
            'ratios': ratios,
            'dupont_analysis': dupont,
            'valuation': valuation,
        }


def analyze_financial_reports(
    data_dir: str,
    output_dir: str = None
) -> Dict[str, Any]:
    """
    分析财务报告的便捷函数

    Args:
        data_dir: 数据目录（包含提取的 parquet 文件）
        output_dir: 输出目录

    Returns:
        分析结果
    """
    data_path = Path(data_dir)
    
    if not data_path.exists():
        logger.error(f"目录不存在：{data_dir}")
        return {}
    
    analyzer = FinancialAnalyzer()
    results = {}
    
    # 读取所有 summary 文件
    summary_file = data_path / "summary.parquet"
    if summary_file.exists():
        summary_df = pd.read_parquet(summary_file)
        results['summary'] = summary_df.to_dict('records')
    
    # 生成分析报告
    reports = []
    for parquet_file in data_path.glob("*_income.parquet"):
        base_name = parquet_file.stem.replace('_income', '')
        
        # 读取三大报表
        income_df = pd.read_parquet(parquet_file)
        balance_file = data_path / f"{base_name}_balance.parquet"
        cashflow_file = data_path / f"{base_name}_cashflow.parquet"
        
        # 构建指标字典
        metrics = {}
        
        # 从文件名提取公司信息
        company_name = base_name
        
        # 生成报告
        report = analyzer.generate_analysis_report(metrics, company_name)
        reports.append(report)
    
    results['reports'] = reports
    
    # 保存结果
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存分析报告
        with open(output_path / "analysis_reports.json", 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"分析报告已保存到：{output_path}")
    
    return results


if __name__ == "__main__":
    # 测试代码
    print("财务分析模块测试")
    
    # 示例指标
    test_metrics = {
        'income': {
            'revenue': {'value': 1000000000},
            'gross_profit': {'value': 400000000},
            'net_profit': {'value': 150000000},
        },
        'balance': {
            'total_assets': {'value': 2000000000},
            'total_equity': {'value': 1000000000},
            'total_current_assets': {'value': 800000000},
            'total_current_liabilities': {'value': 400000000},
            'total_liabilities': {'value': 1000000000},
            'inventory': {'value': 200000000},
        },
        'cashflow': {
            'operating_cf': {'value': 200000000},
        }
    }
    
    analyzer = FinancialAnalyzer()
    
    # 计算比率
    ratios = analyzer.calculate_ratios(test_metrics)
    print("\n财务比率:")
    for key, ratio in ratios.items():
        print(f"  {ratio['name']}: {ratio['value']:.4f}")
    
    # 杜邦分析
    dupont = analyzer.dupont_analysis(test_metrics)
    print("\n杜邦分析:")
    print(f"  ROE: {dupont.get('roe', 0):.4f}")
    print(f"  净利率：{dupont.get('net_margin', 0):.4f}")
    print(f"  总资产周转率：{dupont.get('asset_turnover', 0):.4f}")
    print(f"  权益乘数：{dupont.get('equity_multiplier', 0):.4f}")