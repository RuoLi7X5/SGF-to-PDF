#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试初始状态显示功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser

def test_initial_state_parsing():
    """测试初始状态解析"""
    print("测试初始状态解析...")
    
    # 创建包含初始棋子的测试SGF内容
    test_sgf_with_initial = """
    (;GM[1]FF[4]CA[UTF-8]AP[CGoban:3]ST[2]
    RU[Japanese]SZ[19]KM[6.50]TM[1800]OT[3x30 byo-yomi]
    MN[1]PL[B]PW[White]PB[Black]WR[2k]BR[5k]
    C[包含初始棋子的棋谱]
    AB[aa][ab][ba][bb]AW[cc][dd][ee]
    ;B[ff]C[黑棋第一手]
    ;W[gg]C[白棋应手])
    """
    
    # 解析SGF
    parser = SGFParser()
    if parser.parse_content(test_sgf_with_initial):
        print("✓ 带初始棋子的SGF解析成功")
        
        # 获取游戏树
        tree = parser.get_game_tree()
        sequences = tree.get_all_sequences()
        
        print(f"✓ 找到 {len(sequences)} 个序列")
        
        # 检查第一个节点的初始棋子
        if sequences and sequences[0]['nodes']:
            first_node = sequences[0]['nodes'][0]
            ab_prop = first_node.get_property('AB')
            aw_prop = first_node.get_property('AW')
            
            print(f"✓ 初始黑子属性(AB): {ab_prop}")
            print(f"✓ 初始白子属性(AW): {aw_prop}")
            
            # 验证解析结果
            print(f"AB属性长度: {len(ab_prop) if ab_prop else 0}")
            print(f"AW属性长度: {len(aw_prop) if aw_prop else 0}")
            
            # 检查是否正确解析了多个初始棋子
            if ab_prop and len(ab_prop) >= 6:  # 应该有3个黑子，每个2个字符
                print("✓ 初始黑子解析正确")
            else:
                print("✗ 初始黑子解析不正确")
                
            if aw_prop and len(aw_prop) >= 6:  # 应该有3个白子，每个2个字符
                print("✓ 初始白子解析正确")
            else:
                print("✗ 初始白子解析不正确")
        
        return parser
    else:
        print("✗ 带初始棋子的SGF解析失败")
        return None

def test_real_sgf_initial_state():
    """测试实际SGF文件的初始状态"""
    print("\n测试实际SGF文件的初始状态...")
    
    # 查找SGF文件
    sgf_dir = ".."
    sgf_files = [f for f in os.listdir(sgf_dir) if f.endswith('.sgf')]
    
    if not sgf_files:
        print("✗ 未找到SGF文件")
        return None
    
    print(f"✓ 找到 {len(sgf_files)} 个SGF文件")
    
    # 测试前3个文件
    for i, filename in enumerate(sgf_files[:3]):
        print(f"\n测试文件 {i+1}: {filename}")
        
        test_file = os.path.join(sgf_dir, filename)
        parser = SGFParser()
        
        if parser.parse_file(test_file):
            print("✓ SGF文件解析成功")
            
            # 获取游戏树
            tree = parser.get_game_tree()
            sequences = tree.get_all_sequences()
            
            # 检查每个序列的初始状态
            for j, seq_info in enumerate(sequences):
                seq_type = "主序列" if seq_info['is_main'] else f"变化{j}"
                print(f"  - {seq_type}: {len(seq_info['nodes'])}个节点")
                
                if seq_info['nodes']:
                    first_node = seq_info['nodes'][0]
                    ab_prop = first_node.get_property('AB')
                    aw_prop = first_node.get_property('AW')
                    
                    if ab_prop:
                        initial_black = len(ab_prop) // 2
                        print(f"    初始黑子: {initial_black}个")
                    if aw_prop:
                        initial_white = len(aw_prop) // 2
                        print(f"    初始白子: {initial_white}个")
                    
                    if not ab_prop and not aw_prop:
                        print("    无初始棋子")
        else:
            print(f"✗ {filename} 解析失败")
    
    return True

def main():
    """主测试函数"""
    print("=" * 50)
    print("初始状态显示功能测试")
    print("=" * 50)
    
    # 测试初始状态解析
    parser = test_initial_state_parsing()
    
    # 测试实际SGF文件
    test_real_sgf_initial_state()
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)
    
    # 提供使用说明
    print("\n使用说明:")
    print("1. 运行 start.py 启动GUI应用程序")
    print("2. 加载SGF文件后，程序会先显示初始盘面状态")
    print("3. 使用鼠标滚轮或前进/后退按钮查看落子过程")
    print("4. 在落子列表中，'0. 初始状态'表示初始盘面")
    print("5. 注释区域会显示初始棋子的统计信息")

if __name__ == "__main__":
    main()