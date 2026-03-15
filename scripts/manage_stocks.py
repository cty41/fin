"""
股票清单管理工具

功能：
- 更新股票清单
- 搜索股票
- 导出股票清单
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import click
from loguru import logger
from tabulate import tabulate

from src.stock_list import StockList
from config.settings import LOG_FORMAT, LOG_LEVEL


@click.group()
def cli():
    """股票清单管理工具"""
    pass


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk", "all"]),
    default="all",
    help="市场选择"
)
def update(market: str):
    """更新股票清单"""
    sl = StockList()
    
    if market in ["a", "all"]:
        click.echo("\n更新 A 股股票列表...")
        try:
            a_df = sl.update_a_share_list()
            click.echo(f"✓ 成功获取 {len(a_df)} 只 A 股股票")
        except Exception as e:
            click.echo(f"✗ 更新 A 股失败：{e}")
    
    if market in ["hk", "all"]:
        click.echo("\n更新港股股票列表...")
        try:
            hk_df = sl.update_hk_share_list()
            click.echo(f"✓ 成功获取 {len(hk_df)} 只港股股票")
        except Exception as e:
            click.echo(f"✗ 更新港股失败：{e}")
    
    click.echo("\n股票清单已更新完成!")


@cli.command()
@click.argument("keyword")
@click.option(
    "--market",
    type=click.Choice(["a", "hk"]),
    default="a",
    help="市场选择"
)
@click.option(
    "--limit",
    type=int,
    default=20,
    help="显示结果数量限制"
)
def search(keyword: str, market: str, limit: int):
    """搜索股票（支持代码、名称、拼音）"""
    sl = StockList()
    
    click.echo(f"\n搜索 '{keyword}'...\n")
    
    # 先尝试精确匹配代码
    if keyword.isdigit():
        result = sl.get_by_code(keyword, market)
        if result:
            click.echo(f"找到股票：{result['code']} - {result['name']}")
            # 显示详细信息
            click.echo("\n详细信息:")
            for key, value in result.items():
                if key not in ["pinyin", "pinyin_full"]:
                    click.echo(f"  {key}: {value}")
            return
    
    # 名称模糊搜索
    results = sl.search_by_name(keyword, market)
    
    if results:
        click.echo(f"找到 {len(results)} 只匹配的股票:\n")
        
        # 准备表格
        table_data = []
        for i, stock in enumerate(results[:limit]):
            row = {
                "#": i + 1,
                "代码": stock.get("code", "N/A"),
                "名称": stock.get("name", "N/A"),
            }
            # 添加行业
            for col in ["行业", "industry", "板块"]:
                if col in stock:
                    row["行业"] = stock[col]
                    break
            table_data.append(row)
        
        click.echo(tabulate(table_data, headers="keys", tablefmt="grid"))
        
        if len(results) > limit:
            click.echo(f"\n还有 {len(results) - limit} 只股票未显示")
        return
    
    # 拼音搜索
    results = sl.search_by_pinyin(keyword, market)
    
    if results:
        click.echo(f"拼音匹配到 {len(results)} 只股票:\n")
        
        table_data = []
        for i, stock in enumerate(results[:limit]):
            row = {
                "#": i + 1,
                "代码": stock.get("code", "N/A"),
                "名称": stock.get("name", "N/A"),
            }
            table_data.append(row)
        
        click.echo(tabulate(table_data, headers="keys", tablefmt="grid"))
        return
    
    click.echo(f"未找到匹配的股票：{keyword}")


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk", "all"]),
    default="all",
    help="市场选择"
)
@click.option(
    "--format",
    type=click.Choice(["excel", "csv"]),
    default="excel",
    help="导出格式"
)
@click.option(
    "--output",
    type=str,
    default=None,
    help="输出文件路径"
)
def export(market: str, format: str, output: str):
    """导出股票清单"""
    sl = StockList()
    
    if market in ["a", "all"]:
        click.echo("\n导出 A 股股票列表...")
        sl.load_a_share_list()
        output_file = sl.export_to_excel(market="a", output_file=output)
        click.echo(f"✓ A 股股票列表已导出到：{output_file}")
    
    if market in ["hk", "all"]:
        click.echo("\n导出港股股票列表...")
        sl.load_hk_share_list()
        output_file = sl.export_to_excel(market="hk", output_file=output)
        click.echo(f"✓ 港股股票列表已导出到：{output_file}")
    
    click.echo("\n导出完成!")


@cli.command()
@click.option(
    "--market",
    type=click.Choice(["a", "hk", "all"]),
    default="all",
    help="市场选择"
)
def stats(market: str):
    """查看股票清单统计"""
    sl = StockList()
    
    click.echo("\n股票清单统计:\n")
    click.echo("=" * 60)
    
    if market in ["a", "all"]:
        try:
            a_df = sl.load_a_share_list()
            click.echo(f"A 股股票数量：{len(a_df)}")
            
            # 行业统计
            for col in ["行业", "industry", "板块"]:
                if col in a_df.columns:
                    industry_counts = a_df[col].value_counts().head(10)
                    click.echo(f"\nA 股前 10 大行业:")
                    for industry, count in industry_counts.items():
                        click.echo(f"  {industry}: {count} 家")
                    break
        except Exception as e:
            click.echo(f"A 股数据加载失败：{e}")
    
    if market in ["hk", "all"]:
        try:
            hk_df = sl.load_hk_share_list()
            click.echo(f"\n港股股票数量：{len(hk_df)}")
        except Exception as e:
            click.echo(f"港股数据加载失败：{e}")
    
    click.echo("=" * 60)


@cli.command()
def clean():
    """清理缓存的股票清单"""
    from config.settings import (
        A_SHARE_STOCK_LIST_FILE,
        HK_SHARE_STOCK_LIST_FILE,
    )
    
    click.echo("\n确认要清理缓存的股票清单吗？")
    click.echo(f"  - {A_SHARE_STOCK_LIST_FILE}")
    click.echo(f"  - {HK_SHARE_STOCK_LIST_FILE}")
    
    if click.confirm("此操作不可逆，确认继续？"):
        try:
            if A_SHARE_STOCK_LIST_FILE.exists():
                A_SHARE_STOCK_LIST_FILE.unlink()
                click.echo("✓ 已删除 A 股股票清单缓存")
            
            if HK_SHARE_STOCK_LIST_FILE.exists():
                HK_SHARE_STOCK_LIST_FILE.unlink()
                click.echo("✓ 已删除港股股票清单缓存")
            
            click.echo("\n清理完成！下次使用时会自动重新下载。")
        except Exception as e:
            click.echo(f"清理失败：{e}")


if __name__ == "__main__":
    cli()
