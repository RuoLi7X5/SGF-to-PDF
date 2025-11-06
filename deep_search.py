#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度搜索SGF文件中的所有棋子
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def deep_search_all_pieces(file_path):
    """深度搜索SGF文件中的所有棋子"""
    print(f"深度搜索: {os.path.basename(file_path)}")
    print("=" * 60)
    
    # 读取原始内容
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 使用我们的解析器解析
    parser = SGFParser()
    if parser.parse_file(file_path):
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"找到 {len(sequences)} 个序列")
        
        # 分析每个序列的所有节点
        all_black_coords = set()
        all_white_coords = set()
        
        for seq_idx, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else f"变化{seq_idx}"
            print(f"\n{seq_type}: {len(seq_info['nodes'])} 个节点")
            
            # 检查每个节点
            for node_idx, node in enumerate(seq_info['nodes']):
                print(f"  节点 {node_idx + 1}:")
                
                # 检查AB和AW属性
                ab_prop = node.get_property('AB')
                aw_prop = node.get_property('AW')
                
                if ab_prop:
                    coords = []
                    for i in range(0, len(ab_prop), 2):
                        if i+1 < len(ab_prop):
                            coord = ab_prop[i:i+2]
                            coords.append(coord)
                            all_black_coords.add(coord)
                    print(f"    AB: {coords}")
                
                if aw_prop:
                    coords = []
                    for i in range(0, len(aw_prop), 2):
                        if i+1 < len(aw_prop):
                            coord = aw_prop[i:i+2]
                            coords.append(coord)
                            all_white_coords.add(coord)
                    print(f"    AW: {coords}")
                
                # 检查其他属性
                for prop, value in node.properties.items():
                    if prop not in ['AB', 'AW', 'C', 'N', 'LB', 'TR', 'CR', 'SQ', 'MA', 'SL', 'DD']:
                        print(f"    {prop}: {value}")
        
        print(f"\n汇总结果:")
        print(f"黑棋: {len(all_black_coords)} 个 - {sorted(all_black_coords)}")
        print(f"白棋: {len(all_white_coords)} 个 - {sorted(all_white_coords)}")
        
        # 转换为棋盘坐标
        def to_board_coords(coords):
            return [(ord(coord[0]) - ord('a') + 1, ord(coord[1]) - ord('a') + 1) for coord in sorted(coords)]
        
        print(f"\n棋盘坐标:")
        print(f"黑棋: {to_board_coords(all_black_coords)}")
        print(f"白棋: {to_board_coords(all_white_coords)}")
        
        return list(all_black_coords), list(all_white_coords)
    
    return [], []

def check_global_properties(file_path):
    """检查全局属性中的棋子"""
    print("\n检查全局属性中的棋子:")
    print("-" * 40)
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 查找第一个分号前的内容（全局属性）
    first_semicolon = content.find(';')
    if first_semicolon != -1:
        global_content = content[:first_semicolon]
        
        # 查找全局属性中的AB和AW
        ab_matches = re.findall(r'AB\[([a-z]{2})\]', global_content)
        aw_matches = re.findall(r'AW\[([a-z]{2})\]', global_content)
        
        print(f"全局属性中的AB: {ab_matches}")
        print(f"全局属性中的AW: {aw_matches}")
        
        # 查找连续的AB和AW
        ab_continuous = re.findall(r'AB((?:\[([a-z]{2})\])+)', global_content)
        aw_continuous = re.findall(r'AW((?:\[([a-z]{2})\])+)', global_content)
        
        all_ab = []
        for match in ab_continuous:
            coords = re.findall(r'\[([a-z]{2})\]', match[0])
            all_ab.extend(coords)
        
        all_aw = []
        for match in aw_continuous:
            coords = re.findall(r'\[([a-z]{2})\]', match[0])
            all_aw.extend(coords)
        
        print(f"连续AB: {all_ab}")
        print(f"连续AW: {all_aw}")
        
        return all_ab, all_aw
    
    return [], []

def main():
    """主函数"""
    file_path = "../001 争先.sgf"
    
    # 检查全局属性
    global_black, global_white = check_global_properties(file_path)
    
    # 深度搜索所有节点
    all_black, all_white = deep_search_all_pieces(file_path)
    
    # 合并结果
    total_black = set(global_black + all_black)
    total_white = set(global_white + all_white)
    
    print(f"\n最终合并结果:")
    print(f"黑棋: {len(total_black)} 个 - {sorted(total_black)}")
    print(f"白棋: {len(total_white)} 个 - {sorted(total_white)}")
    
    # 检查是否达到预期数量
    expected_black = 22
    expected_white = 20
    
    if len(total_black) == expected_black and len(total_white) == expected_white:
        print(f"✓ 达到预期数量: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
    else:
        print(f"✗ 未达到预期数量")
        print(f"  预期: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
        print(f"  实际: 黑棋 {len(total_black)} 个, 白棋 {len(total_white)} 个")
        print(f"  差异: 黑棋 {expected_black - len(total_black)} 个, 白棋 {expected_white - len(total_white)} 个")

if __name__ == "__main__":
    main()