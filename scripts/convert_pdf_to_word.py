#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PDF 转 Markdown/Word 测试脚本

使用方法:
    python scripts/convert_pdf_to_word.py [PDF 文件路径] [--format md|docx|both]
    
示例:
    python scripts/convert_pdf_to_word.py  # 使用默认测试文件，转换两种格式
    python scripts/convert_pdf_to_word.py Financial_Report/25Q1_CN_Announcement.pdf --format md
    python scripts/convert_pdf_to_word.py Financial_Report/25Q2 AC_CHN.pdf --format docx
"""
import sys
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pdf_to_markdown import convert_pdf_to_markdown, convert_pdf_to_word


def print_progress(progress: float, message: str):
    """进度显示回调"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] [{progress:5.1f}%] {message}")


def main():
    parser = argparse.ArgumentParser(description='PDF 转 Markdown/Word 工具')
    parser.add_argument('pdf_file', nargs='?', default='Financial_Report/25Q3 CN AC.pdf',
                       help='PDF 文件路径 (默认：Financial_Report/25Q3 CN AC.pdf)')
    parser.add_argument('--format', '-f', choices=['md', 'docx', 'both'], default='both',
                       help='输出格式：md=Markdown, docx=Word, both=两种格式 (默认：both)')
    parser.add_argument('--output', '-o', help='输出文件路径 (可选)')
    
    args = parser.parse_args()
    
    pdf_path = Path(args.pdf_file)
    
    if not pdf_path.exists():
        print(f"错误：文件不存在：{pdf_path}")
        print(f"\n当前可用的测试文件:")
        for f in Path("Financial_Report").glob("*.pdf"):
            print(f"  - {f}")
        sys.exit(1)
    
    print("=" * 60)
    print(f"PDF 转 Markdown/Word 工具")
    print("=" * 60)
    print(f"\n源文件：{pdf_path}")
    print(f"输出格式：{args.format.upper()}")
    print()
    
    results = {}
    
    # Markdown 转换
    if args.format in ['md', 'both']:
        print("-" * 60)
        print("【1】转换为 Markdown 格式")
        print("-" * 60)
        try:
            output_path = args.output if args.output else None
            md_result = convert_pdf_to_markdown(str(pdf_path), output_path=output_path, 
                                               progress_callback=print_progress)
            output_file = output_path or str(pdf_path.with_suffix('.md'))
            results['markdown'] = output_file
            print(f"\n✓ Markdown 转换完成！")
            print(f"  输出文件：{output_file}")
        except Exception as e:
            print(f"\n✗ Markdown 转换失败：{e}")
            results['markdown'] = f"失败：{e}"
        print()
    
    # Word 转换
    if args.format in ['docx', 'both']:
        print("-" * 60)
        print("【2】转换为 Word 格式")
        print("-" * 60)
        try:
            output_path = args.output.replace('.md', '.docx') if args.output else None
            word_result = convert_pdf_to_word(str(pdf_path), output_path=output_path,
                                             progress_callback=print_progress)
            results['word'] = word_result
            print(f"\n✓ Word 转换完成！")
            print(f"  输出文件：{word_result}")
        except Exception as e:
            print(f"\n✗ Word 转换失败：{e}")
            results['word'] = f"失败：{e}"
        print()
    
    # 输出总结
    print("=" * 60)
    print("转换结果总结")
    print("=" * 60)
    for fmt, result in results.items():
        if isinstance(result, str) and not result.startswith("失败"):
            status = "✓" if Path(result).exists() else "✗"
        else:
            status = "✗"
        print(f"  {fmt.upper()}: {result}")
    
    print()
    print("完成！")


if __name__ == "__main__":
    main()