#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试分支解析功能
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_branch_parsing():
    """测试分支解析功能"""
    # 创建解析器
    parser = SGFParser()
    
    # 解析测试文件
    print("解析测试SGF文件...")
    if parser.parse_file("test.sgf"):
        # 获取游戏树
        tree = parser.get_game_tree()
        
        # 获取所有序列
        all_sequences = tree.get_all_sequences()
        
        print(f"\n找到 {len(all_sequences)} 个序列:")
        
        for i, seq_info in enumerate(all_sequences):
            seq_type = "主序列" if seq_info['is_main'] else f"变化{i}"
            print(f"\n{seq_type}:")
            
            for j, node in enumerate(seq_info['nodes']):
                # 检查落子
                for prop, value in node.properties.items():
                    if prop in ['B', 'W']:
                        color = "黑" if prop == 'B' else "白"
                        coord = f"({ord(value[0]) - ord('a') + 1},{ord(value[1]) - ord('a') + 1})"
                        comment = node.get_property('C')
                        comment_text = f" - {comment}" if comment else ""
                        print(f"  {j+1}. {color}{coord}{comment_text}")
                        break
    
    else:
        print("解析失败")

if __name__ == "__main__":
    test_branch_parsing()