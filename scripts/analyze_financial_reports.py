#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PDF 财报分析报告脚本

功能：
- 从本地目录读取 PDF 财报
- 提取营收、现金流、资产负债表数据
- 计算财务比率和估值指标
- 生成分析报告

使用方法：
python scripts/analyze_financial_reports.py
python scripts/analyze_financial_reports.py -i Financial_Report -o data/extracted_financials
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
import pandas as pd
from loguru import logger
from datetime import datetime
import json

from src.financial_extractor import FinancialExtractor
from src.financial_analyzer import FinancialAnalyzer
from src.pdf_parser import PDFParser


@click.command()
@click.option(
    "--input", "-i",
    type=click.Path(exists=True),
    default="Financial_Report",
    help="PDF 财报输入目录"
)
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="data/extracted_financials",
    help="分析结果输出目录"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细输出"
)
@click.option(
    "--progress", "-p",
    is_flag=True,
    help="显示详细进度输出"
)
def main(input: str, output: str, verbose: bool, progress: bool):
    """PDF 财报分析工具"""
    
    click.echo(f"\n{'='*70}")
    click.echo(f"📊 PDF 财报分析工具")
    click.echo(f"{'='*70}")
    
    input_path = Path(input)
    output_path = Path(output)
    
    click.echo(f"\n📂 输入目录：{input_path.absolute()}")
    click.echo(f"📂 输出目录：{output_path.absolute()}")
    
    # 定义进度回调函数
    def progress_callback(progress_pct: float, message: str):
        """进度回调函数 - Cline CLI 友好格式"""
        if progress or verbose:
            click.echo(f"[PROGRESS] {progress_pct:5.1f}% - {message}")
    
    # 检查输入目录
    pdf_files = list(input_path.glob("*.pdf"))
    if not pdf_files:
        click.echo(f"\n❌ 错误：目录中没有找到 PDF 文件")
        return
    
    click.echo(f"\n📄 找到 {len(pdf_files)} 个 PDF 文件:")
    for pdf in pdf_files:
        click.echo(f"   - {pdf.name}")
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 提取财务数据
    click.echo(f"\n{'='*70}")
    click.echo(f"📥 提取财务数据...")
    click.echo(f"{'='*70}")
    
    # 创建提取器，传入进度回调
    extractor = FinancialExtractor(progress_callback=progress_callback)
    all_results = {}
    
    total_files = len(pdf_files)
    for i, pdf_file in enumerate(pdf_files):
        try:
            # 显示整体进度
            overall_progress = ((i + 1) / total_files) * 100
            click.echo(f"\n[{i+1}/{total_files}] 处理：{pdf_file.name}")
            
            result = extractor.extract_all_from_pdf(str(pdf_file), progress_callback=progress_callback)
            all_results[pdf_file.name] = result
            
            # 显示提取结果摘要
            if result['income_statement'] is not None:
                click.echo(f"  ✓ 利润表：{len(result['income_statement'])} 行")
            else:
                click.echo(f"  ⚠ 利润表：未找到")
            
            if result['balance_sheet'] is not None:
                click.echo(f"  ✓ 资产负债表：{len(result['balance_sheet'])} 行")
            else:
                click.echo(f"  ⚠ 资产负债表：未找到")
            
            if result['cashflow_statement'] is not None:
                click.echo(f"  ✓ 现金流量表：{len(result['cashflow_statement'])} 行")
            else:
                click.echo(f"  ⚠ 现金流量表：未找到")
            
            # 显示整体完成进度
            if not (progress or verbose):
                # 简洁模式下显示进度条
                bar_len = 40
                filled = int(bar_len * (i + 1) / total_files)
                bar = '█' * filled + '░' * (bar_len - filled)
                click.echo(f"  进度：[{bar}] {overall_progress:.0f}%")
            
        except Exception as e:
            click.echo(f"  ❌ 处理失败：{e}")
            if verbose:
                import traceback
                traceback.print_exc()
    
    # 保存提取的原始数据
    click.echo(f"\n{'='*70}")
    click.echo(f"💾 保存提取的数据...")
    click.echo(f"{'='*70}")
    
    for file_name, result in all_results.items():
        base_name = Path(file_name).stem
        
        # 保存三大报表
        if result['income_statement'] is not None:
            try:
                result['income_statement'].to_parquet(
                    output_path / f"{base_name}_income.parquet",
                    index=False
                )
                click.echo(f"  ✓ {base_name}_income.parquet")
            except Exception as e:
                click.echo(f"  ❌ {base_name}_income.parquet: {e}")
        
        if result['balance_sheet'] is not None:
            try:
                result['balance_sheet'].to_parquet(
                    output_path / f"{base_name}_balance.parquet",
                    index=False
                )
                click.echo(f"  ✓ {base_name}_balance.parquet")
            except Exception as e:
                click.echo(f"  ❌ {base_name}_balance.parquet: {e}")
        
        if result['cashflow_statement'] is not None:
            try:
                result['cashflow_statement'].to_parquet(
                    output_path / f"{base_name}_cashflow.parquet",
                    index=False
                )
                click.echo(f"  ✓ {base_name}_cashflow.parquet")
            except Exception as e:
                click.echo(f"  ❌ {base_name}_cashflow.parquet: {e}")
    
    # 生成汇总数据
    click.echo(f"\n{'='*70}")
    click.echo(f"📋 生成汇总数据...")
    click.echo(f"{'='*70}")
    
    summary = []
    for file_name, result in all_results.items():
        metrics = result.get('metrics', {})
        row = {
            'file': file_name,
            'extracted_at': result.get('extracted_at', ''),
            'pages': result.get('pdf_info', {}).get('pages', 0),
        }
        
        # 提取关键指标
        if 'income' in metrics:
            if 'revenue' in metrics['income']:
                row['revenue'] = metrics['income']['revenue']['value']
            if 'gross_profit' in metrics['income']:
                row['gross_profit'] = metrics['income']['gross_profit']['value']
            if 'net_profit' in metrics['income']:
                row['net_profit'] = metrics['income']['net_profit']['value']
        
        if 'balance' in metrics:
            if 'total_assets' in metrics['balance']:
                row['total_assets'] = metrics['balance']['total_assets']['value']
            if 'total_equity' in metrics['balance']:
                row['total_equity'] = metrics['balance']['total_equity']['value']
            if 'total_liabilities' in metrics['balance']:
                row['total_liabilities'] = metrics['balance']['total_liabilities']['value']
        
        if 'cashflow' in metrics:
            if 'operating_cf' in metrics['cashflow']:
                row['operating_cf'] = metrics['cashflow']['operating_cf']['value']
            if 'free_cashflow' in metrics['cashflow']:
                row['free_cashflow'] = metrics['cashflow']['free_cashflow']['value']
        
        summary.append(row)
    
    summary_df = pd.DataFrame(summary)
    
    # 保存汇总
    try:
        summary_df.to_parquet(output_path / "summary.parquet", index=False)
        summary_df.to_excel(output_path / "summary.xlsx", index=False)
        click.echo(f"  ✓ summary.parquet")
        click.echo(f"  ✓ summary.xlsx")
    except Exception as e:
        click.echo(f"  ❌ 保存汇总失败：{e}")
    
    # 计算财务比率和生成分析报告
    click.echo(f"\n{'='*70}")
    click.echo(f"📈 步骤 2/3: 计算财务比率和生成分析报告...")
    click.echo(f"{'='*70}")
    
    analyzer = FinancialAnalyzer()
    analysis_reports = []
    
    for file_name, result in all_results.items():
        metrics = result.get('metrics', {})
        if not metrics:
            continue
        
        base_name = Path(file_name).stem
        click.echo(f"\n分析：{base_name}")
        
        # 生成分析报告
        report = analyzer.generate_analysis_report(metrics, base_name)
        analysis_reports.append(report)
        
        # 显示关键比率
        if report.get('ratios'):
            click.echo(f"  财务比率:")
            for key, ratio in list(report['ratios'].items())[:5]:
                click.echo(f"    {ratio['name']}: {ratio['value']:.4f}" if ratio['value'] else f"    {ratio['name']}: N/A")
        
        if report.get('dupont_analysis'):
            dupont = report['dupont_analysis']
            click.echo(f"  杜邦分析:")
            click.echo(f"    ROE: {dupont.get('roe', 0):.4f}")
            click.echo(f"    净利率：{dupont.get('net_margin', 0):.4f}")
            click.echo(f"    总资产周转率：{dupont.get('asset_turnover', 0):.4f}")
            click.echo(f"    权益乘数：{dupont.get('equity_multiplier', 0):.4f}")
    
    # 保存分析报告
    try:
        with open(output_path / "analysis_reports.json", 'w', encoding='utf-8') as f:
            json.dump(analysis_reports, f, ensure_ascii=False, indent=2)
        click.echo(f"\n  ✓ analysis_reports.json")
    except Exception as e:
        click.echo(f"  ❌ 保存分析报告失败：{e}")
    
    # 多公司比较（如果有多个文件）
    if len(analysis_reports) > 1:
        click.echo(f"\n{'='*70}")
        click.echo(f"📊 步骤 3/3: 生成多公司比较...")
        click.echo(f"{'='*70}")
        
        company_data = {}
        for report in analysis_reports:
            company_name = report.get('company', 'Unknown')
            metrics = report.get('metrics', {})
            
            # 重构指标格式
            reconstructed_metrics = {}
            for statement in ['income', 'balance', 'cashflow']:
                reconstructed_metrics[statement] = {}
                for key, value in metrics.items():
                    if isinstance(value, dict):
                        reconstructed_metrics[statement][key] = value.get('value')
            
            company_data[company_name] = reconstructed_metrics
        
        comparison_df = analyzer.compare_companies(company_data)
        
        try:
            comparison_df.to_parquet(output_path / "company_comparison.parquet", index=False)
            comparison_df.to_excel(output_path / "company_comparison.xlsx", index=False)
            click.echo(f"  ✓ company_comparison.parquet")
            click.echo(f"  ✓ company_comparison.xlsx")
        except Exception as e:
            click.echo(f"  ❌ 保存比较数据失败：{e}")
    
    # 完成
    click.echo(f"\n{'='*70}")
    click.echo(f"✅ 分析完成！")
    click.echo(f"{'='*70}")
    click.echo(f"\n📂 结果保存在：{output_path.absolute()}")
    click.echo(f"\n生成的文件:")
    click.echo(f"  - summary.parquet / summary.xlsx - 汇总数据")
    click.echo(f"  - *_income.parquet - 利润表")
    click.echo(f"  - *_balance.parquet - 资产负债表")
    click.echo(f"  - *_cashflow.parquet - 现金流量表")
    click.echo(f"  - analysis_reports.json - 分析报告")
    click.echo(f"  - company_comparison.parquet / .xlsx - 多公司比较")
    
    # 显示汇总数据预览
    click.echo(f"\n{'='*70}")
    click.echo(f"📋 汇总数据预览:")
    click.echo(f"{'='*70}")
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    print(summary_df.to_string())


if __name__ == "__main__":
    main()