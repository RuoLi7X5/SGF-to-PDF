#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
安装PDF预览所需的依赖库
"""

import subprocess
import sys

def install_package(package_name):
    """安装Python包"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"成功安装 {package_name}")
        return True
    except subprocess.CalledProcessError:
        print(f"安装 {package_name} 失败")
        return False

def main():
    """主函数"""
    print("正在安装PDF预览所需的依赖库...")
    
    # 安装PyMuPDF用于PDF预览
    if install_package("PyMuPDF"):
        print("PDF预览功能安装完成！")
        print("现在可以在预览窗口中直接查看PDF内容了。")
    else:
        print("安装失败，请手动运行: pip install PyMuPDF")

if __name__ == "__main__":
    main()