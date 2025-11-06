#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动处理跨行AB和AW
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def manual_cross_line_parsing(file_path):
    """手动处理跨行AB和AW"""
    print(f"手动处理跨行AB和AW: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 查找第一个节点的内容
    first_semicolon = content.find(';')
    second_semicolon = content.find(';', first_semicolon + 1)
    
    if first_semicolon != -1:
        if second_semicolon != -1:
            first_node_content = content[first_semicolon+1:second_semicolon]
        else:
            # 查找第一个(作为结束
            first_paren = content.find('(', first_semicolon)
            if first_paren != -1:
                first_node_content = content[first_semicolon+1:first_paren]
            else:
                first_node_content = content[first_semicolon+1:]
        
        print(f"第一个节点内容:")
        print(first_node_content[:300] + "..." if len(first_node_content) > 300 else first_node_content)
        
        # 手动处理跨行AB和AW
        # 查找AB开始位置
        ab_start = first_node_content.find('AB')
        if ab_start != -1:
            # 从AB开始，收集所有后续的[xx]直到遇到其他大写字母
            i = ab_start + 2  # 跳过'AB'
            ab_coords = []
            
            while i < len(first_node_content):
                if first_node_content[i] == '[':
                    # 找到坐标开始
                    i += 1
                    coord = ''
                    while i < len(first_node_content) and first_node_content[i] != ']':
                        coord += first_node_content[i]
                        i += 1
                    i += 1  # 跳过']'
                    
                    # 检查是否是有效的坐标
                    if len(coord) == 2 and 'a' <= coord[0] <= 's' and 'a' <= coord[1] <= 's':
                        ab_coords.append(coord)
                elif first_node_content[i].isupper():
                    # 遇到其他属性，停止
                    break
                else:
                    i += 1
            
            print(f"\n手动提取的AB坐标: {ab_coords}")
            print(f"AB坐标数量: {len(ab_coords)}")
        
        # 查找AW开始位置
        aw_start = first_node_content.find('AW')
        if aw_start != -1:
            # 从AW开始，收集所有后续的[xx]直到遇到其他大写字母
            i = aw_start + 2  # 跳过'AW'
            aw_coords = []
            
            while i < len(first_node_content):
                if first_node_content[i] == '[':
                    # 找到坐标开始
                    i += 1
                    coord = ''
                    while i < len(first_node_content) and first_node_content[i] != ']':
                        coord += first_node_content[i]
                        i += 1
                    i += 1  # 跳过']'
                    
                    # 检查是否是有效的坐标
                    if len(coord) == 2 and 'a' <= coord[0] <= 's' and 'a' <= coord[1] <= 's':
                        aw_coords.append(coord)
                elif first_node_content[i].isupper():
                    # 遇到其他属性，停止
                    break
                else:
                    i += 1
            
            print(f"\n手动提取的AW坐标: {aw_coords}")
            print(f"AW坐标数量: {len(aw_coords)}")
        
        # 转换为棋盘坐标
        def to_board_coords(coords):
            return [(ord(coord[0]) - ord('a') + 1, ord(coord[1]) - ord('a') + 1) for coord in coords]
        
        print(f"\n棋盘坐标:")
        if 'ab_coords' in locals():
            print(f"黑棋: {to_board_coords(ab_coords)}")
        if 'aw_coords' in locals():
            print(f"白棋: {to_board_coords(aw_coords)}")
        
        # 检查是否达到预期数量
        expected_black = 22
        expected_white = 20
        
        black_count = len(ab_coords) if 'ab_coords' in locals() else 0
        white_count = len(aw_coords) if 'aw_coords' in locals() else 0
        
        print(f"\n结果对比:")
        print(f"预期: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
        print(f"实际: 黑棋 {black_count} 个, 白棋 {white_count} 个")
        print(f"差异: 黑棋 {expected_black - black_count} 个, 白棋 {expected_white - white_count} 个")
        
        return ab_coords if 'ab_coords' in locals() else [], aw_coords if 'aw_coords' in locals() else []

def main():
    """主函数"""
    file_path = "../001 争先.sgf"
    black_coords, white_coords = manual_cross_line_parsing(file_path)

if __name__ == "__main__":
    main()