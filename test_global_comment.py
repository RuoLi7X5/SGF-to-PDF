#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_global_comment():
    """测试全局注释获取"""
    print("测试全局注释获取...")
    
    # 初始化解析器
    parser = SGFParser()
    
    # 解析SGF文件
    sgf_file = "../001 争先.sgf"
    parser.parse_file(sgf_file)
    
    # 获取游戏树
    tree = parser.get_game_tree()
    
    print(f"全局属性: {tree.properties}")
    print(f"全局注释: {tree.properties.get('C', '无')}")
    
    # 获取所有序列
    sequences = tree.get_all_sequences()
    print(f"序列数量: {len(sequences)}")
    
    # 检查第一个序列的第一个节点
    if sequences and sequences[0]['nodes']:
        first_node = sequences[0]['nodes'][0]
        print(f"第一个节点属性: {first_node.properties}")
        print(f"第一个节点注释: {first_node.properties.get('C', '无')}")

if __name__ == "__main__":
    test_global_comment()