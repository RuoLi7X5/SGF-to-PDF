#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
棋盘可视化工具 - 用于对比我们的解析结果与Multigo显示
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from PIL import Image, ImageDraw, ImageFont

def create_board_image(initial_black, initial_white, output_path, title=""):
    """创建棋盘图像"""
    # 棋盘参数
    board_size = 19
    cell_size = 30
    board_margin = 30
    board_width = cell_size * (board_size - 1) + 2 * board_margin
    board_height = board_width

    # 创建图像
    img = Image.new('RGB', (board_width, board_height), color='#DEB887')
    draw = ImageDraw.Draw(img)

    # 绘制棋盘线
    for i in range(board_size):
        # 横线
        y = board_margin + i * cell_size
        draw.line([(board_margin, y), (board_margin + (board_size - 1) * cell_size, y)], fill='black', width=1)
        
        # 竖线
        x = board_margin + i * cell_size
        draw.line([(x, board_margin), (x, board_margin + (board_size - 1) * cell_size)], fill='black', width=1)

    # 绘制星位
    star_points = [(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)]
    for x, y in star_points:
        cx = board_margin + x * cell_size
        cy = board_margin + y * cell_size
        draw.ellipse([cx-3, cy-3, cx+3, cy+3], fill='black')

    # 绘制初始棋子
    for (x, y) in initial_black:
        cx = board_margin + x * cell_size
        cy = board_margin + y * cell_size
        radius = cell_size // 2 - 2
        draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='black')

    for (x, y) in initial_white:
        cx = board_margin + x * cell_size
        cy = board_margin + y * cell_size
        radius = cell_size // 2 - 2
        draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='white', outline='black')
    
    # 添加标题
    try:
        font = ImageFont.truetype("arial.ttf", 16)
        draw.text((10, 10), title, fill='black', font=font)
    except:
        draw.text((10, 10), title, fill='black')

    # 保存图像
    img.save(output_path)
    print(f"棋盘图像已保存到: {output_path}")

def analyze_and_visualize():
    """分析并可视化初始盘面"""
    print("分析并可视化初始盘面")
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
                
                # 解析初始棋子坐标
                initial_black = []
                initial_white = []
                
                if ab_prop:
                    for i in range(0, len(ab_prop), 2):
                        if i+1 < len(ab_prop):
                            x = ord(ab_prop[i]) - ord('a')
                            y = ord(ab_prop[i+1]) - ord('a')
                            initial_black.append((x, y))
                
                if aw_prop:
                    for i in range(0, len(aw_prop), 2):
                        if i+1 < len(aw_prop):
                            x = ord(aw_prop[i]) - ord('a')
                            y = ord(aw_prop[i+1]) - ord('a')
                            initial_white.append((x, y))
                
                print(f"解析结果:")
                print(f"黑棋: {len(initial_black)} 个")
                print(f"白棋: {len(initial_white)} 个")
                
                # 转换为棋盘坐标
                def to_board_coords(coords):
                    return [(x+1, y+1) for x, y in coords]
                
                print(f"黑棋坐标: {to_board_coords(initial_black)}")
                print(f"白棋坐标: {to_board_coords(initial_white)}")
                
                # 创建棋盘图像
                output_path = "our_analysis.png"
                create_board_image(initial_black, initial_white, output_path, "我们的解析结果")
                
                # 分析原始SGF内容
                print("\n分析原始SGF内容:")
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # 查找所有AB和AW
                import re
                ab_matches = re.findall(r'AB(\[[^\]]*\])+', content)
                aw_matches = re.findall(r'AW(\[[^\]]*\])+', content)
                
                print(f"找到的AB属性: {len(ab_matches)}")
                print(f"找到的AW属性: {len(aw_matches)}")
                
                # 提取所有坐标
                all_black = []
                for match in ab_matches:
                    coords = re.findall(r'\[([a-z]{2})\]', match)
                    all_black.extend(coords)
                
                all_white = []
                for match in aw_matches:
                    coords = re.findall(r'\[([a-z]{2})\]', match)
                    all_white.extend(coords)
                
                print(f"正则提取的黑棋: {len(all_black)} 个")
                print(f"正则提取的白棋: {len(all_white)} 个")
                
                # 检查是否有遗漏
                print(f"\n对比分析:")
                print(f"解析器黑棋: {len(initial_black)}, 正则提取: {len(all_black)}")
                print(f"解析器白棋: {len(initial_white)}, 正则提取: {len(all_white)}")
                
                # 查找所有AB和AW的完整模式
                full_ab_pattern = r'AB([^\]]*(?:\[[^\]]*\][^\]]*)*)'
                full_aw_pattern = r'AW([^\]]*(?:\[[^\]]*\][^\]]*)*)'
                
                ab_full_matches = re.findall(full_ab_pattern, content)
                aw_full_matches = re.findall(full_aw_pattern, content)
                
                print(f"\n完整模式匹配:")
                print(f"AB完整匹配: {len(ab_full_matches)}")
                print(f"AW完整匹配: {len(aw_full_matches)}")
                
                # 提取完整模式中的所有坐标
                all_black_full = []
                for match in ab_full_matches:
                    coords = re.findall(r'\[([a-z]{2})\]', match)
                    all_black_full.extend(coords)
                
                all_white_full = []
                for match in aw_full_matches:
                    coords = re.findall(r'\[([a-z]{2})\]', match)
                    all_white_full.extend(coords)
                
                print(f"完整模式黑棋: {len(all_black_full)} 个")
                print(f"完整模式白棋: {len(all_white_full)} 个")
                
                return len(initial_black), len(initial_white), len(all_black_full), len(all_white_full)
    
    return 0, 0, 0, 0

if __name__ == "__main__":
    analyze_and_visualize()