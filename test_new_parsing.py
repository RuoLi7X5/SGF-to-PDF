#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新的解析逻辑
"""

import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_new_parsing_logic():
    """测试新的解析逻辑"""
    print("测试新的解析逻辑")
    print("=" * 60)
    
    # 加载SGF文件
    file_path = "../001 争先.sgf"
    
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
        
        # 应用新的解析逻辑
        properties_dict = {}
        
        # 步骤1：基本解析
        i = 0
        while i < len(first_node_content):
            # 查找属性名（大写字母）
            if first_node_content[i].isupper():
                prop_name = ''
                while i < len(first_node_content) and first_node_content[i].isupper() and len(prop_name) < 3:
                    prop_name += first_node_content[i]
                    i += 1
                
                # 查找所有属性值
                values = []
                while i < len(first_node_content) and first_node_content[i] == '[':
                    i += 1  # 跳过 '['
                    value = ''
                    while i < len(first_node_content) and first_node_content[i] != ']':
                        value += first_node_content[i]
                        i += 1
                    i += 1  # 跳过 ']'
                    values.append(value)
                
                # 存储属性
                if values:
                    if prop_name in ['AB', 'AW']:
                        # 对于AB和AW，需要累积所有值，而不是覆盖
                        existing_values = properties_dict.get(prop_name, '')
                        properties_dict[prop_name] = existing_values + ''.join(values)
                    else:
                        # 其他属性只取第一个值
                        if prop_name not in properties_dict:
                            properties_dict[prop_name] = values[0]
            else:
                i += 1
        
        print(f"\n基本解析结果:")
        for key, value in properties_dict.items():
            if key in ['AB', 'AW']:
                coords = []
                for j in range(0, len(value), 2):
                    if j+1 < len(value):
                        coord = value[j:j+2]
                        coords.append(coord)
                print(f"  {key}: {len(coords)} 个 - {coords}")
        
        # 步骤2：特殊处理跨行AB和AW
        for prop_name in ['AB', 'AW']:
            # 查找prop_name在内容中的所有位置
            prop_positions = []
            start = 0
            while True:
                pos = first_node_content.find(prop_name, start)
                if pos == -1:
                    break
                prop_positions.append(pos)
                start = pos + 1
            
            # 对于每个prop_name位置，收集后续的所有[xx]直到遇到其他大写字母
            all_coords = []
            for pos in prop_positions:
                i = pos + len(prop_name)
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
                            all_coords.append(coord)
                    elif first_node_content[i].isupper() and first_node_content[i:i+2] != prop_name:
                        # 遇到其他属性，停止
                        break
                    else:
                        i += 1
            
            # 更新属性值
            if all_coords:
                existing_values = properties_dict.get(prop_name, '')
                for coord in all_coords:
                    if coord not in existing_values:
                        existing_values += coord
                
                properties_dict[prop_name] = existing_values
        
        print(f"\n特殊处理后结果:")
        for key, value in properties_dict.items():
            if key in ['AB', 'AW']:
                coords = []
                for j in range(0, len(value), 2):
                    if j+1 < len(value):
                        coord = value[j:j+2]
                        coords.append(coord)
                print(f"  {key}: {len(coords)} 个 - {coords}")
        
        # 检查是否达到预期
        ab_coords = []
        aw_coords = []
        
        ab_prop = properties_dict.get('AB', '')
        aw_prop = properties_dict.get('AW', '')
        
        for j in range(0, len(ab_prop), 2):
            if j+1 < len(ab_prop):
                coord = ab_prop[j:j+2]
                ab_coords.append(coord)
        
        for j in range(0, len(aw_prop), 2):
            if j+1 < len(aw_prop):
                coord = aw_prop[j:j+2]
                aw_coords.append(coord)
        
        print(f"\n最终结果:")
        print(f"黑棋: {len(ab_coords)} 个")
        print(f"白棋: {len(aw_coords)} 个")
        
        # 检查是否达到预期
        expected_black = 22
        expected_white = 20
        
        if len(ab_coords) == expected_black and len(aw_coords) == expected_white:
            print(f"✓ 达到预期数量!")
        else:
            print(f"✗ 未达到预期数量")
            print(f"  预期: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
            print(f"  实际: 黑棋 {len(ab_coords)} 个, 白棋 {len(aw_coords)} 个")

if __name__ == "__main__":
    test_new_parsing_logic()