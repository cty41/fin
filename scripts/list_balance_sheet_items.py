#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查看 akshare 资产负债表接口支持的所有科目类型
"""
import akshare as ak
import pandas as pd
from pathlib import Path

# 输出目录
OUTPUT_DIR = Path(r"C:\codes\fin\data\hk_share\financial_reports\01810")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def main():
    print("=" * 70)
    print("查看 akshare 资产负债表接口支持的所有科目")
    print("=" * 70)
    
    stock_code = "01810"
    
    # 获取资产负债表（年度）
    print("\n正在获取小米集团资产负债表（年度数据）...")
    balance_df = ak.stock_financial_hk_report_em(
        stock=stock_code, 
        symbol="资产负债表", 
        indicator="年度"
    )
    
    if balance_df is not None and not balance_df.empty:
        print(f"✓ 成功获取 {len(balance_df)} 条记录")
        
        # 获取所有科目名称
        all_items = balance_df['STD_ITEM_NAME'].unique()
        print(f"\n共有 {len(all_items)} 个不同的会计科目")
        
        # 分类统计
        print("\n" + "=" * 70)
        print("科目分类统计")
        print("=" * 70)
        
        # 流动资产
        current_assets_keywords = ['流动', '现金', '存款', '应收', '存货', '预付', '短期', '金融']
        current_assets = [item for item in all_items if any(kw in item for kw in current_assets_keywords)]
        
        # 非流动资产
        non_current_assets_keywords = ['非流动', '长期', '物业', '厂房', '设备', '无形', '投资', '递延']
        non_current_assets = [item for item in all_items if any(kw in item for kw in non_current_assets_keywords) and '流动' not in item]
        
        # 流动负债
        current_liabilities_keywords = ['流动', '应付', '短期', '借款', '贷款']
        current_liabilities = [item for item in all_items if any(kw in item for kw in current_liabilities_keywords)]
        
        # 非流动负债
        non_current_liabilities_keywords = ['非流动', '长期', '借款', '贷款', '递延', '债券']
        non_current_liabilities = [item for item in all_items if any(kw in item for kw in non_current_liabilities_keywords) and '流动' not in item]
        
        # 权益类
        equity_keywords = ['股本', '权益', '储备', '留存', '股东']
        equity = [item for item in all_items if any(kw in item for kw in equity_keywords)]
        
        print(f"\n【流动资产类】{len(current_assets)} 个科目")
        for item in sorted(current_assets):
            print(f"  • {item}")
        
        print(f"\n【非流动资产类】{len(non_current_assets)} 个科目")
        for item in sorted(non_current_assets):
            print(f"  • {item}")
        
        print(f"\n【流动负债类】{len(current_liabilities)} 个科目")
        for item in sorted(current_liabilities):
            print(f"  • {item}")
        
        print(f"\n【非流动负债类】{len(non_current_liabilities)} 个科目")
        for item in sorted(non_current_liabilities):
            print(f"  • {item}")
        
        print(f"\n【所有者权益类】{len(equity)} 个科目")
        for item in sorted(equity):
            print(f"  • {item}")
        
        # 显示所有科目（按字母顺序）
        print("\n" + "=" * 70)
        print("完整科目列表（按拼音排序）")
        print("=" * 70)
        for i, item in enumerate(sorted(all_items), 1):
            print(f"{i:3}. {item}")
        
        # 保存科目列表
        items_df = pd.DataFrame({'科目名称': sorted(all_items)})
        items_file = OUTPUT_DIR / "balance_sheet_items.csv"
        items_df.to_csv(items_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ 科目列表已保存到：{items_file}")
        
        # 获取最新一期的数据作为示例
        print("\n" + "=" * 70)
        print("最新一期数据示例（2024-12-31）")
        print("=" * 70)
        
        balance_df['REPORT_DATE'] = pd.to_datetime(balance_df['REPORT_DATE'])
        latest_date = balance_df['REPORT_DATE'].max()
        latest_data = balance_df[balance_df['REPORT_DATE'] == latest_date]
        
        print(f"\n报告日期：{latest_date.strftime('%Y-%m-%d')}")
        print(f"数据条数：{len(latest_data)}")
        print("\n前 20 个科目及金额:")
        print("-" * 70)
        for _, row in latest_data.head(20).iterrows():
            value = row['AMOUNT'] / 1e8
            print(f"  {row['STD_ITEM_NAME']:<30} {value:>15,.2f} 亿元")
        
    else:
        print("❌ 未获取到数据")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
