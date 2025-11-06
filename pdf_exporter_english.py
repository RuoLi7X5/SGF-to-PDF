"""
PDF导出模块 - 英文版
用于将SGF棋谱导出为PDF格式，包含棋盘图形和所有分支变化
"""

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
import os
import tempfile

class SGFToPDF:
    """SGF转PDF转换器 - 英文版"""

    def __init__(self):
        self.pdf = None
        self.temp_dir = tempfile.gettempdir()

    def export_sgf_to_pdf(self, sgf_parser, output_path):
        """
        将SGF文件导出为PDF，包含棋盘图形和所有分支变化

        Args:
            sgf_parser: SGF解析器实例
            output_path: 输出PDF文件路径

        Returns:
            bool: 导出是否成功
        """
        try:
            # 创建PDF对象
            self.pdf = FPDF()
            self.pdf.set_auto_page_break(auto=True, margin=20)
            self.pdf.add_page()

            # 设置字体
            self.pdf.set_font("Arial", size=12)

            # 添加封面页
            self._add_cover_page(sgf_parser)

            # 获取游戏树
            tree = sgf_parser.get_game_tree()
            sequences = tree.get_all_sequences()

            # 为每个序列创建页面
            for i, seq_info in enumerate(sequences):
                self.pdf.add_page()
                self._create_sequence_page(sgf_parser, seq_info, i)

            # 保存PDF
            self.pdf.output(output_path)

            return True
        except Exception as e:
            print(f"Error exporting PDF: {e}")
            return False

    def _add_cover_page(self, sgf_parser):
        """添加封面页"""
        tree = sgf_parser.get_game_tree()
        
        # 添加标题
        game_name = tree.properties.get('GN', 'Go Game')
        self.pdf.set_font("Arial", "B", 24)
        self.pdf.cell(0, 20, str(game_name), ln=True, align="C")
        self.pdf.ln(30)
        
        # 添加基本信息
        self.pdf.set_font("Arial", "B", 16)
        self.pdf.cell(0, 15, "Game Information", ln=True, align="C")
        self.pdf.ln(15)
        
        self.pdf.set_font("Arial", size=12)
        
        # 输出重要的全局属性
        important_props = {
            'EV': 'Event',
            'DT': 'Date',
            'PB': 'Black Player',
            'PW': 'White Player',
            'BR': 'Black Rank',
            'WR': 'White Rank',
            'KM': 'Komi',
            'RE': 'Result',
            'SZ': 'Board Size'
        }
        
        # 创建两列布局
        col1_width = 80
        col2_width = 80
        
        for prop_key, prop_name in important_props.items():
            if prop_key in tree.properties:
                value = self._safe_text(str(tree.properties[prop_key]))
                self.pdf.cell(col1_width, 10, f"{prop_name}:", ln=False)
                self.pdf.cell(col2_width, 10, value, ln=True)
        
        self.pdf.ln(20)
        
        # 添加序列统计
        sequences = tree.get_all_sequences()
        self.pdf.set_font("Arial", "B", 14)
        self.pdf.cell(0, 15, "Variations", ln=True, align="C")
        self.pdf.ln(10)
        
        self.pdf.set_font("Arial", size=12)
        for i, seq_info in enumerate(sequences):
            seq_type = "Main Sequence" if seq_info['is_main'] else f"Variation {i}"
            move_count = 0
            for node in seq_info['nodes']:
                for prop in node.properties:
                    if prop in ['B', 'W']:
                        move_count += 1
            self.pdf.cell(0, 10, f"{seq_type}: {move_count} moves", ln=True)
        
        self.pdf.ln(20)
        
        # 添加目录
        self.pdf.set_font("Arial", "B", 14)
        self.pdf.cell(0, 15, "Table of Contents", ln=True, align="C")
        self.pdf.ln(10)
        
        self.pdf.set_font("Arial", size=12)
        for i, seq_info in enumerate(sequences):
            seq_type = "Main Sequence" if seq_info['is_main'] else f"Variation {i}"
            self.pdf.cell(0, 10, f"Page {i+1}: {seq_type}", ln=True)

    def _create_sequence_page(self, sgf_parser, seq_info, seq_index):
        """创建序列页面"""
        seq_type = "Main Sequence" if seq_info['is_main'] else f"Variation {seq_index}"
        
        # 添加页面标题
        self.pdf.set_font("Arial", "B", 18)
        self.pdf.cell(0, 15, seq_type, ln=True, align="C")
        self.pdf.ln(10)
        
        # 创建棋盘图像
        board_img_path = self._create_enhanced_board_image(seq_info['nodes'], seq_index)
        if board_img_path:
            # 计算居中位置
            page_width = self.pdf.w - 40  # 减去边距
            img_width = 300
            img_height = 300
            x = (page_width - img_width) / 2 + 20
            
            # 添加棋盘图像到PDF
            self.pdf.image(board_img_path, x=x, y=50, w=img_width, h=img_height)
            # 清理临时文件
            os.unlink(board_img_path)
        
        # 添加棋谱信息
        self.pdf.ln(320)
        self._add_sequence_details(seq_info['nodes'])

    def _create_enhanced_board_image(self, nodes, seq_index):
        """创建增强版棋盘图像"""
        try:
            # 棋盘参数 - 增大尺寸
            board_size = 19
            cell_size = 16
            board_margin = 30
            board_width = cell_size * (board_size - 1) + 2 * board_margin
            board_height = board_width

            # 创建图像 - 使用更高分辨率
            img = Image.new('RGB', (board_width*2, board_height*2), color='#DEB887')
            draw = ImageDraw.Draw(img)

            # 放大所有绘制操作
            scale = 2
            board_margin *= scale
            cell_size *= scale

            # 绘制棋盘线
            for i in range(board_size):
                # 横线
                y = board_margin + i * cell_size
                draw.line([(board_margin, y), (board_margin + (board_size - 1) * cell_size, y)], fill='black', width=1*scale)
                
                # 竖线
                x = board_margin + i * cell_size
                draw.line([(x, board_margin), (x, board_margin + (board_size - 1) * cell_size)], fill='black', width=1*scale)

            # 绘制星位
            star_points = [(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)]
            for x, y in star_points:
                cx = board_margin + x * cell_size
                cy = board_margin + y * cell_size
                draw.ellipse([cx-3*scale, cy-3*scale, cx+3*scale, cy+3*scale], fill='black')

            # 初始化棋盘状态
            board_state = {}
            move_count = 1

            # 绘制初始棋子（AB/AW属性）
            if nodes:
                first_node = nodes[0]
                for prop, value in first_node.properties.items():
                    if prop == 'AB':  # 初始黑子
                        for i in range(0, len(value), 2):
                            if i+1 < len(value):
                                x = ord(value[i]) - ord('a')
                                y = ord(value[i+1]) - ord('a')
                                board_state[(x, y)] = 'B'
                    elif prop == 'AW':  # 初始白子
                        for i in range(0, len(value), 2):
                            if i+1 < len(value):
                                x = ord(value[i]) - ord('a')
                                y = ord(value[i+1]) - ord('a')
                                board_state[(x, y)] = 'W'

            # 绘制初始棋子
            for (x, y), color in board_state.items():
                cx = board_margin + x * cell_size
                cy = board_margin + y * cell_size
                radius = cell_size // 2 - 2*scale
                if color == 'B':
                    draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='black')
                else:
                    draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='white', outline='black', width=1*scale)

            # 绘制序列中的落子
            for node in nodes:
                for prop, value in node.properties.items():
                    if prop == 'B':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        cx = board_margin + x * cell_size
                        cy = board_margin + y * cell_size
                        radius = cell_size // 2 - 2*scale
                        draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='black')
                        # 添加手数
                        try:
                            font = ImageFont.truetype("arial.ttf", 10*scale)
                            draw.text((cx-6*scale, cy-6*scale), str(move_count), fill='white', font=font)
                        except:
                            draw.text((cx-6*scale, cy-6*scale), str(move_count), fill='white')
                        move_count += 1
                        board_state[(x, y)] = 'B'
                    elif prop == 'W':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        cx = board_margin + x * cell_size
                        cy = board_margin + y * cell_size
                        radius = cell_size // 2 - 2*scale
                        draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill='white', outline='black', width=1*scale)
                        # 添加手数
                        try:
                            font = ImageFont.truetype("arial.ttf", 10*scale)
                            draw.text((cx-6*scale, cy-6*scale), str(move_count), fill='black', font=font)
                        except:
                            draw.text((cx-6*scale, cy-6*scale), str(move_count), fill='black')
                        move_count += 1
                        board_state[(x, y)] = 'W'

            # 保存图像到临时文件
            temp_path = os.path.join(self.temp_dir, f"board_{seq_index}.png")
            img.save(temp_path, dpi=(300, 300))
            return temp_path

        except Exception as e:
            print(f"Error creating board image: {e}")
            return None

    def _add_sequence_details(self, nodes):
        """添加序列详细信息"""
        # 添加棋谱进程
        self.pdf.set_font("Arial", "B", 14)
        self.pdf.cell(0, 12, "Game Progress", ln=True)
        self.pdf.ln(8)
        
        self.pdf.set_font("Arial", size=10)
        move_num = 1
        for node in nodes:
            for prop, value in node.properties.items():
                if prop == 'B':
                    coord = self._format_coordinate(value)
                    self.pdf.cell(0, 8, f"{move_num:2d}. Black {coord}", ln=True)
                    move_num += 1
                elif prop == 'W':
                    coord = self._format_coordinate(value)
                    self.pdf.cell(0, 8, f"{move_num:2d}. White {coord}", ln=True)
                    move_num += 1
        
        # 添加注释
        self.pdf.ln(10)
        self.pdf.set_font("Arial", "B", 14)
        self.pdf.cell(0, 12, "Comments", ln=True)
        self.pdf.ln(8)
        
        self.pdf.set_font("Arial", size=10)
        has_comments = False
        for node in nodes:
            for prop, value in node.properties.items():
                if prop == 'C':
                    safe_comment = self._safe_text(value)
                    if safe_comment:
                        self.pdf.multi_cell(0, 8, safe_comment)
                        has_comments = True
                elif prop == 'N':
                    safe_name = self._safe_text(value)
                    if safe_name:
                        self.pdf.set_text_color(0, 0, 255)  # 蓝色显示名称
                        self.pdf.multi_cell(0, 8, f"Name: {safe_name}")
                        self.pdf.set_text_color(0, 0, 0)  # 恢复黑色
                        has_comments = True
        
        if not has_comments:
            self.pdf.cell(0, 8, "No comments")

    def _format_coordinate(self, coord):
        """格式化坐标"""
        if len(coord) == 2:
            try:
                x = ord(coord[0]) - ord('a') + 1
                y = ord(coord[1]) - ord('a') + 1
                return f"({x},{y})"
            except:
                return coord
        return coord

    def _safe_text(self, text):
        """过滤非ASCII字符，确保PDF兼容性"""
        if not text:
            return text
        
        # 只保留ASCII字符
        safe = ""
        for char in text:
            try:
                # 尝试编码为ASCII，如果失败则跳过
                char.encode('ascii')
                safe += char
            except UnicodeEncodeError:
                # 非ASCII字符替换为空格
                safe += " "
        return safe

# 测试代码
if __name__ == "__main__":
    # 这里可以添加测试代码
    pass