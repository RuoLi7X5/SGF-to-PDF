#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
功能演示脚本 - 展示初始状态显示功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def demo_initial_state():
    """演示初始状态功能"""
    print("=" * 60)
    print("围棋SGF查看器 - 初始状态显示功能演示")
    print("=" * 60)
    
    # 加载一个实际的SGF文件
    sgf_file = "../001 争先.sgf"
    parser = SGFParser()
    
    if parser.parse_file(sgf_file):
        print(f"✓ 成功加载文件: {sgf_file}")
        
        # 获取游戏树
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"\n找到 {len(sequences)} 个序列")
        
        # 分析每个序列的初始状态
        for i, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else f"变化{i}"
            print(f"\n{seq_type}:")
            
            # 获取初始棋子
            if seq_info['nodes']:
                first_node = seq_info['nodes'][0]
                ab_prop = first_node.get_property('AB')
                aw_prop = first_node.get_property('AW')
                
                # 计算初始棋子数量
                initial_black = len(ab_prop) // 2 if ab_prop else 0
                initial_white = len(aw_prop) // 2 if aw_prop else 0
                
                print(f"  初始棋子: 黑棋 {initial_black} 个, 白棋 {initial_white} 个")
                
                # 显示初始棋子位置
                if ab_prop:
                    black_positions = []
                    for j in range(0, len(ab_prop), 2):
                        if j+1 < len(ab_prop):
                            x = ord(ab_prop[j]) - ord('a') + 1
                            y = ord(ab_prop[j+1]) - ord('a') + 1
                            black_positions.append(f"({x},{y})")
                    print(f"  黑棋位置: {', '.join(black_positions)}")
                
                if aw_prop:
                    white_positions = []
                    for j in range(0, len(aw_prop), 2):
                        if j+1 < len(aw_prop):
                            x = ord(aw_prop[j]) - ord('a') + 1
                            y = ord(aw_prop[j+1]) - ord('a') + 1
                            white_positions.append(f"({x},{y})")
                    print(f"  白棋位置: {', '.join(white_positions)}")
                
                # 显示落子序列
                moves = []
                move_num = 1
                for node in seq_info['nodes']:
                    for prop, value in node.properties.items():
                        if prop == 'B':
                            x = ord(value[0]) - ord('a') + 1
                            y = ord(value[1]) - ord('a') + 1
                            moves.append(f"{move_num}. 黑({x},{y})")
                            move_num += 1
                        elif prop == 'W':
                            x = ord(value[0]) - ord('a') + 1
                            y = ord(value[1]) - ord('a') + 1
                            moves.append(f"{move_num}. 白({x},{y})")
                            move_num += 1
                
                if moves:
                    print(f"  落子序列: {' → '.join(moves[:3])}{'...' if len(moves) > 3 else ''}")
        
        # 测试PDF导出
        print("\n测试PDF导出功能...")
        pdf_exporter = SGFToPDF()
        output_path = "demo_initial_state.pdf"
        
        if pdf_exporter.export_sgf_to_pdf(parser, output_path):
            print(f"✓ PDF导出成功: {output_path}")
            file_size = os.path.getsize(output_path)
            print(f"  文件大小: {file_size} 字节")
        else:
            print("✗ PDF导出失败")
    
    else:
        print(f"✗ 无法加载文件: {sgf_file}")
    
    print("\n" + "=" * 60)
    print("功能特点:")
    print("1. 加载SGF文件后，程序首先显示初始盘面状态")
    print("2. 初始棋子显示在棋盘上，但不显示手数")
    print("3. 使用鼠标滚轮或前进/后退按钮逐步查看落子过程")
    print("4. 落子列表中的'0. 初始状态'表示初始盘面")
    print("5. 注释区域显示初始棋子的统计信息")
    print("6. PDF导出包含所有变化分支的棋盘图形")
    print("=" * 60)

if __name__ == "__main__":
    demo_initial_state()