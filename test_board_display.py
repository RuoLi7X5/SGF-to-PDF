#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import tkinter as tk

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import SGFViewerApp

def test_board_display():
    """测试棋盘显示"""
    root = tk.Tk()
    app = SGFViewerApp(root)
    
    # 自动加载一个测试文件
    test_file = '../001 争先.sgf'
    if os.path.exists(test_file):
        app.current_file = test_file
        app.file_label.config(text=f"当前文件: {os.path.basename(test_file)}")
        
        if app.sgf_parser.parse_file(test_file):
            app.initialize_game_state()
            
            # 调试信息
            print(f"棋盘状态: {len(app.board_state)} 个棋子")
            for (x, y), color in app.board_state.items():
                print(f"  ({x},{y}): {color}")
            
            print(f"落子列表: {len(app.move_list)} 手")
            
            # 强制更新棋盘
            app.update_board()
            app.update_idletasks()
            
            print("棋盘显示测试完成")
        else:
            print("无法解析SGF文件")
    else:
        print(f"测试文件不存在: {test_file}")
    
    root.mainloop()

if __name__ == "__main__":
    test_board_display()