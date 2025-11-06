#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import traceback

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_sgf_loading():
    """测试SGF文件加载"""
    print("开始测试SGF文件加载...")
    
    # 初始化解析器
    parser = SGFParser()
    
    # 测试文件
    sgf_file = "../001 争先.sgf"
    print(f"尝试加载文件: {sgf_file}")
    
    # 检查文件是否存在
    if not os.path.exists(sgf_file):
        print(f"错误: 文件不存在 - {sgf_file}")
        return False
    
    # 尝试解析
    try:
        print("开始解析SGF文件...")
        result = parser.parse_file(sgf_file)
        print(f"解析结果: {result}")
        
        if result:
            print("解析成功!")
            tree = parser.get_game_tree()
            print(f"游戏树: {tree}")
            
            # 检查属性
            print(f"全局属性: {tree.properties}")
            
            # 检查序列
            sequences = tree.get_all_sequences()
            print(f"找到 {len(sequences)} 个序列")
            
            return True
        else:
            print("解析失败!")
            return False
            
    except Exception as e:
        print(f"解析过程中出现异常:")
        print(f"异常类型: {type(e).__name__}")
        print(f"异常信息: {str(e)}")
        print("详细错误信息:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_sgf_loading()