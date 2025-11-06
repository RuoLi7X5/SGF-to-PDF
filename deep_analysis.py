#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度SGF分析工具 - 找出所有初始棋子
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def deep_sgf_analysis(file_path):
    """深度分析SGF文件，找出所有初始棋子"""
    print(f"深度分析: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 方法1: 手动解析所有AB和AW
    print("方法1: 手动解析所有AB和AW")
    black_coords = []
    white_coords = []
    
    i = 0
    while i < len(content):
        if i + 1 < len(content) and content[i:i+2] == 'AB':
            # 找到AB，收集后面的所有[xx]
            i += 2
            while i < len(content) and content[i] == '[':
                i += 1  # 跳过 '['
                coord = ''
                while i < len(content) and content[i] != ']':
                    coord += content[i]
                    i += 1
                i += 1  # 跳过 ']'
                if len(coord) == 2:  # 确保是有效坐标
                    black_coords.append(coord)
        elif i + 1 < len(content) and content[i:i+2] == 'AW':
            # 找到AW，收集后面的所有[xx]
            i += 2
            while i < len(content) and content[i] == '[':
                i += 1  # 跳过 '['
                coord = ''
                while i < len(content) and content[i] != ']':
                    coord += content[i]
                    i += 1
                i += 1  # 跳过 ']'
                if len(coord) == 2:  # 确保是有效坐标
                    white_coords.append(coord)
        else:
            i += 1
    
    print(f"黑棋: {len(black_coords)} 个 - {black_coords}")
    print(f"白棋: {len(white_coords)} 个 - {white_coords}")
    
    # 方法2: 使用正则表达式查找所有AB[xx]和AW[xx]
    print("\n方法2: 正则表达式查找所有AB[xx]和AW[xx]")
    ab_singles = re.findall(r'AB\[([a-z]{2})\]', content)
    aw_singles = re.findall(r'AW\[([a-z]{2})\]', content)
    
    print(f"黑棋: {len(ab_singles)} 个 - {ab_singles}")
    print(f"白棋: {len(aw_singles)} 个 - {aw_singles}")
    
    # 方法3: 查找连续的AB[xx][yy]...模式
    print("\n方法3: 查找连续的AB[xx][yy]...模式")
    ab_continuous = re.findall(r'AB(?:\[([a-z]{2})\])+', content)
    aw_continuous = re.findall(r'AW(?:\[([a-z]{2})\])+', content)
    
    print(f"黑棋连续模式匹配: {len(ab_continuous)} 个")
    print(f"白棋连续模式匹配: {len(aw_continuous)} 个")
    
    # 方法4: 逐行分析
    print("\n方法4: 逐行分析")
    lines = content.split('\n')
    line_black = []
    line_white = []
    
    for line_num, line in enumerate(lines):
        # 查找该行中的所有AB和AW
        ab_in_line = re.findall(r'AB\[([a-z]{2})\]', line)
        aw_in_line = re.findall(r'AW\[([a-z]{2})\]', line)
        
        if ab_in_line or aw_in_line:
            print(f"第{line_num+1}行: AB={ab_in_line}, AW={aw_in_line}")
            line_black.extend(ab_in_line)
            line_white.extend(aw_in_line)
    
    print(f"逐行分析黑棋: {len(line_black)} 个")
    print(f"逐行分析白棋: {len(line_white)} 个")
    
    # 对比结果
    print("\n结果对比:")
    print(f"方法1 - 黑棋: {len(black_coords)}, 白棋: {len(white_coords)}")
    print(f"方法2 - 黑棋: {len(ab_singles)}, 白棋: {len(aw_singles)}")
    print(f"方法4 - 黑棋: {len(line_black)}, 白棋: {len(line_white)}")
    
    # 检查是否有重复
    black_set = set(black_coords)
    white_set = set(white_coords)
    
    if len(black_set) != len(black_coords):
        print(f"\n⚠️ 黑棋有重复坐标: {len(black_coords) - len(black_set)} 个")
    
    if len(white_set) != len(white_coords):
        print(f"\n⚠️ 白棋有重复坐标: {len(white_coords) - len(white_set)} 个")
    
    return black_coords, white_coords

def main():
    """主函数"""
    file_path = "../001 争先.sgf"
    black_coords, white_coords = deep_sgf_analysis(file_path)
    
    print(f"\n最终结果:")
    print(f"黑棋坐标: {len(black_coords)} 个")
    print(f"白棋坐标: {len(white_coords)} 个")

if __name__ == "__main__":
    main()