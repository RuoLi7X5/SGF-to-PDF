#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import tkinter as tk

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import SGFViewerApp

def test_gui():
    """测试图形界面"""
    root = tk.Tk()
    app = SGFViewerApp(root)
    
    # 自动加载一个测试文件
    test_file = '../001 争先.sgf'
    if os.path.exists(test_file):
        app.current_file = test_file
        app.file_label.config(text=f"当前文件: {os.path.basename(test_file)}")
        
        if app.sgf_parser.parse_file(test_file):
            app.initialize_game_state()
            print("GUI测试: 成功加载SGF文件")
        else:
            print("GUI测试: 无法解析SGF文件")
    else:
        print(f"GUI测试: 测试文件不存在: {test_file}")
    
    root.mainloop()

if __name__ == "__main__":
    test_gui()