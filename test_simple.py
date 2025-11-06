#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
简化的分支测试脚本
"""

import os
import sys

# 设置工作目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 导入解析器
from sgf_parser_v2 import SGFParser

def main():
    print("测试SGF分支解析...")
    
    # 创建解析器
    parser = SGFParser()
    
    # 解析测试文件
    if parser.parse_file("test.sgf"):
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"找到 {len(sequences)} 个序列")
        
        for i, seq in enumerate(sequences):
            seq_type = "主序列" if seq['is_main'] else f"变化{i}"
            print(f"\n{seq_type} ({len(seq['nodes'])} 个节点):")
            
            for j, node in enumerate(seq['nodes']):
                moves = []
                for prop, value in node.properties.items():
                    if prop in ['B', 'W']:
                        color = "黑" if prop == 'B' else "白"
                        coord = f"({ord(value[0]) - ord('a') + 1},{ord(value[1]) - ord('a') + 1})"
                        moves.append(f"{color}{coord}")
                        if 'C' in node.properties:
                            moves.append(f"注释: {node.properties['C']}")
                
                if moves:
                    print(f"  节点 {j+1}: {' '.join(moves)}")
    else:
        print("解析失败")

if __name__ == "__main__":
    main()