#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
工具函数
"""
from pathlib import Path
import re

def sanitize_filename(filename: str, max_length: int = 100) -> str:
    """
    清理文件名
    
    Args:
        filename: 原始文件名
        max_length: 最大长度
    
    Returns:
        str: 清理后的文件名
    """
    # 移除非法字符
    safe_name = re.sub(r'[^\w\u4e00-\u9fff._-]', '_', filename)
    # 限制长度
    safe_name = safe_name[:max_length]
    return safe_name

def format_stock_code(code: str, market: str) -> str:
    """
    格式化股票代码
    
    Args:
        code: 股票代码
        market: 市场 (a= A 股，hk=港股)
    
    Returns:
        str: 格式化后的代码
    """
    if market == 'a':
        if code.startswith('6'):
            return f"{code}.SH"
        elif code.startswith('0') or code.startswith('3'):
            return f"{code}.SZ"
        elif code.startswith('4') or code.startswith('8'):
            return f"{code}.BJ"
    elif market == 'hk':
        return f"{code}.HK"
    
    return code

def create_stock_dir(base_dir: Path, code: str, market: str) -> Path:
    """
    创建股票目录
    
    Args:
        base_dir: 基础目录
        code: 股票代码
        market: 市场
    
    Returns:
        Path: 股票目录
    """
    symbol = format_stock_code(code, market)
    stock_dir = base_dir / symbol.replace('.', '_')
    stock_dir.mkdir(parents=True, exist_ok=True)
    return stock_dir
