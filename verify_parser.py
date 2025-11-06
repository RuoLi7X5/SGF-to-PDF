#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证解析器准确性
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def verify_parser_accuracy():
    """验证解析器准确性"""
    print("验证解析器准确性")
    print("=" * 60)
    
    # 测试几个关键文件
    test_files = [
        "001 争先.sgf",
        "002 半只眼.sgf", 
        "003 点方.sgf"
    ]
    
    expected_results = {
        "001 争先.sgf": (18, 16),  # 黑棋18个，白棋16个
        "002 半只眼.sgf": (9, 8),   # 黑棋9个，白棋8个
        "003 点方.sgf": (14, 3)    # 黑棋14个，白棋3个
    }
    
    all_correct = True
    
    for filename in test_files:
        file_path = os.path.join("..", filename)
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
                    
                    # 计算初始棋子数量
                    initial_black = len(ab_prop) // 2 if ab_prop else 0
                    initial_white = len(aw_prop) // 2 if aw_prop else 0
                    
                    expected_black, expected_white = expected_results[filename]
                    
                    print(f"{filename}:")
                    print(f"  解析结果: 黑棋 {initial_black} 个, 白棋 {initial_white} 个")
                    print(f"  预期结果: 黑棋 {expected_black} 个, 白棋 {expected_white} 个")
                    
                    if initial_black == expected_black and initial_white == expected_white:
                        print("  ✓ 解析正确")
                    else:
                        print("  ✗ 解析错误")
                        all_correct = False
                    print()
        else:
            print(f"✗ 无法解析 {filename}")
            all_correct = False
    
    if all_correct:
        print("✓ 所有文件解析正确！")
    else:
        print("✗ 存在解析错误")
    
    return all_correct

if __name__ == "__main__":
    verify_parser_accuracy()