#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
SGF解析和PDF导出测试脚本
"""

import os
import sys

# 设置工作目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(current_dir)

# 导入解析器和PDF导出器
from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def test_sgf_parsing():
    """测试SGF解析功能"""
    print("=== 测试SGF解析功能 ===")
    
    # 创建解析器
    parser = SGFParser()
    
    # 测试文件列表
    test_files = [
        "test.sgf",
        os.path.join(parent_dir, "001 争先.sgf"),
        os.path.join(parent_dir, "002 半只眼.sgf")
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n测试文件: {os.path.basename(test_file)}")
            
            if parser.parse_file(test_file):
                tree = parser.get_game_tree()
                sequences = tree.get_all_sequences()
                
                print(f"✓ 解析成功")
                print(f"  - 找到 {len(sequences)} 个序列")
                
                # 统计信息
                main_moves = 0
                total_moves = 0
                
                for i, seq in enumerate(sequences):
                    seq_type = "主序列" if seq['is_main'] else f"变化{i}"
                    move_count = 0
                    
                    for node in seq['nodes']:
                        for prop in node.properties:
                            if prop in ['B', 'W']:
                                move_count += 1
                    
                    print(f"  - {seq_type}: {move_count} 手")
                    
                    if seq['is_main']:
                        main_moves = move_count
                    total_moves += move_count
                
                print(f"  - 总计: {total_moves} 手棋")
                
                # 检查分支结构
                if len(sequences) > 1:
                    print(f"  - 包含 {len(sequences) - 1} 个变化分支")
                    
                    # 分析分支深度
                    max_depth = 0
                    for seq in sequences:
                        depth = len(seq['nodes'])
                        if depth > max_depth:
                            max_depth = depth
                    
                    print(f"  - 最大深度: {max_depth} 手")
                
            else:
                print(f"✗ 解析失败")
        else:
            print(f"文件不存在: {test_file}")

def test_pdf_export():
    """测试PDF导出功能"""
    print("\n=== 测试PDF导出功能 ===")
    
    # 创建解析器
    parser = SGFParser()
    
    # 测试文件
    test_file = "test.sgf"
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在: {test_file}")
        return
    
    # 解析SGF
    if parser.parse_file(test_file):
        print("SGF解析成功，开始PDF导出测试...")
        
        # 创建PDF导出器
        exporter = SGFToPDF()
        
        # 输出路径
        output_path = os.path.join(current_dir, "test_output.pdf")
        
        # 导出PDF
        if exporter.export_sgf_to_pdf(parser, output_path):
            print(f"✓ PDF导出成功: {output_path}")
            
            # 检查文件大小
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"  - 文件大小: {file_size} 字节")
        else:
            print("✗ PDF导出失败")
    else:
        print("SGF解析失败，无法测试PDF导出")

def main():
    """主函数"""
    print("SGF解析和PDF导出功能测试")
    print("=" * 50)
    
    # 测试SGF解析
    test_sgf_parsing()
    
    # 测试PDF导出
    test_pdf_export()
    
    print("\n测试完成")

if __name__ == "__main__":
    main()