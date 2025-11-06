#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PDF导出功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def test_pdf_export():
    """测试PDF导出功能"""
    print("测试PDF导出功能")
    print("=" * 60)
    
    # 加载SGF文件
    file_path = "../001 争先.sgf"
    parser = SGFParser()
    
    if parser.parse_file(file_path):
        print("✓ 成功加载SGF文件")
        
        # 检查解析结果中的中文内容
        tree = parser.get_game_tree()
        print(f"全局属性: {tree.properties}")
        
        # 尝试导出PDF
        pdf_exporter = SGFToPDF()
        output_path = "test_enhanced_pdf.pdf"
        
        if pdf_exporter.export_sgf_to_pdf(parser, output_path):
            print(f"✓ PDF导出成功: {output_path}")
            
            # 检查文件大小
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"文件大小: {file_size} 字节")
        else:
            print("✗ PDF导出失败")
    else:
        print("✗ 无法解析SGF文件")

if __name__ == "__main__":
    test_pdf_export()