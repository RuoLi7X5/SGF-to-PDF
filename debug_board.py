#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from sgf_parser_v2 import SGFParser

def debug_board_state():
    """调试棋盘状态"""
    file_path = '../001 争先.sgf'
    
    parser = SGFParser()
    if parser.parse_file(file_path):
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print("=== 调试棋盘状态 ===")
        
        # 模拟load_sequence过程
        board_state = {}
        
        # 从序列的第一个节点获取初始棋子设置
        sequence = sequences[0]['nodes']  # 主序列
        print(f"\n主序列有 {len(sequence)} 个节点")
        
        if sequence:
            first_node = sequence[0]
            print(f"\n第一个节点属性:")
            for prop, value in first_node.properties.items():
                print(f"  {prop}: {value}")
                
                if prop == 'AB':  # 初始黑子
                    print(f"  处理AB属性，长度: {len(value)}")
                    for i in range(0, len(value), 2):
                        if i+1 < len(value):
                            x = ord(value[i]) - ord('a')
                            y = ord(value[i+1]) - ord('a')
                            board_state[(x, y)] = 'B'
                            print(f"    添加黑子到 ({x},{y})")
                        else:
                            print(f"    跳过不完整的坐标: {value[i:]}")
                            
                elif prop == 'AW':  # 初始白子
                    print(f"  处理AW属性，长度: {len(value)}")
                    for i in range(0, len(value), 2):
                        if i+1 < len(value):
                            x = ord(value[i]) - ord('a')
                            y = ord(value[i+1]) - ord('a')
                            board_state[(x, y)] = 'W'
                            print(f"    添加白子到 ({x},{y})")
                        else:
                            print(f"    跳过不完整的坐标: {value[i:]}")
        
        print(f"\n初始棋盘状态 ({len(board_state)} 个棋子):")
        for (x, y), color in board_state.items():
            print(f"  ({x},{y}): {color}")

if __name__ == "__main__":
    debug_board_state()