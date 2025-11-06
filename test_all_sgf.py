#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试所有SGF文件的初始棋子解析
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_all_sgf_files():
    """测试所有SGF文件的初始棋子解析"""
    print("=" * 60)
    print("测试所有SGF文件的初始棋子解析")
    print("=" * 60)
    
    # 查找SGF文件
    sgf_dir = ".."
    sgf_files = [f for f in os.listdir(sgf_dir) if f.endswith('.sgf')]
    
    if not sgf_files:
        print("未找到SGF文件")
        return
    
    print(f"找到 {len(sgf_files)} 个SGF文件\n")
    
    # 测试每个文件
    for i, filename in enumerate(sgf_files):
        print(f"{i+1}. {filename}")
        print("-" * 40)
        
        test_file = os.path.join(sgf_dir, filename)
        parser = SGFParser()
        
        if parser.parse_file(test_file):
            # 获取游戏树
            tree = parser.get_game_tree()
            sequences = tree.get_all_sequences()
            
            # 检查主序列的初始状态
            if sequences:
                main_seq = sequences[0]
                if main_seq['nodes']:
                    first_node = main_seq['nodes'][0]
                    ab_prop = first_node.get_property('AB')
                    aw_prop = first_node.get_property('AW')
                    
                    # 计算初始棋子数量
                    initial_black = len(ab_prop) // 2 if ab_prop else 0
                    initial_white = len(aw_prop) // 2 if aw_prop else 0
                    
                    print(f"  初始棋子: 黑棋 {initial_black} 个, 白棋 {initial_white} 个")
                    
                    # 检查是否有落子
                    moves = 0
                    for node in main_seq['nodes']:
                        for prop in node.properties:
                            if prop in ['B', 'W']:
                                moves += 1
                    print(f"  落子数: {moves} 手")
                    
                    # 检查变化分支
                    variations = len(sequences) - 1
                    if variations > 0:
                        print(f"  变化分支: {variations} 个")
                    
                    # 验证初始棋子数量是否合理
                    if initial_black + initial_white > 0:
                        print(f"  ✓ 解析成功")
                    else:
                        print(f"  ✗ 无初始棋子")
        else:
            print(f"  ✗ 解析失败")
        
        print()
    
    print("=" * 60)
    print("测试完成")

if __name__ == "__main__":
    test_all_sgf_files()