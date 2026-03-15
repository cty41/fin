#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 Tushare 获取港股数据
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tushare_client import TushareClient
from config.settings import TUSHARE_TOKEN_FILE

def main():
    print("="*60)
    print("测试 Tushare 获取港股小米集团（01810.HK）数据")
    print("="*60)
    
    # 检查 Token
    if not TUSHARE_TOKEN_FILE.exists():
        print(f"❌ Token 文件不存在：{TUSHARE_TOKEN_FILE}")
        return
    
    with open(TUSHARE_TOKEN_FILE, 'r', encoding='utf-8') as f:
        token = f.read().strip()
    
    if not token:
        print("❌ Token 为空")
        return
    
    print(f"✓ Token 文件存在")
    
    # 初始化客户端
    try:
        client = TushareClient(TUSHARE_TOKEN_FILE)
        print("✓ Tushare 客户端初始化成功")
    except Exception as e:
        print(f"✗ 初始化失败：{e}")
        return
    
    # 测试获取股票列表
    print("\n测试 1: 获取股票列表...")
    try:
        stock_list = client.get_stock_list(exchange='HKSE')
        if not stock_list.empty:
            print(f"✓ 成功获取港股列表，共 {len(stock_list)} 只股票")
            
            # 查找小米集团
            xiaomi = stock_list[stock_list['name'].str.contains('小米', na=False)]
            if not xiaomi.empty:
                print(f"✓ 找到小米集团：{xiaomi.iloc[0]['ts_code']}")
            else:
                print("⚠️ 未找到小米集团")
        else:
            print("⚠️ 未获取到股票列表")
    except Exception as e:
        print(f"✗ 获取股票列表失败：{e}")
    
    # 测试获取财务指标
    print("\n测试 2: 获取小米集团财务指标...")
    try:
        # 小米集团的 ts_code 应该是 01810.HK
        indicators = client.get_fina_indicator('01810.HK', '20240101', '20241231')
        if not indicators.empty:
            print(f"✓ 成功获取财务指标，共 {len(indicators)} 条记录")
            print(f"\n最新数据:")
            print(indicators.head(5).to_string())
        else:
            print("⚠️ 未获取到财务指标")
    except Exception as e:
        print(f"✗ 获取财务指标失败：{e}")
        print("\n💡 提示：可能需要 Tushare 积分才能访问此接口")
        print("   访问 https://tushare.pro/document/1?doc_id=108 查看权限要求")
    
    # 测试获取资产负债表
    print("\n测试 3: 获取小米集团资产负债表...")
    try:
        balance = client.get_balance_sheet('01810.HK', '20240101', '20241231')
        if not balance.empty:
            print(f"✓ 成功获取资产负债表，共 {len(balance)} 条记录")
            print(f"\n最新数据:")
            print(balance.head(5).to_string())
        else:
            print("⚠️ 未获取到资产负债表")
    except Exception as e:
        print(f"✗ 获取资产负债表失败：{e}")
    
    # 测试获取公告
    print("\n测试 4: 获取小米集团公告...")
    try:
        announcements = client.get_announcements('01810.HK', '20240101', '20241231')
        if not announcements.empty:
            print(f"✓ 成功获取公告，共 {len(announcements)} 条记录")
            print(f"\n最新公告:")
            for i, row in announcements.head(5).iterrows():
                print(f"  {row.get('pub_date', 'N/A')} - {row.get('title', 'N/A')[:50]}")
        else:
            print("⚠️ 未获取到公告")
    except Exception as e:
        print(f"✗ 获取公告失败：{e}")
    
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)
    print("\n💡 说明:")
    print("1. Tushare 的免费接口可能有限制，需要积分解锁更多功能")
    print("2. 港股数据可能需要更高的积分权限")
    print("3. 建议访问 https://tushare.pro/document 查看接口权限说明")
    print("\n下一步:")
    print("1. 如果 Token 积分不足，可以每日签到获取积分")
    print("2. 或者使用 AKShare 作为补充数据源")

if __name__ == "__main__":
    main()
