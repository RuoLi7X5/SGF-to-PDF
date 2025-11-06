#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from sgf_parser_v2 import SGFParser

def debug_initial_stones():
    """调试初始棋子问题"""
    file_path = '../001 争先.sgf'
    
    parser = SGFParser()
    if parser.parse_file(file_path):
        tree = parser.get_game_tree()
        
        print("=== 根节点属性 ===")
        for key, value in tree.properties.items():
            print(f"{key}: {value}")
            if key in ['AB', 'AW']:
                print(f"  长度: {len(value)}")
                for i in range(0, len(value), 2):
                    if i+1 < len(value):
                        x = ord(value[i]) - ord('a')
                        y = ord(value[i+1]) - ord('a')
                        print(f"  位置: ({x},{y})")
        
        print("\n=== 所有序列 ===")
        sequences = tree.get_all_sequences()
        for i, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else "变体"
            print(f"\n序列 {i+1} ({seq_type}):")
            
            for j, node in enumerate(seq_info['nodes']):
                print(f"  节点 {j+1}:")
                for prop, value in node.properties.items():
                    if prop in ['AB', 'AW', 'B', 'W']:
                        print(f"    {prop}: {value}")
                        if prop in ['AB', 'AW']:
                            for k in range(0, len(value), 2):
                                if k+1 < len(value):
                                    x = ord(value[k]) - ord('a')
                                    y = ord(value[k+1]) - ord('a')
                                    print(f"      位置: ({x},{y})")
                        elif prop in ['B', 'W']:
                            x = ord(value[0]) - ord('a')
                            y = ord(value[1]) - ord('a')
                            print(f"      位置: ({x},{y})")

if __name__ == "__main__":
    debug_initial_stones()