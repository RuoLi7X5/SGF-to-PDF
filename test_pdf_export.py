#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def test_pdf_export():
    """Test PDF export functionality"""
    print("Testing PDF export functionality...")
    
    # Initialize parser
    parser = SGFParser()
    
    # Parse the SGF file
    sgf_file = "../001 争先.sgf"
    if not parser.parse_file(sgf_file):
        print(f"Failed to parse SGF file: {sgf_file}")
        return False
    
    # Get game tree
    tree = parser.get_game_tree()
    sequences = tree.get_all_sequences()
    print(f"Found {len(sequences)} sequences")
    
    # Test PDF export
    exporter = SGFToPDF()
    output_path = "test_pdf_export.pdf"
    
    try:
        result = exporter.export_sgf_to_pdf(parser, output_path)
        if result:
            print(f"PDF export successful: {output_path}")
            return True
        else:
            print("PDF export failed")
            return False
    except Exception as e:
        print(f"Error during PDF export: {e}")
        return False

if __name__ == "__main__":
    test_pdf_export()