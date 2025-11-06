#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试我们的解析器
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_our_parser():
    """测试我们的解析器"""
    print("测试我们的解析器")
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
                
                print(f"解析器提取的AB属性: {ab_prop}")
                print(f"解析器提取的AW属性: {aw_prop}")
                
                if ab_prop:
                    print(f"AB属性长度: {len(ab_prop)}")
                    # 分解为坐标
                    coords = []
                    for i in range(0, len(ab_prop), 2):
                        if i+1 < len(ab_prop):
                            coord = ab_prop[i:i+2]
                            coords.append(coord)
                    print(f"分解后的坐标: {coords}")
                    print(f"坐标数量: {len(coords)}")
                
                if aw_prop:
                    print(f"AW属性长度: {len(aw_prop)}")
                    # 分解为坐标
                    coords = []
                    for i in range(0, len(aw_prop), 2):
                        if i+1 < len(aw_prop):
                            coord = aw_prop[i:i+2]
                            coords.append(coord)
                    print(f"分解后的坐标: {coords}")
                    print(f"坐标数量: {len(coords)}")
                
                # 检查原始内容
                print("\n检查原始内容:")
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
                    print(first_node_content[:200] + "..." if len(first_node_content) > 200 else first_node_content)
                    
                    # 检查第一个节点中的AB和AW
                    import re
                    ab_in_node = re.findall(r'AB\[([a-z]{2})\]', first_node_content)
                    aw_in_node = re.findall(r'AW\[([a-z]{2})\]', first_node_content)
                    
                    print(f"\n第一个节点中的AB: {ab_in_node}")
                    print(f"第一个节点中的AW: {aw_in_node}")
                    
                    # 查找连续的AB[xx][yy]模式
                    ab_continuous = re.findall(r'AB((?:\[([a-z]{2})\])+)', first_node_content)
                    aw_continuous = re.findall(r'AW((?:\[([a-z]{2})\])+)', first_node_content)
                    
                    print(f"\n连续AB模式: {ab_continuous}")
                    print(f"\n连续AW模式: {aw_continuous}")
                    
                    # 提取连续模式中的所有坐标
                    all_ab_coords = []
                    for match in ab_continuous:
                        # match是一个元组，第一个元素是整个匹配
                        full_match = match[0]
                        coords = re.findall(r'\[([a-z]{2})\]', full_match)
                        all_ab_coords.extend(coords)
                    
                    all_aw_coords = []
                    for match in aw_continuous:
                        # match是一个元组，第一个元素是整个匹配
                        full_match = match[0]
                        coords = re.findall(r'\[([a-z]{2})\]', full_match)
                        all_aw_coords.extend(coords)
                    
                    print(f"\n连续模式提取的AB坐标: {all_ab_coords}")
                    print(f"\n连续模式提取的AW坐标: {all_aw_coords}")
    
    # 测试解析器的内部方法
    print("\n测试解析器的内部方法:")
    
    # 创建一个测试节点
    class TestNode:
        def __init__(self):
            self.properties = {}
    
    test_node = TestNode()
    
    # 测试内容
    test_content = "AB[qr][rq][pq][pp][nl][pn][on][om][pj][po][rj][ph][ok][qp][ml][ll][kl][dp][fq][fp][co]AW[nk][ol][pl][pm][qn][nj][lm][mm][nm][lo][mp][oq][or][qo][gq][ho][rp][so][hq][rl]"
    
    # 直接调用解析方法
    parser._extract_properties(test_content, test_node.properties)
    
    print(f"测试解析结果:")
    print(f"AB: {test_node.properties.get('AB', 'None')}")
    print(f"AW: {test_node.properties.get('AW', 'None')}")
    
    ab_prop = test_node.properties.get('AB', '')
    aw_prop = test_node.properties.get('AW', '')
    
    print(f"AB长度: {len(ab_prop)}")
    print(f"AW长度: {len(aw_prop)}")
    
    # 分解为坐标
    ab_coords = []
    for i in range(0, len(ab_prop), 2):
        if i+1 < len(ab_prop):
            coord = ab_prop[i:i+2]
            ab_coords.append(coord)
    
    aw_coords = []
    for i in range(0, len(aw_prop), 2):
        if i+1 < len(aw_prop):
            coord = aw_prop[i:i+2]
            aw_coords.append(coord)
    
    print(f"AB坐标: {ab_coords}")
    print(f"AW坐标: {aw_coords}")

if __name__ == "__main__":
    test_our_parser()