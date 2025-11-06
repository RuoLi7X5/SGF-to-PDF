#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试SGF查看器的功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def test_sgf_parser():
    """测试SGF解析器"""
    print("测试SGF解析器...")
    
    # 创建测试SGF内容
    test_sgf = """
    (;GM[1]FF[4]CA[UTF-8]AP[CGoban:3]ST[2]
    RU[Japanese]SZ[19]KM[6.50]TM[1800]OT[3x30 byo-yomi]
    MN[1]PL[B]PW[White]PB[Black]WR[2k]BR[5k]
    C[示例棋谱]
    ;B[aa]C[黑棋第一手]
    ;W[sa]C[白棋应手]
    (;B[dd]C[变化1])
    (;B[qq]C[变化2]
    ;W[pp]C[白棋应对]))
    """
    
    # 解析SGF
    parser = SGFParser()
    if parser.parse_content(test_sgf):
        print("✓ SGF解析成功")
        
        # 获取游戏树
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"✓ 找到 {len(sequences)} 个序列")
        for i, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else "变化"
            print(f"  - 序列 {i+1}: {seq_type}, 节点数: {len(seq_info['nodes'])}")
        
        return parser
    else:
        print("✗ SGF解析失败")
        return None

def test_pdf_export(sgf_parser):
    """测试PDF导出功能"""
    print("\n测试PDF导出功能...")
    
    if not sgf_parser:
        print("✗ 无法测试PDF导出，因为SGF解析失败")
        return False
    
    try:
        # 创建PDF导出器
        pdf_exporter = SGFToPDF()
        
        # 导出PDF
        output_path = "test_output.pdf"
        if pdf_exporter.export_sgf_to_pdf(sgf_parser, output_path):
            print(f"✓ PDF导出成功: {output_path}")
            
            # 检查文件是否存在
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"✓ PDF文件大小: {file_size} 字节")
                return True
            else:
                print("✗ PDF文件未创建")
                return False
        else:
            print("✗ PDF导出失败")
            return False
    except Exception as e:
        print(f"✗ PDF导出出错: {e}")
        return False

def test_sgf_file_loading():
    """测试加载实际SGF文件"""
    print("\n测试加载实际SGF文件...")
    
    # 查找SGF文件
    sgf_dir = ".."
    sgf_files = [f for f in os.listdir(sgf_dir) if f.endswith('.sgf')]
    
    if not sgf_files:
        print("✗ 未找到SGF文件")
        return None
    
    print(f"✓ 找到 {len(sgf_files)} 个SGF文件")
    
    # 加载第一个SGF文件
    test_file = os.path.join(sgf_dir, sgf_files[0])
    print(f"加载文件: {test_file}")
    
    parser = SGFParser()
    if parser.parse_file(test_file):
        print("✓ SGF文件解析成功")
        
        # 获取游戏树
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"✓ 找到 {len(sequences)} 个序列")
        for i, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else "变化"
            print(f"  - 序列 {i+1}: {seq_type}, 节点数: {len(seq_info['nodes'])}")
        
        return parser
    else:
        print("✗ SGF文件解析失败")
        return None

def main():
    """主测试函数"""
    print("=" * 50)
    print("SGF查看器功能测试")
    print("=" * 50)
    
    # 测试SGF解析器
    parser = test_sgf_parser()
    
    # 测试PDF导出
    test_pdf_export(parser)
    
    # 测试实际SGF文件加载
    file_parser = test_sgf_file_loading()
    
    # 如果成功加载了实际文件，也测试其PDF导出
    if file_parser:
        output_path = "real_test_output.pdf"
        pdf_exporter = SGFToPDF()
        if pdf_exporter.export_sgf_to_pdf(file_parser, output_path):
            print(f"✓ 实际文件PDF导出成功: {output_path}")
        else:
            print("✗ 实际文件PDF导出失败")
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()