#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成棋盘图像并与Multigo对比
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from PIL import Image, ImageDraw, ImageFont

def create_board_comparison():
    """创建棋盘对比图像"""
    print("创建棋盘对比图像")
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
                
                # 创建棋盘图像
                create_board_image(initial_black, initial_white, "our_board.png", "我们的解析结果")
                
                # 转换为棋盘坐标
                def to_board_coords(coords):
                    return [(x+1, y+1) for x, y in coords]
                
                print(f"\n黑棋坐标: {to_board_coords(initial_black)}")
                print(f"白棋坐标: {to_board_coords(initial_white)}")
                
                # 统计各区域的棋子数量
                black_corners = 0
                black_edges = 0
                black_center = 0
                
                white_corners = 0
                white_edges = 0
                white_center = 0
                
                for x, y in initial_black:
                    if (x <= 2 or x >= 16) and (y <= 2 or y >= 16):
                        black_corners += 1
                    elif x <= 2 or x >= 16 or y <= 2 or y >= 16:
                        black_edges += 1
                    else:
                        black_center += 1
                
                for x, y in initial_white:
                    if (x <= 2 or x >= 16) and (y <= 2 or y >= 16):
                        white_corners += 1
                    elif x <= 2 or x >= 16 or y <= 2 or y >= 16:
                        white_edges += 1
                    else:
                        white_center += 1
                
                print(f"\n棋子分布统计:")
                print(f"黑棋 - 角落: {black_corners}, 边: {black_edges}, 中腹: {black_center}")
                print(f"白棋 - 角落: {white_corners}, 边: {white_edges}, 中腹: {white_center}")
                
                return len(initial_black), len(initial_white)
    
    return 0, 0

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

if __name__ == "__main__":
    black_count, white_count = create_board_comparison()
    print(f"\n最终结果: 黑棋 {black_count} 个, 白棋 {white_count} 个")
    print("\n请查看生成的 our_board.png 文件，并与 Multigo 截图对比。")