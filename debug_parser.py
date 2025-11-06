#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试解析器结果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def debug_parser():
    """调试解析器结果"""
    print("调试解析器结果")
    print("=" * 60)
    
    # 加载SGF文件
    file_path = "../001 争先.sgf"
    parser = SGFParser()
    
    if parser.parse_file(file_path):
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        if sequences:
            main_seq = sequences[0]
            if main_seq['nodes']:
                first_node = main_seq['nodes'][0]
                ab_prop = first_node.get_property('AB')
                aw_prop = first_node.get_property('AW')
                
                print(f"第一个节点的AB属性: {ab_prop}")
                print(f"第一个节点的AW属性: {aw_prop}")
                
                # 检查属性字典中的所有内容
                print(f"\n第一个节点的所有属性:")
                for key, value in first_node.properties.items():
                    print(f"  {key}: {value} (长度: {len(value)})")
                
                # 解析初始棋子坐标
                initial_black = []
                initial_white = []
                
                if ab_prop:
                    for i in range(0, len(ab_prop), 2):
                        if i+1 < len(ab_prop):
                            x = ord(ab_prop[i]) - ord('a')
                            y = ord(ab_prop[i+1]) - ord('a')
                            initial_black.append((x, y))
                
                if aw_prop:
                    for i in range(0, len(aw_prop), 2):
                        if i+1 < len(aw_prop):
                            x = ord(aw_prop[i]) - ord('a')
                            y = ord(aw_prop[i+1]) - ord('a')
                            initial_white.append((x, y))
                
                print(f"\n解析的初始棋子:")
                print(f"黑棋: {len(initial_black)} 个")
                print(f"白棋: {len(initial_white)} 个")
                
                # 转换为棋盘坐标
                def to_board_coords(coords):
                    return [(x+1, y+1) for x, y in coords]
                
                print(f"黑棋坐标: {to_board_coords(initial_black)}")
                print(f"白棋坐标: {to_board_coords(initial_white)}")
                
                # 检查原始内容
                print("\n检查原始内容:")
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # 查找所有AB和AW
                import re
                
                # 方法1: 查找所有AB[xx]和AW[xx]
                ab_singles = re.findall(r'AB\[([a-z]{2})\]', content)
                aw_singles = re.findall(r'AW\[([a-z]{2})\]', content)
                
                print(f"\n方法1 - 单个匹配:")
                print(f"黑棋: {len(ab_singles)} 个 - {ab_singles}")
                print(f"白棋: {len(aw_singles)} 个 - {aw_singles}")
                
                # 方法2: 查找连续的AB[xx][yy]...模式
                ab_continuous = re.findall(r'AB((?:\[([a-z]{2})\])+)', content)
                aw_continuous = re.findall(r'AW((?:\[([a-z]{2})\])+)', content)
                
                print(f"\n方法2 - 连续匹配:")
                print(f"黑棋连续模式: {len(ab_continuous)} 个匹配")
                print(f"白棋连续模式: {len(aw_continuous)} 个匹配")
                
                # 提取连续模式中的所有坐标
                all_ab_coords = []
                for match in ab_continuous:
                    full_match = match[0]
                    coords = re.findall(r'\[([a-z]{2})\]', full_match)
                    all_ab_coords.extend(coords)
                
                all_aw_coords = []
                for match in aw_continuous:
                    full_match = match[0]
                    coords = re.findall(r'\[([a-z]{2})\]', full_match)
                    all_aw_coords.extend(coords)
                
                print(f"连续模式提取的AB坐标: {len(all_ab_coords)} 个")
                print(f"连续模式提取的AW坐标: {len(all_aw_coords)} 个")
                
                # 对比结果
                print(f"\n结果对比:")
                print(f"解析器 - 黑棋: {len(initial_black)}, 白棋: {len(initial_white)}")
                print(f"方法1 - 黑棋: {len(ab_singles)}, 白棋: {len(aw_singles)}")
                print(f"方法2 - 黑棋: {len(all_ab_coords)}, 白棋: {len(all_aw_coords)}")
                
                # 检查是否有差异
                parser_black_set = set([f"{chr(x+ord('a'))}{chr(y+ord('a'))}" for x, y in initial_black])
                parser_white_set = set([f"{chr(x+ord('a'))}{chr(y+ord('a'))}" for x, y in initial_white])
                
                method2_black_set = set(all_ab_coords)
                method2_white_set = set(all_aw_coords)
                
                print(f"\n差异分析:")
                print(f"黑棋 - 解析器有但方法2没有: {parser_black_set - method2_black_set}")
                print(f"黑棋 - 方法2有但解析器没有: {method2_black_set - parser_black_set}")
                print(f"白棋 - 解析器有但方法2没有: {parser_white_set - method2_white_set}")
                print(f"白棋 - 方法2有但解析器没有: {method2_white_set - parser_white_set}")

if __name__ == "__main__":
    debug_parser()