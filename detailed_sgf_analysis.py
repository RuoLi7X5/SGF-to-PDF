#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
更准确的SGF分析工具
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def detailed_sgf_analysis(file_path):
    """详细分析SGF文件"""
    print(f"\n详细分析: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 查找所有AB和AW及其后面的所有方括号
    # 使用更准确的方法：找到AB或AW，然后收集后面所有的[xx]直到遇到其他大写字母
    
    # 分析AB
    ab_positions = []
    i = 0
    while i < len(content):
        if i + 1 < len(content) and content[i:i+2] == 'AB':
            # 找到AB，收集后面的所有[xx]
            i += 2
            coords = []
            while i < len(content) and content[i] == '[':
                i += 1  # 跳过 '['
                coord = ''
                while i < len(content) and content[i] != ']':
                    coord += content[i]
                    i += 1
                i += 1  # 跳过 ']'
                if len(coord) == 2:  # 确保是有效坐标
                    coords.append(coord)
            ab_positions.extend(coords)
        else:
            i += 1
    
    # 分析AW
    aw_positions = []
    i = 0
    while i < len(content):
        if i + 1 < len(content) and content[i:i+2] == 'AW':
            # 找到AW，收集后面的所有[xx]
            i += 2
            coords = []
            while i < len(content) and content[i] == '[':
                i += 1  # 跳过 '['
                coord = ''
                while i < len(content) and content[i] != ']':
                    coord += content[i]
                    i += 1
                i += 1  # 跳过 ']'
                if len(coord) == 2:  # 确保是有效坐标
                    coords.append(coord)
            aw_positions.extend(coords)
        else:
            i += 1
    
    print(f"黑棋坐标 ({len(ab_positions)}个): {ab_positions}")
    print(f"白棋坐标 ({len(aw_positions)}个): {aw_positions}")
    
    # 转换为棋盘坐标
    def to_board_coords(sgf_coords):
        board_coords = []
        for coord in sgf_coords:
            x = ord(coord[0]) - ord('a') + 1
            y = ord(coord[1]) - ord('a') + 1
            board_coords.append(f"({x},{y})")
        return board_coords
    
    print(f"黑棋棋盘坐标: {to_board_coords(ab_positions)}")
    print(f"白棋棋盘坐标: {to_board_coords(aw_positions)}")
    
    return len(ab_positions), len(aw_positions)

def main():
    """主函数"""
    sgf_dir = ".."
    sgf_files = [f for f in os.listdir(sgf_dir) if f.endswith('.sgf')]
    
    print("更准确的SGF分析")
    print("=" * 60)
    
    total_black = 0
    total_white = 0
    
    for filename in sgf_files[:3]:  # 只分析前3个文件
        file_path = os.path.join(sgf_dir, filename)
        black_count, white_count = detailed_sgf_analysis(file_path)
        total_black += black_count
        total_white += white_count
    
    print("\n" + "=" * 60)
    print(f"前3个文件总计: 黑棋 {total_black} 个, 白棋 {total_white} 个")

if __name__ == "__main__":
    main()