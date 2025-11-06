#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SGF文件深度分析工具
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def analyze_sgf_structure(file_path):
    """分析SGF文件的完整结构"""
    print(f"\n分析文件: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    print("原始内容（前500字符）:")
    print(content[:500])
    print("...")
    
    # 查找所有AB和AW属性
    ab_matches = re.findall(r'AB(\[[^\]]*\])+', content)
    aw_matches = re.findall(r'AW(\[[^\]]*\])+', content)
    
    print(f"\n找到的AB属性数量: {len(ab_matches)}")
    for i, match in enumerate(ab_matches):
        print(f"  AB{i+1}: {match}")
    
    print(f"\n找到的AW属性数量: {len(aw_matches)}")
    for i, match in enumerate(aw_matches):
        print(f"  AW{i+1}: {match}")
    
    # 提取所有坐标
    all_black_coords = []
    for match in ab_matches:
        coords = re.findall(r'\[([a-z]{2})\]', match)
        all_black_coords.extend(coords)
    
    all_white_coords = []
    for match in aw_matches:
        coords = re.findall(r'\[([a-z]{2})\]', match)
        all_white_coords.extend(coords)
    
    print(f"\n提取的黑棋坐标: {len(all_black_coords)}个")
    print(f"  {all_black_coords}")
    
    print(f"\n提取的白棋坐标: {len(all_white_coords)}个")
    print(f"  {all_white_coords}")
    
    # 检查是否有重复坐标
    black_set = set(all_black_coords)
    white_set = set(all_white_coords)
    
    if len(black_set) != len(all_black_coords):
        print(f"\n⚠️ 黑棋坐标有重复: {len(all_black_coords) - len(black_set)}个")
    
    if len(white_set) != len(all_white_coords):
        print(f"\n⚠️ 白棋坐标有重复: {len(all_white_coords) - len(white_set)}个")
    
    # 检查黑白棋子重叠
    overlap = black_set & white_set
    if overlap:
        print(f"\n⚠️ 黑白棋子重叠位置: {overlap}")
    
    return len(all_black_coords), len(all_white_coords)

def analyze_all_files():
    """分析所有SGF文件"""
    sgf_dir = ".."
    sgf_files = [f for f in os.listdir(sgf_dir) if f.endswith('.sgf')]
    
    print("SGF文件深度分析")
    print("=" * 60)
    
    total_black = 0
    total_white = 0
    
    for filename in sgf_files:
        file_path = os.path.join(sgf_dir, filename)
        black_count, white_count = analyze_sgf_structure(file_path)
        total_black += black_count
        total_white += white_count
    
    print("\n" + "=" * 60)
    print("总计:")
    print(f"所有文件黑棋总数: {total_black}")
    print(f"所有文件白棋总数: {total_white}")

if __name__ == "__main__":
    analyze_all_files()