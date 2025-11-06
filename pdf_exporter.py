"""
PDF导出模块 - 英文版
用于将SGF棋谱导出为PDF格式，包含棋盘图形和所有分支变化
"""

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
import os
import tempfile
from sgf_parser_v2 import SGFNode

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

            # 添加支持中文的字体 - 使用系统字体
            try:
                # 尝试添加中文字体支持
                font_paths = [
                    ("C:/Windows/Fonts/simsun.ttc", "SimSun"),
                    ("C:/Windows/Fonts/msyh.ttc", "MicrosoftYaHei"),
                    ("C:/Windows/Fonts/simhei.ttf", "SimHei"),
                    ("C:/Windows/Fonts/simkai.ttf", "SimKai")
                ]
                
                self.chinese_font_available = False
                for font_path, font_name in font_paths:
                    try:
                        if os.path.exists(font_path):
                            self.pdf.add_font(font_name, style="", fname=font_path, uni=True)
                            # 尝试添加粗体版本，如果失败则使用常规字体
                            try:
                                self.pdf.add_font(font_name, style="B", fname=font_path, uni=True)
                            except:
                                pass
                            # 尝试添加斜体版本，如果失败则使用常规字体
                            try:
                                self.pdf.add_font(font_name, style="I", fname=font_path, uni=True)
                            except:
                                pass
                            self.chinese_font_name = font_name
                            self.chinese_font_available = True
                            break
                    except:
                        continue
                
                if self.chinese_font_available:
                    self.pdf.set_font(self.chinese_font_name, size=12)
                else:
                    self.chinese_font_available = False
                    self.pdf.set_font("Arial", size=12)
            except:
                # 如果中文字体不可用，回退到Arial
                self.chinese_font_available = False
                self.pdf.set_font("Arial", size=12)

            # 获取游戏树
            tree = sgf_parser.get_game_tree()
            sequences = tree.get_all_sequences()

            # 首先创建初始状态页面
            self.pdf.add_page()
            self._create_initial_state_page(sgf_parser, tree)

            # 为每个序列创建页面（跳过封面页）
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
        self._set_font("B", 24)
        self.pdf.cell(0, 20, str(game_name), ln=True, align="C")
        self.pdf.ln(30)
        
        # 添加基本信息
        self._set_font("B", 16)
        self.pdf.cell(0, 15, "Game Information", ln=True, align="C")
        self.pdf.ln(15)
        
        self._set_font(size=12)
        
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
        self._set_font("B", 14)
        self.pdf.cell(0, 15, "Variations", ln=True, align="C")
        self.pdf.ln(10)
        
        self._set_font(size=12)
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
        self._set_font("B", 14)
        self.pdf.cell(0, 15, "Table of Contents", ln=True, align="C")
        self.pdf.ln(10)
        
        self._set_font(size=12)
        for i, seq_info in enumerate(sequences):
            seq_type = "Main Sequence" if seq_info['is_main'] else f"Variation {i}"
            self.pdf.cell(0, 10, f"Page {i+1}: {seq_type}", ln=True)

    def _create_initial_state_page(self, sgf_parser, tree):
        """创建初始状态页面"""
        # 获取初始状态注释（从第一个节点）
        initial_comment = ""
        if tree.get_all_sequences():
            main_sequence = tree.get_all_sequences()[0]['nodes']
            if main_sequence:
                initial_comment = main_sequence[0].properties.get('C', '')
        
        # 创建初始状态棋盘图像
        initial_nodes = []
        if tree.get_all_sequences():
            main_sequence = tree.get_all_sequences()[0]['nodes']
            if main_sequence:
                # 只取第一个节点的初始棋子设置，不包含落子
                initial_node = SGFNode()
                for prop, value in main_sequence[0].properties.items():
                    if prop in ['AB', 'AW']:  # 只保留初始棋子
                        initial_node.properties[prop] = value
                initial_nodes.append(initial_node)
        
        # 创建棋盘图像
        board_img_path = self._create_enhanced_board_image(initial_nodes, -1)
        if board_img_path:
            # 计算适合A4纸的尺寸
            page_width = self.pdf.w - 40
            img_width = min(page_width * 0.8, 140)
            img_height = img_width
            
            x = (page_width - img_width) / 2 + 20
            y = 30
            
            # 添加棋盘图像到PDF
            self.pdf.image(board_img_path, x=x, y=y, w=img_width, h=img_height)
            # 清理临时文件
            os.unlink(board_img_path)
            
            # 添加初始状态解说（在棋盘下方）
            self._add_initial_comment(initial_comment, y + img_height + 10)

    def _create_sequence_page(self, sgf_parser, seq_info, seq_index):
        """创建序列页面 - 简化版本"""
        # 创建棋盘图像
        board_img_path = self._create_enhanced_board_image(seq_info['nodes'], seq_index)
        if board_img_path:
            # 计算适合A4纸的尺寸 - A4纸宽度约为210mm，减去边距后约170mm
            page_width = self.pdf.w - 40  # 减去边距
            img_width = min(page_width * 0.8, 140)  # 限制最大宽度为140mm以适应A4
            img_height = img_width  # 保持正方形
            
            x = (page_width - img_width) / 2 + 20
            y = 30  # 从页面顶部30mm开始
            
            # 添加棋盘图像到PDF
            self.pdf.image(board_img_path, x=x, y=y, w=img_width, h=img_height)
            # 清理临时文件
            os.unlink(board_img_path)
            
            # 添加解说（在棋盘下方）
            self._add_sequence_details(seq_info['nodes'], y + img_height + 10)

    def _create_enhanced_board_image(self, nodes, seq_index):
        """创建增强版棋盘图像"""
        try:
            # 棋盘参数 - 优化尺寸以适应A4纸
            board_size = 19
            # 增大棋盘尺寸，使棋子更大更清晰，使用更高分辨率
            max_board_size = 720  # 大幅提高像素尺寸，减少锯齿感
            cell_size = max_board_size // (board_size + 1)  # 减少边距，增大格子
            board_margin = int(cell_size * 0.8)  # 调整边距比例
            board_width = cell_size * (board_size - 1) + 2 * board_margin
            board_height = board_width

            # 创建图像 - 使用更高的分辨率和抗锯齿，白色背景
            img = Image.new('RGB', (board_width, board_height), color='white')
            draw = ImageDraw.Draw(img)

            # 增加缩放因子，使线条更清晰
            scale = 1

            # 绘制棋盘线
            for i in range(board_size):
                # 横线
                y = board_margin + i * cell_size
                draw.line([(board_margin, y), (board_margin + (board_size - 1) * cell_size, y)], fill='black', width=1*scale)
                
                # 竖线
                x = board_margin + i * cell_size
                draw.line([(x, board_margin), (x, board_margin + (board_size - 1) * cell_size)], fill='black', width=1*scale)
            
            # 绘制网格点（在交叉点）
            for i in range(board_size):
                for j in range(board_size):
                    cx = board_margin + i * cell_size
                    cy = board_margin + j * cell_size
                    draw.ellipse([cx-1*scale, cy-1*scale, cx+1*scale, cy+1*scale], fill='black')

            # 绘制星位 - 调整大小以适应更大的棋子
            star_points = [(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)]
            for x, y in star_points:
                cx = board_margin + x * cell_size
                cy = board_margin + y * cell_size
                star_radius = max(3, int(cell_size * 0.08))  # 根据格子大小动态调整星位大小
                draw.ellipse([cx-star_radius, cy-star_radius, cx+star_radius, cy+star_radius], fill='black')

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

            # 高精度抗锯齿棋子绘制函数
            def draw_smooth_stone(center_x, center_y, radius, color):
                """绘制抗锯齿的平滑棋子"""
                # 创建一个更大的临时画布用于抗锯齿
                anti_alias_factor = 4  # 抗锯齿倍数
                temp_size = (radius + 2) * 2 * anti_alias_factor
                temp_img = Image.new('RGBA', (temp_size, temp_size), (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp_img)
                
                # 在放大后的画布上绘制棋子
                scaled_radius = radius * anti_alias_factor
                scaled_center = temp_size // 2
                
                if color == 'B':
                    # 绘制多层纯黑色以增强深度感和不透明度
                    for i in range(4):  # 增加层数
                        r = scaled_radius - i
                        if r > 0:
                            # 使用纯黑色，完全不透明
                            temp_draw.ellipse([
                                scaled_center - r, scaled_center - r,
                                scaled_center + r, scaled_center + r
                            ], fill=(0, 0, 0, 255))
                else:
                    # 绘制白棋
                    temp_draw.ellipse([
                        scaled_center - scaled_radius, scaled_center - scaled_radius,
                        scaled_center + scaled_radius, scaled_center + scaled_radius
                    ], fill=(255, 255, 255, 255))
                    
                    # 绘制黑色边框
                    for i in range(2):
                        r = scaled_radius - i
                        if r > 0:
                            width = 3 - i
                            temp_draw.ellipse([
                                scaled_center - r, scaled_center - r,
                                scaled_center + r, scaled_center + r
                            ], outline=(0, 0, 0, 255 - i * 50), width=width)
                
                # 缩小回原始尺寸，实现抗锯齿效果
                temp_img = temp_img.resize((radius * 2 + 4, radius * 2 + 4), Image.Resampling.LANCZOS)
                
                # 将抗锯齿的棋子粘贴到主画布
                x = center_x - radius - 2
                y = center_y - radius - 2
                img.paste(temp_img, (x, y), temp_img)
            
            # 绘制初始棋子
            for (x, y), color in board_state.items():
                cx = board_margin + x * cell_size
                cy = board_margin + y * cell_size
                radius = int(cell_size * 0.45)  # 增大棋子尺寸
                draw_smooth_stone(cx, cy, radius, color)

            # 绘制序列中的落子
            for node in nodes:
                for prop, value in node.properties.items():
                    if prop == 'B':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        cx = board_margin + x * cell_size
                        cy = board_margin + y * cell_size
                        radius = int(cell_size * 0.45)  # 增大棋子尺寸
                        
                        # 使用抗锯齿绘制棋子
                        draw_smooth_stone(cx, cy, radius, 'B')
                        
                        # 添加手数 - 调整位置使其真正居中
                        try:
                            font_size = max(14, int(cell_size * 0.42))  # 进一步增大字体大小
                            # 尝试使用更适合数字显示的字体
                            try:
                                font = ImageFont.truetype("arialbd.ttf", font_size)  # 尝试粗体Arial
                            except:
                                try:
                                    font = ImageFont.truetype("calibrib.ttf", font_size)  # 尝试Calibri粗体
                                except:
                                    try:
                                        font = ImageFont.truetype("verdana.ttf", font_size)  # 尝试Verdana
                                    except:
                                        font = ImageFont.truetype("arial.ttf", font_size)  # 回退到常规Arial
                            
                            # 计算文字尺寸以实现居中
                            text_bbox = draw.textbbox((0, 0), str(move_count), font=font)
                            text_width = text_bbox[2] - text_bbox[0]
                            text_height = text_bbox[3] - text_bbox[1]
                            # 调整垂直位置，向上微调以解决偏下问题
                            text_x = cx - text_width // 2
                            text_y = cy - text_height // 2 - text_height * 0.1  # 向上微调10%
                            # 绘制文字阴影增强清晰度
                            draw.text((text_x+1, text_y+1), str(move_count), fill='black', font=font)
                            draw.text((text_x, text_y), str(move_count), fill='white', font=font)
                        except:
                            # 回退方案：使用固定偏移，但调整位置
                            draw.text((cx-5*scale, cy-6*scale), str(move_count), fill='white')
                        move_count += 1
                        board_state[(x, y)] = 'B'
                    elif prop == 'W':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        cx = board_margin + x * cell_size
                        cy = board_margin + y * cell_size
                        radius = int(cell_size * 0.45)  # 增大棋子尺寸
                        
                        # 使用抗锯齿绘制棋子
                        draw_smooth_stone(cx, cy, radius, 'W')
                        
                        # 添加手数 - 调整位置使其真正居中
                        try:
                            font_size = max(14, int(cell_size * 0.42))  # 进一步增大字体大小
                            # 尝试使用更适合数字显示的字体
                            try:
                                font = ImageFont.truetype("arialbd.ttf", font_size)  # 尝试粗体Arial
                            except:
                                try:
                                    font = ImageFont.truetype("calibrib.ttf", font_size)  # 尝试Calibri粗体
                                except:
                                    try:
                                        font = ImageFont.truetype("verdana.ttf", font_size)  # 尝试Verdana
                                    except:
                                        font = ImageFont.truetype("arial.ttf", font_size)  # 回退到常规Arial
                            
                            # 计算文字尺寸以实现居中
                            text_bbox = draw.textbbox((0, 0), str(move_count), font=font)
                            text_width = text_bbox[2] - text_bbox[0]
                            text_height = text_bbox[3] - text_bbox[1]
                            # 调整垂直位置，向上微调以解决偏下问题
                            text_x = cx - text_width // 2
                            text_y = cy - text_height // 2 - text_height * 0.1  # 向上微调10%
                            # 绘制文字增强清晰度
                            draw.text((text_x, text_y), str(move_count), fill='black', font=font)
                        except:
                            # 回退方案：使用固定偏移，但调整位置
                            draw.text((cx-5*scale, cy-6*scale), str(move_count), fill='black')
                        move_count += 1
                        board_state[(x, y)] = 'W'

            # 保存图像到临时文件 - 使用更高的DPI和质量设置
            temp_path = os.path.join(self.temp_dir, f"board_{seq_index}.png")
            img.save(temp_path, dpi=(600, 600), quality=95, optimize=True)
            return temp_path

        except Exception as e:
            print(f"Error creating board image: {e}")
            return None

    def _add_initial_comment(self, comment, start_y):
        """添加初始状态解说"""
        # 设置起始位置
        self.pdf.set_y(start_y)
        
        # 显示初始状态解说
        if comment and comment.strip():
            safe_comment = self._safe_text(comment)
            self._set_font(size=11)
            self.pdf.multi_cell(0, 8, safe_comment)
        else:
            self._set_font(size=11)
            self.pdf.cell(0, 10, "初始状态暂无解说", ln=True)

    def _add_sequence_details(self, nodes, start_y):
        """添加序列解说 - 简化版本，只显示中文解说"""
        # 设置起始位置
        self.pdf.set_y(start_y)
        
        # 收集所有解说
        all_comments = []
        move_num = 1
        
        for i, node in enumerate(nodes):
            # 跳过第一个节点（初始状态节点），避免重复显示初始注释
            if i == 0:
                continue
                
            move_comment = ""
            # 查找落子信息
            for prop, value in node.properties.items():
                if prop in ['B', 'W']:
                    color = "黑" if prop == 'B' else "白"
                    move_comment = f"{move_num}. {color}："
                    move_num += 1
                    break
            
            # 查找解说
            for prop, value in node.properties.items():
                if prop == 'C':
                    safe_comment = self._safe_text(value)
                    if safe_comment and safe_comment.strip():
                        if move_comment:
                            move_comment += " " + safe_comment
                        else:
                            move_comment = safe_comment
                        break
            
            if move_comment:
                all_comments.append(move_comment)
        
        # 显示解说
        if all_comments:
            self._set_font(size=11)
            for comment in all_comments:
                # 处理长文本，自动换行
                self.pdf.multi_cell(0, 8, comment)
                self.pdf.ln(3)  # 行间距
        else:
            self._set_font(size=11)
            self.pdf.cell(0, 10, "此变化图暂无解说", ln=True)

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

    def _set_font(self, style="", size=12):
        """设置字体，支持中文"""
        if hasattr(self, 'chinese_font_available') and self.chinese_font_available:
            font_name = getattr(self, 'chinese_font_name', 'SimSun')
            self.pdf.set_font(font_name, style=style, size=size)
        else:
            self.pdf.set_font("Arial", style=style, size=size)

    def _safe_text(self, text):
        """处理文本，支持中文字符"""
        if not text:
            return text
        
        try:
            # 尝试保持原始文本，包括中文字符
            # 确保文本是字符串格式
            if not isinstance(text, str):
                text = str(text)
            return text
        except Exception:
            # 如果处理失败，返回空字符串
            return ""

# 测试代码
if __name__ == "__main__":
    # 这里可以添加测试代码
    pass