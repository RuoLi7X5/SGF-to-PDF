#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最小化PDF测试
"""

from fpdf import FPDF

def test_minimal_pdf():
    """测试最小化PDF生成"""
    print("测试最小化PDF生成")
    print("=" * 60)
    
    try:
        # 创建PDF对象
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # 添加英文文本
        pdf.cell(0, 10, "Hello World", ln=True)
        
        # 测试_safe_text函数
        def safe_text(text):
            if not text:
                return text
            safe = ""
            for char in text:
                try:
                    char.encode('ascii')
                    safe += char
                except UnicodeEncodeError:
                    safe += " "
            return safe
        
        # 添加中文文本（经过safe_text处理）
        chinese_text = "测试中文"
        safe_chinese = safe_text(chinese_text)
        pdf.cell(0, 10, safe_chinese, ln=True)
        
        # 保存PDF
        pdf.output("test_minimal.pdf")
        print("✓ PDF生成成功")
        
        # 检查文件大小
        import os
        if os.path.exists("test_minimal.pdf"):
            file_size = os.path.getsize("test_minimal.pdf")
            print(f"文件大小: {file_size} 字节")
        
    except Exception as e:
        print(f"✗ PDF生成失败: {e}")

if __name__ == "__main__":
    test_minimal_pdf()