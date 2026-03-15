#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
详细展示所有 49 个资产负债表科目
包含科目说明和最新数据
"""
import akshare as ak
import pandas as pd
from pathlib import Path
from datetime import datetime

# 输出目录
OUTPUT_DIR = Path(r"C:\codes\fin\data\hk_share\financial_reports\01810")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 科目详细说明
ITEM_DESCRIPTIONS = {
    # 资产类 - 流动资产
    '现金及等价物': '库存现金 + 银行存款 + 3 个月内到期的投资',
    '短期存款': '3 个月以上、1 年以内的定期存款',
    '受限制存款及现金': '使用受限的货币资金（保证金、冻结资金等）',
    '短期投资': '持有期限短、易变现的投资（股票、债券、基金等）',
    '应收帐款': '销售商品或提供劳务应收取的款项',
    '应收票据': '商业承兑汇票 + 银行承兑汇票',
    '预付款按金及其他应收款': '预付款项 + 押金 + 其他应收款项',
    '预付款项': '预付给供应商的货款',
    '预收款项': '预收客户的货款或服务款',
    '存货': '原材料 + 在产品 + 产成品 + 周转材料',
    '贷款及垫款 (流动)': '1 年内到期的发放贷款及垫款',
    '指定以公允价值记账之金融资产 (流动)': '1 年内到期的交易性金融资产',
    '流动资产合计': '全部流动资产的总和',
    '净流动资产': '流动资产 - 流动负债',
    
    # 资产类 - 非流动资产
    '物业厂房及设备': '固定资产（房屋、机器设备、运输工具等）',
    '无形资产': '专利权、商标权、著作权、软件等',
    '土地使用权': '土地使用权利',
    '长期投资': '持有期限超过 1 年的股权投资和债权投资',
    '其他投资': '其他长期金融资产',
    '中长期存款': '1 年以上的定期存款',
    '指定以公允价值记账之金融资产': '非流动的交易性金融资产',
    '递延税项资产': '可抵扣暂时性差异形成的资产',
    '非流动资产其他项目': '其他非流动资产',
    '非流动资产合计': '全部非流动资产的总和',
    '总资产': '流动资产 + 非流动资产',
    '总资产减流动负债': '总资产 - 流动负债',
    '总资产减总负债合计': '净资产',
    '净资产': '总资产 - 总负债',
    '可转换可赎回优先股': '可转换且可赎回的优先股',
    
    # 负债类 - 流动负债
    '应付帐款': '欠供应商的货款',
    '应付税项': '应交未交的税费',
    '其他应付款及应计费用': '其他应付款项 + 应付费用',
    '短期贷款': '1 年内到期的银行借款',
    '拨备 (流动)': '1 年内到期的预计负债',
    '流动负债合计': '全部流动负债的总和',
    '非流动负债其他项目': '其他非流动负债',
    '非流动负债合计': '全部非流动负债的总和',
    '总负债': '流动负债 + 非流动负债',
    
    # 负债类 - 非流动负债
    '长期贷款': '1 年以上到期的银行借款',
    '递延税项负债': '应纳税暂时性差异形成的负债',
    '拨备 (非流动)': '1 年以上到期的预计负债',
    '其他非流动负债': '其他长期负债',
    
    # 权益类
    '股本': '注册资本/股份面值总额',
    '储备': '资本公积 + 盈余公积 + 未分配利润等',
    '股东权益': '归属于母公司股东的权益',
    '少数股东权益': '子公司中不属于母公司的权益',
    '总权益': '股东权益 + 少数股东权益',
    '总权益及总负债': '总权益 + 总负债（应等于总资产）',
    '总权益及非流动负债': '总权益 + 非流动负债'
}

def main():
    print("=" * 70)
    print("小米集团资产负债表 - 全部 49 个科目详解")
    print("=" * 70)
    print(f"数据日期：{datetime.now().strftime('%Y-%m-%d')}")
    
    stock_code = "01810"
    
    # 获取资产负债表
    print("\n正在获取资产负债表数据...")
    balance_df = ak.stock_financial_hk_report_em(
        stock=stock_code, 
        symbol="资产负债表", 
        indicator="年度"
    )
    
    if balance_df is not None and not balance_df.empty:
        print(f"✓ 成功获取 {len(balance_df)} 条记录")
        
        # 转换日期
        balance_df['REPORT_DATE'] = pd.to_datetime(balance_df['REPORT_DATE'])
        
        # 获取最新一期数据
        latest_date = balance_df['REPORT_DATE'].max()
        latest_data = balance_df[balance_df['REPORT_DATE'] == latest_date]
        
        print(f"✓ 最新报告日期：{latest_date.strftime('%Y-%m-%d')}")
        
        # 获取所有科目
        all_items = sorted(balance_df['STD_ITEM_NAME'].unique())
        print(f"✓ 共有 {len(all_items)} 个会计科目")
        
        # 分类
        categories = {
            '💵 货币资金类': ['现金及等价物', '短期存款', '受限制存款及现金', '中长期存款', '短期投资'],
            '📦 应收类': ['应收帐款', '应收票据', '预付款按金及其他应收款', '预付款项', '预收款项'],
            '🏭 存货类': ['存货'],
            '🏢 长期资产类': ['物业厂房及设备', '无形资产', '土地使用权', '长期投资', '其他投资', '递延税项资产'],
            '💳 借款类': ['短期贷款', '长期贷款', '贷款及垫款 (流动)'],
            '📊 金融资': ['指定以公允价值记账之金融资产', '指定以公允价值记账之金融资产 (流动)'],
            '📋 应付款类': ['应付帐款', '应付税项', '其他应付款及应计费用'],
            '🔒 拨备类': ['拨备 (流动)', '拨备 (非流动)', '其他非流动负债'],
            '📈 权益类': ['股本', '储备', '股东权益', '少数股东权益', '总权益', '可转换可赎回优先股'],
            '📉 递延税项': ['递延税项负债'],
            '📊 合计类': ['流动资产合计', '非流动资产合计', '总资产', '流动负债合计', '非流动负债合计', '总负债', '总权益及总负债', '总权益及非流动负债', '总资产减总负债合计', '总资产减流动负债', '净流动资产', '净资产']
        }
        
        print("\n" + "=" * 70)
        print("科目详细列表")
        print("=" * 70)
        
        # 创建结果 DataFrame
        result_data = []
        
        for category, items in categories.items():
            print(f"\n{category}")
            print("-" * 70)
            
            for item in items:
                if item in all_items:
                    # 获取金额
                    row = latest_data[latest_data['STD_ITEM_NAME'] == item]
                    if not row.empty:
                        amount = row['AMOUNT'].values[0] / 1e8  # 转换为亿元
                        amount_str = f"{amount:,.2f} 亿元"
                    else:
                        amount_str = "N/A"
                    
                    # 获取说明
                    desc = ITEM_DESCRIPTIONS.get(item, '暂无说明')
                    
                    print(f"  • {item:<30} {amount_str:>15}  | {desc}")
                    
                    result_data.append({
                        '类别': category,
                        '科目名称': item,
                        '金额 (亿元)': amount if amount_str != "N/A" else None,
                        '说明': desc
                    })
        
        # 保存结果
        result_df = pd.DataFrame(result_data)
        output_file = OUTPUT_DIR / "all_balance_items_detailed.csv"
        result_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ 详细科目表已保存到：{output_file}")
        
        # 统计
        print("\n" + "=" * 70)
        print("统计信息")
        print("=" * 70)
        print(f"\n总科目数：{len(all_items)} 个")
        print(f"有数据的科目：{len(latest_data)} 个")
        print(f"分类数量：{len(categories)} 类")
        
        # 按类别统计
        print("\n各类别科目数量:")
        for category, items in categories.items():
            count = len([i for i in items if i in all_items])
            print(f"  {category}: {count} 个")
        
    else:
        print("❌ 未获取到数据")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
