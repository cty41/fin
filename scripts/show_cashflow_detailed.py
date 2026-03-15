#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
展示小米集团详细现金流量表数据
"""
import akshare as ak
import pandas as pd
from pathlib import Path
from datetime import datetime

OUTPUT_DIR = Path(r"C:\codes\fin\data\hk_share\financial_reports\01810")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def main():
    print("=" * 70)
    print("小米集团现金流量表详解")
    print("=" * 70)
    
    stock_code = "01810"
    
    # 获取现金流量表
    print("\n正在获取现金流量表...")
    df = ak.stock_financial_hk_report_em(
        stock=stock_code, 
        symbol="现金流量表", 
        indicator="年度"
    )
    
    if df is not None and not df.empty:
        print(f"✓ 成功获取 {len(df)} 条记录")
        
        # 转换日期
        df['REPORT_DATE'] = pd.to_datetime(df['REPORT_DATE'])
        
        # 获取最新年度
        latest_date = df['REPORT_DATE'].max()
        latest_data = df[df['REPORT_DATE'] == latest_date]
        
        print(f"✓ 最新报告日期：{latest_date.strftime('%Y-%m-%d')}")
        
        # 关键科目
        key_items = [
            '经营业务现金净额',
            '投资业务现金净额',
            '融资业务现金净额',
            '现金净额',
            '期初现金',
            '期末现金',
            '除税前溢利 (业务利润)',
            '折旧及摊销',
            '购建固定资产',
            '处置固定资产',
            '新增借款',
            '偿还借款',
            '发行股份',
            '回购股份',
            '已付股息 (融资)',
            '已付税项',
            '存货 (增加) 减少',
            '应收帐款减少',
            '应付帐款及应计费用增加 (减少)'
        ]
        
        filtered = latest_data[latest_data['STD_ITEM_NAME'].isin(key_items)]
        
        print("\n" + "=" * 70)
        print(f"2024 年度现金流量表（关键科目）")
        print("=" * 70)
        print(f"\n{'科目名称':<40} {'金额 (亿元)':>15}")
        print("-" * 60)
        
        for _, row in filtered.iterrows():
            amount = row['AMOUNT'] / 1e8
            print(f"{row['STD_ITEM_NAME']:<40} {amount:>15,.2f}")
        
        # 分类汇总
        print("\n" + "=" * 70)
        print("现金流量分类汇总")
        print("=" * 70)
        
        # 经营活动
        operating_items = ['经营业务现金净额', '经营产生现金', '营运资金变动前经营溢利']
        operating = latest_data[latest_data['STD_ITEM_NAME'].isin(operating_items)]
        
        print("\n【经营活动现金流】")
        for _, row in operating.iterrows():
            amount = row['AMOUNT'] / 1e8
            print(f"  {row['STD_ITEM_NAME']:<35} {amount:>15,.2f} 亿元")
        
        # 投资活动
        investing_items = ['投资业务现金净额', '购建固定资产', '处置固定资产', '投资支付现金', '收回投资所得现金']
        investing = latest_data[latest_data['STD_ITEM_NAME'].isin(investing_items)]
        
        print("\n【投资活动现金流】")
        for _, row in investing.iterrows():
            amount = row['AMOUNT'] / 1e8
            print(f"  {row['STD_ITEM_NAME']:<35} {amount:>15,.2f} 亿元")
        
        # 融资活动
        financing_items = ['融资业务现金净额', '新增借款', '偿还借款', '发行股份', '回购股份', '已付股息 (融资)']
        financing = latest_data[latest_data['STD_ITEM_NAME'].isin(financing_items)]
        
        print("\n【融资活动现金流】")
        for _, row in financing.iterrows():
            amount = row['AMOUNT'] / 1e8
            print(f"  {row['STD_ITEM_NAME']:<35} {amount:>15,.2f} 亿元")
        
        # 保存数据
        output_file = OUTPUT_DIR / "cashflow_2024_detailed.csv"
        latest_data.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ 详细数据已保存到：{output_file}")
        
    else:
        print("❌ 未获取到数据")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
