#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面SGF分析 - 找出所有初始棋子
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def comprehensive_sgf_analysis(file_path):
    """全面分析SGF文件，找出所有初始棋子"""
    print(f"全面分析: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 方法1: 查找所有AB和AW（包括分散的）
    print("方法1: 查找所有AB和AW（包括分散的）")
    
    # 使用更强大的正则表达式，查找跨行的AB和AW
    all_ab_coords = []
    all_aw_coords = []
    
    # 查找所有AB[xx]模式，不论是否连续
    ab_matches = re.finditer(r'AB\[([a-z]{2})\]', content)
    for match in ab_matches:
        coord = match.group(1)
        all_ab_coords.append(coord)
        print(f"  找到AB坐标: {coord} (位置: {match.start()})")
    
    # 查找所有AW[xx]模式，不论是否连续
    aw_matches = re.finditer(r'AW\[([a-z]{2})\]', content)
    for match in aw_matches:
        coord = match.group(1)
        all_aw_coords.append(coord)
        print(f"  找到AW坐标: {coord} (位置: {match.start()})")
    
    print(f"方法1结果: 黑棋 {len(all_ab_coords)} 个, 白棋 {len(all_aw_coords)} 个")
    
    # 方法2: 查找连续的AB[xx][yy]...模式
    print("\n方法2: 查找连续的AB[xx][yy]...模式")
    
    # 查找AB后跟多个[xx]的模式
    ab_continuous_matches = re.finditer(r'AB((?:\[([a-z]{2})\])+)', content)
    continuous_ab_coords = []
    
    for match in ab_continuous_matches:
        full_match = match.group(1)
        coords = re.findall(r'\[([a-z]{2})\]', full_match)
        continuous_ab_coords.extend(coords)
        print(f"  连续AB块: {coords} (位置: {match.start()})")
    
    aw_continuous_matches = re.finditer(r'AW((?:\[([a-z]{2})\])+)', content)
    continuous_aw_coords = []
    
    for match in aw_continuous_matches:
        full_match = match.group(1)
        coords = re.findall(r'\[([a-z]{2})\]', full_match)
        continuous_aw_coords.extend(coords)
        print(f"  连续AW块: {coords} (位置: {match.start()})")
    
    print(f"方法2结果: 黑棋 {len(continuous_ab_coords)} 个, 白棋 {len(continuous_aw_coords)} 个")
    
    # 方法3: 逐行分析
    print("\n方法3: 逐行分析")
    lines = content.split('\n')
    line_ab_coords = []
    line_aw_coords = []
    
    for line_num, line in enumerate(lines):
        # 查找该行中的所有AB和AW
        ab_in_line = re.findall(r'AB\[([a-z]{2})\]', line)
        aw_in_line = re.findall(r'AW\[([a-z]{2})\]', line)
        
        if ab_in_line or aw_in_line:
            print(f"第{line_num+1}行: AB={ab_in_line}, AW={aw_in_line}")
            line_ab_coords.extend(ab_in_line)
            line_aw_coords.extend(aw_in_line)
    
    print(f"方法3结果: 黑棋 {len(line_ab_coords)} 个, 白棋 {len(line_aw_coords)} 个")
    
    # 方法4: 检查是否有其他格式的初始棋子
    print("\n方法4: 检查是否有其他格式的初始棋子")
    
    # 检查是否有其他属性可能包含初始棋子
    other_props = re.findall(r'([A-Z]{1,3})\[([a-z]{2})\]', content)
    
    # 统计所有属性
    prop_stats = {}
    for prop, coord in other_props:
        if prop not in prop_stats:
            prop_stats[prop] = []
        prop_stats[prop].append(coord)
    
    for prop, coords in prop_stats.items():
        if prop not in ['AB', 'AW'] and len(coords) > 0:
            print(f"  属性 {prop}: {coords}")
    
    # 合并所有方法的结果
    all_black = set(all_ab_coords + continuous_ab_coords + line_ab_coords)
    all_white = set(all_aw_coords + continuous_aw_coords + line_aw_coords)
    
    print(f"\n合并结果:")
    print(f"黑棋: {len(all_black)} 个 - {sorted(all_black)}")
    print(f"白棋: {len(all_white)} 个 - {sorted(all_white)}")
    
    # 检查是否有重复
    print(f"\n重复检查:")
    print(f"黑棋重复: {len(all_ab_coords) + len(continuous_ab_coords) + len(line_ab_coords) - len(all_black)} 个")
    print(f"白棋重复: {len(all_aw_coords) + len(continuous_aw_coords) + len(line_aw_coords) - len(all_white)} 个")
    
    # 转换为棋盘坐标
    def to_board_coords(coords):
        return [(ord(coord[0]) - ord('a') + 1, ord(coord[1]) - ord('a') + 1) for coord in sorted(coords)]
    
    print(f"\n棋盘坐标:")
    print(f"黑棋: {to_board_coords(all_black)}")
    print(f"白棋: {to_board_coords(all_white)}")
    
    return list(all_black), list(all_white)

def main():
    """主函数"""
    file_path = "../001 争先.sgf"
    black_coords, white_coords = comprehensive_sgf_analysis(file_path)
    
    print(f"\n最终结果:")
    print(f"黑棋坐标: {len(black_coords)} 个")
    print(f"白棋坐标: {len(white_coords)} 个")
    
    # 检查是否达到预期数量
    expected_black = 22
    expected_white = 20
    
    if len(black_coords) == expected_black and len(white_coords) == expected_white:
        print(f"✓ 达到预期数量: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
    else:
        print(f"✗ 未达到预期数量")
        print(f"  预期: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
        print(f"  实际: 黑棋 {len(black_coords)} 个, 白棋 {len(white_coords)} 个")
        print(f"  差异: 黑棋 {expected_black - len(black_coords)} 个, 白棋 {expected_white - len(white_coords)} 个")

if __name__ == "__main__":
    main()