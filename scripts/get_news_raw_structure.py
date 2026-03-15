#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查看东方财富新闻 API 返回的原始数据结构
"""
import json
from curl_cffi import requests
from datetime import datetime


def get_news_raw_data(symbol="01810", page_size=5):
    """获取原始新闻数据"""
    url = "https://search-api-web.eastmoney.com/search/jsonp"
    
    inner_param = {
        "uid": "",
        "keyword": symbol,
        "type": ["cmsArticleWebOld"],
        "client": "web",
        "clientType": "web",
        "clientVersion": "curr",
        "param": {
            "cmsArticleWebOld": {
                "searchScope": "default",
                "sort": "default",
                "pageIndex": 1,
                "pageSize": page_size,
                "preTag": "<em>",
                "postTag": "</em>",
            }
        },
    }
    
    params = {
        "cb": "jQuery35101792940631092459_1764599530165",
        "param": json.dumps(inner_param, ensure_ascii=False),
        "_": str(int(datetime.now().timestamp() * 1000)),
    }
    
    headers = {
        "accept": "*/*",
        "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "en,zh-CN;q=0.9,zh;q=0.8",
        "cache-control": "no-cache",
        "connection": "keep-alive",
        "host": "search-api-web.eastmoney.com",
        "pragma": "no-cache",
        "referer": f"https://so.eastmoney.com/news/s?keyword={symbol}",
        "sec-ch-ua": '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "script",
        "sec-fetch-mode": "no-cors",
        "sec-fetch-site": "same-site",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
    }
    
    r = requests.get(url, params=params, headers=headers)
    data_text = r.text
    
    # 解析 JSONP
    data_json = json.loads(
        data_text.strip("jQuery35101792940631092459_1764599530165(")[:-1]
    )
    
    return data_json


def main():
    print("=" * 70)
    print("查看东方财富新闻 API 返回的原始数据结构")
    print("=" * 70)
    
    symbol = "01810"
    
    # 获取原始数据
    data_json = get_news_raw_data(symbol=symbol, page_size=3)
    
    # 查看顶层结构
    print("\n【API 返回的顶层结构】")
    print(f"键名：{list(data_json.keys())}")
    
    # 查看 result 结构
    if "result" in data_json:
        result = data_json["result"]
        print(f"\n【result 的键名】")
        print(f"{list(result.keys())}")
        
        # 查看新闻列表
        if "cmsArticleWebOld" in result:
            news_list = result["cmsArticleWebOld"]
            print(f"\n【新闻列表】共 {len(news_list)} 条")
            
            # 显示第 1 条新闻的所有字段
            if news_list:
                first_news = news_list[0]
                print(f"\n【单条新闻的字段】")
                print(f"键名：{list(first_news.keys())}")
                
                print(f"\n【字段详情】")
                print("-" * 70)
                for key, value in first_news.items():
                    value_str = str(value)[:100] if len(str(value)) > 100 else str(value)
                    print(f"  {key}: {value_str}")
                
                # 查看所有新闻的字段是否一致
                print(f"\n【所有新闻字段对比】")
                print("-" * 70)
                all_keys = set()
                for i, news in enumerate(news_list):
                    all_keys.update(news.keys())
                    print(f"新闻{i+1}的字段：{list(news.keys())}")
                
                print(f"\n所有字段集合：{all_keys}")
    
    # 查看分页信息
    if "page" in result:
        print(f"\n【分页信息】")
        print(f"{result['page']}")
    
    # 查看可用的过滤参数
    if "searchParams" in result:
        print(f"\n【搜索参数】")
        print(f"{result['searchParams']}")


if __name__ == "__main__":
    main()
