#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试PDF导出问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def debug_sgf_parser():
    """调试SGF解析器"""
    print("调试SGF解析器")
    print("=" * 60)
    
    # 加载SGF文件
    file_path = "../001 争先.sgf"
    parser = SGFParser()
    
    if parser.parse_file(file_path):
        print("✓ 成功解析SGF文件")
        
        tree = parser.get_game_tree()
        print(f"全局属性: {tree.properties}")
        
        # 检查每个属性值是否有中文字符
        for key, value in tree.properties.items():
            print(f"属性 {key}:")
            print(f"  原始值: {repr(value)}")
            print(f"  长度: {len(value)}")
            
            # 检查是否有非ASCII字符
            has_non_ascii = any(ord(char) >= 128 for char in value)
            print(f"  包含非ASCII字符: {has_non_ascii}")
            
            if has_non_ascii:
                non_ascii_chars = [char for char in value if ord(char) >= 128]
                print(f"  非ASCII字符: {non_ascii_chars}")
        
        sequences = tree.get_all_sequences()
        print(f"序列数量: {len(sequences)}")
        
        for i, seq_info in enumerate(sequences):
            print(f"\n序列 {i+1}:")
            for j, node in enumerate(seq_info['nodes']):
                for prop, value in node.properties.items():
                    if prop == 'C':  # 注释
                        print(f"  节点 {j+1} 注释: {repr(value)}")
                        has_non_ascii = any(ord(char) >= 128 for char in value)
                        if has_non_ascii:
                            non_ascii_chars = [char for char in value if ord(char) >= 128]
                            print(f"    非ASCII字符: {non_ascii_chars}")
    else:
        print("✗ 无法解析SGF文件")

if __name__ == "__main__":
    debug_sgf_parser()