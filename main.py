import tkinter as tk
from tkinter import ttk, filedialog, messagebox, Canvas
from PIL import Image, ImageTk
import os
import sys
import io

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sgf_parser_v2 import SGFParser
from pdf_exporter import SGFToPDF

def main():
    """主函数"""
    root = tk.Tk()
    app = SGFViewerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

class SGFViewerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SGF棋谱查看器")
        self.root.geometry("1200x800")

        # 当前加载的文件路径
        self.current_file = None
        self.sgf_parser = SGFParser()
        
        # 棋盘参数 - 提高精度以减少锯齿
        self.board_size = 19
        self.cell_size = 32  # 增大格子尺寸，提高像素精度
        self.board_margin = 32  # 相应增大边距
        self.board_width = self.cell_size * (self.board_size - 1) + 2 * self.board_margin
        self.board_height = self.cell_size * (self.board_size - 1) + 2 * self.board_margin
        
        # 棋谱状态
        self.current_move = 0
        self.current_sequence = 0  # 当前选择的序列
        self.all_sequences = []  # 所有序列
        self.board_state = {}  # 棋盘状态 {(x, y): 'B' or 'W'}
        self.move_list = []  # 落子列表 [{'x': x, 'y': y, 'color': 'B'/'W', 'comment': ''}]

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        # 创建菜单栏
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开SGF文件", command=self.load_sgf_file)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        # 导出菜单
        export_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="导出", menu=export_menu)
        export_menu.add_command(label="导出为PDF", command=self.export_to_pdf)

        # 创建工具栏
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        # 加载按钮
        load_btn = ttk.Button(toolbar, text="加载SGF文件", command=self.load_sgf_file)
        load_btn.pack(side=tk.LEFT, padx=5)

        # 导出PDF按钮
        export_btn = ttk.Button(toolbar, text="导出为PDF", command=self.export_to_pdf)
        export_btn.pack(side=tk.LEFT, padx=5)

        # 控制按钮
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        self.prev_btn = ttk.Button(toolbar, text="上一步", command=self.prev_move, state=tk.DISABLED)
        self.prev_btn.pack(side=tk.LEFT, padx=2)
        
        self.next_btn = ttk.Button(toolbar, text="下一步", command=self.next_move, state=tk.DISABLED)
        self.next_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(toolbar, text="手数:").pack(side=tk.LEFT, padx=(10, 2))
        self.move_var = tk.StringVar(value="0")
        self.move_label = ttk.Label(toolbar, textvariable=self.move_var)
        self.move_label.pack(side=tk.LEFT, padx=2)

        # 创建主内容区域
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 文件信息显示区域
        info_frame = ttk.LabelFrame(main_frame, text="文件信息")
        info_frame.pack(fill=tk.X, pady=(0, 10))

        self.file_label = ttk.Label(info_frame, text="未加载文件")
        self.file_label.pack(anchor=tk.W, padx=5, pady=5)

        # 创建左右分栏
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧：棋盘
        board_frame = ttk.LabelFrame(content_frame, text="棋盘")
        board_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.board_canvas = Canvas(board_frame, width=self.board_width, height=self.board_height, bg='#DEB887', highlightthickness=0)
        self.board_canvas.pack(padx=10, pady=10)
        
        # 绑定鼠标滚轮事件
        self.board_canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.board_canvas.bind("<Button-4>", self.on_mousewheel)  # Linux
        self.board_canvas.bind("<Button-5>", self.on_mousewheel)  # Linux
        
        # 绘制空棋盘
        self.draw_empty_board()

        # 右侧：落子顺序和分支
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # 序列选择
        sequence_frame = ttk.LabelFrame(right_frame, text="变化分支")
        sequence_frame.pack(fill=tk.X, pady=(0, 10))
        
        
        
        
        
        # 分支层次结构显示
        tree_frame = ttk.Frame(sequence_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建树形视图显示真正的分支层次结构
        self.branch_tree = ttk.Treeview(tree_frame, height=8, columns=('comment',), show='tree headings')
        self.branch_tree.heading('#0', text='落子')
        self.branch_tree.heading('comment', text='注释')
        
        self.branch_tree.column('#0', width=180)
        self.branch_tree.column('comment', width=100)
        
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.branch_tree.yview)
        self.branch_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        self.branch_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 设置树形视图样式
        self.branch_tree.tag_configure('current', background='yellow', foreground='black')
        
        self.branch_tree.bind('<<TreeviewSelect>>', self.on_branch_select)
        self.branch_tree.bind('<Button-1>', self.on_branch_click)  # 添加点击事件用于展开/折叠
        self.branch_tree.bind('<Double-Button-1>', self.on_branch_double_click)  # 双击事件
        
        # 落子顺序
        moves_frame = ttk.LabelFrame(right_frame, text="落子顺序")
        moves_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建落子列表和滚动条
        moves_list_frame = ttk.Frame(moves_frame)
        moves_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.moves_listbox = tk.Listbox(moves_list_frame, width=30)
        moves_scrollbar = ttk.Scrollbar(moves_list_frame, orient=tk.VERTICAL, command=self.moves_listbox.yview)
        self.moves_listbox.configure(yscrollcommand=moves_scrollbar.set)
        
        self.moves_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        moves_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.moves_listbox.bind('<<ListboxSelect>>', self.on_move_select)
        
        # 绑定鼠标滚轮事件到落子列表
        self.moves_listbox.bind("<MouseWheel>", self.on_mousewheel)
        self.moves_listbox.bind("<Button-4>", self.on_mousewheel)  # Linux
        self.moves_listbox.bind("<Button-5>", self.on_mousewheel)  # Linux
        
        # 注释显示
        comment_frame = ttk.LabelFrame(right_frame, text="注释")
        comment_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.comment_text = tk.Text(comment_frame, height=6, wrap=tk.WORD)
        comment_scrollbar = ttk.Scrollbar(comment_frame, orient=tk.VERTICAL, command=self.comment_text.yview)
        self.comment_text.configure(yscrollcommand=comment_scrollbar.set)
        
        self.comment_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        comment_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 绑定键盘事件
        self.root.bind("<Left>", lambda e: self.prev_move())
        self.root.bind("<Right>", lambda e: self.next_move())
        self.root.bind("<Up>", lambda e: self.prev_move())
        self.root.bind("<Down>", lambda e: self.next_move())

    def draw_empty_board(self):
        """绘制空棋盘"""
        self.board_canvas.delete("all")
        
        # 绘制棋盘线
        for i in range(self.board_size):
            # 横线
            y = self.board_margin + i * self.cell_size
            self.board_canvas.create_line(
                self.board_margin, y,
                self.board_margin + (self.board_size - 1) * self.cell_size, y,
                fill='black', width=1
            )
            
            # 竖线
            x = self.board_margin + i * self.cell_size
            self.board_canvas.create_line(
                x, self.board_margin,
                x, self.board_margin + (self.board_size - 1) * self.cell_size,
                fill='black', width=1
            )
        
        # 绘制星位
        star_points = []
        if self.board_size == 19:
            star_points = [(3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)]
        elif self.board_size == 13:
            star_points = [(3, 3), (3, 9), (6, 6), (9, 3), (9, 9)]
        elif self.board_size == 9:
            star_points = [(2, 2), (2, 6), (4, 4), (6, 2), (6, 6)]
            
        for x, y in star_points:
            cx = self.board_margin + x * self.cell_size
            cy = self.board_margin + y * self.cell_size
            self.board_canvas.create_oval(cx-3, cy-3, cx+3, cy+3, fill='black')
    
    def draw_stone(self, x, y, color, move_num=0):
        """在棋盘上绘制棋子 - 使用抗锯齿技术"""
        cx = self.board_margin + x * self.cell_size
        cy = self.board_margin + y * self.cell_size
        # 增大棋子半径，使其更饱满
        radius = int(self.cell_size * 0.45)
        
        # 使用多层绘制实现抗锯齿效果
        if color == 'B':
            # 绘制多层黑色实现平滑边缘
            for i in range(3):
                r = radius - i
                if r > 0:
                    # 渐变透明度效果
                    gray_value = 20 + i * 10
                    color_hex = f'#{gray_value:02x}{gray_value:02x}{gray_value:02x}'
                    self.board_canvas.create_oval(
                        cx-r, cy-r, cx+r, cy+r,
                        fill=color_hex, outline=color_hex, tags="stone"
                    )
            # 最内层纯黑色
            self.board_canvas.create_oval(
                cx-radius+2, cy-radius+2, cx+radius-2, cy+radius-2,
                fill='black', outline='black', tags="stone"
            )
        else:
            # 绘制白棋 - 与黑棋相同大小，清晰边界
            self.board_canvas.create_oval(
                cx-radius, cy-radius, cx+radius, cy+radius,
                fill='white', outline='black', width=1, tags="stone"
            )
        
        # 如果有手数，显示手数
        if move_num > 0:
            text_color = 'white' if color == 'B' else 'black'
            # 根据棋子大小动态调整字体
            font_size = max(8, int(self.cell_size * 0.3))
            self.board_canvas.create_text(
                cx, cy-1, text=str(move_num), fill=text_color,  # 向上微调1像素
                font=('Arial', font_size, 'bold'), tags="stone"
            )
    
    def update_board(self):
        """更新棋盘显示"""
        self.board_canvas.delete("stone")
        
        # 如果是初始状态（current_move = -1），只显示初始棋子
        if self.current_move == -1:
            # 绘制所有初始棋子
            for stone in self.initial_stones:
                self.draw_stone(stone['x'], stone['y'], stone['color'], 0)
        else:
            # 首先绘制所有初始棋子
            for stone in self.initial_stones:
                self.draw_stone(stone['x'], stone['y'], stone['color'], 0)
            
            # 然后绘制当前手数及之前的所有棋子
            for i, move in enumerate(self.move_list[:self.current_move+1]):
                self.draw_stone(move['x'], move['y'], move['color'], i + 1)
        
        # 更新分支树的高亮
        self.highlight_current_step()
    
    def on_mousewheel(self, event):
        """鼠标滚轮事件处理"""
        # Windows和MacOS的滚动值不同
        if event.delta:
            # Windows/MacOS
            delta = event.delta / 120
        else:
            # Linux
            delta = -1 if event.num == 5 else 1
        
        # 根据滚动方向前进或后退
        if delta > 0:
            self.prev_move()
        else:
            self.next_move()  # next_move和prev_move方法已经包含了自动切换分支的逻辑
    
    def load_sgf_file(self):
        """加载SGF文件"""
        file_path = filedialog.askopenfilename(
            title="选择SGF文件",
            filetypes=[("SGF files", "*.sgf"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.current_file = file_path
                self.file_label.config(text=f"当前文件: {os.path.basename(file_path)}")

                # 解析SGF文件
                if self.sgf_parser.parse_file(file_path):
                    self.initialize_game_state()
                    self.status_var.set(f"已加载并解析文件: {os.path.basename(file_path)}")
                else:
                    messagebox.showerror("错误", "无法解析SGF文件")

            except Exception as e:
                messagebox.showerror("错误", f"无法加载文件: {str(e)}")
    
    def initialize_game_state(self):
        """初始化游戏状态"""
        tree = self.sgf_parser.get_game_tree()
        
        # 获取全局注释（初始状态注释）
        self.global_comment = tree.properties.get('C', '')
        
        # 获取所有序列
        self.all_sequences = tree.get_all_sequences()
        
        # 更新分支树形显示
        self.update_branch_tree()
        
        # 加载第一个序列
        if self.all_sequences:
            self.current_sequence = 0
            self.load_sequence(0)
    
    def load_sequence(self, sequence_index):
        """加载指定序列"""
        if 0 <= sequence_index < len(self.all_sequences):
            self.current_sequence = sequence_index
            self.current_move = -1  # 设置为-1表示初始状态，还未开始落子
            
            # 清空状态
            self.board_state = {}
            self.move_list = []
            self.initial_stones = []  # 存储初始棋子信息
            self.initial_comment = ""  # 存储初始状态注释
            
            # 从序列的第一个节点获取初始棋子设置和注释
            sequence = self.all_sequences[sequence_index]['nodes']
            if sequence:
                first_node = sequence[0]
                for prop, value in first_node.properties.items():
                    if prop == 'AB':  # 初始黑子
                        # AB属性可能有多个位置：AB[aa][bb][cc]...
                        # 或者单个位置：AB[aa]
                        for i in range(0, len(value), 2):
                            if i+1 < len(value):
                                x = ord(value[i]) - ord('a')
                                y = ord(value[i+1]) - ord('a')
                                self.board_state[(x, y)] = 'B'
                                self.initial_stones.append({'x': x, 'y': y, 'color': 'B'})
                    elif prop == 'AW':  # 初始白子
                        # AW属性可能有多个位置：AW[dd][ee][ff]...
                        # 或者单个位置：AW[dd]
                        for i in range(0, len(value), 2):
                            if i+1 < len(value):
                                x = ord(value[i]) - ord('a')
                                y = ord(value[i+1]) - ord('a')
                                self.board_state[(x, y)] = 'W'
                                self.initial_stones.append({'x': x, 'y': y, 'color': 'W'})
                    elif prop == 'C':  # 初始状态注释
                        self.initial_comment = value
            
            # 加载序列中的落子（从所有节点中提取B/W属性）
            for node in sequence:
                for prop, value in node.properties.items():
                    if prop == 'B':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        comment = node.get_property('C')
                        name = node.get_property('N')
                        self.move_list.append({
                            'x': x, 'y': y, 'color': 'B',
                            'comment': comment if comment else '',
                            'name': name if name else ''
                        })
                    elif prop == 'W':
                        x = ord(value[0]) - ord('a')
                        y = ord(value[1]) - ord('a')
                        comment = node.get_property('C')
                        name = node.get_property('N')
                        self.move_list.append({
                            'x': x, 'y': y, 'color': 'W',
                            'comment': comment if comment else '',
                            'name': name if name else ''
                        })
            
            
            
            # 更新分支树显示
            self.update_branch_tree()
            
            # 更新界面（显示初始状态）
            self.update_moves_list()
            self.update_board()
            self.update_controls()

    def update_branch_tree(self):
        """更新分支层次结构显示 - 显示所有分支的完整结构"""
        # 清空树形视图
        for item in self.branch_tree.get_children():
            self.branch_tree.delete(item)
        
        # 清空分支节点字典
        self.branch_nodes = {}
        
        # 找到主序列
        main_sequence = None
        main_index = -1
        for i, seq_info in enumerate(self.all_sequences):
            if seq_info['is_main']:
                main_sequence = seq_info
                main_index = i
                break
        
        if not main_sequence:
            return
        
        # 获取SGF解析器的原始树结构
        game_tree = self.sgf_parser.get_game_tree()
        
        # 添加根节点（初始状态）
        root_id = self.branch_tree.insert('', 'end', 
                                          text='初始盘面', 
                                          values=(self.initial_comment if hasattr(self, 'initial_comment') else '',),
                                          tags=(f'seq_{main_index}_-1',))
        self.branch_nodes[root_id] = {'sequence_index': main_index, 'move_index': -1}
        
        # 从SGF树的根节点开始递归构建显示树
        self._build_tree_from_sgf_structure(game_tree.root, root_id, [], 0)
        
        # 默认展开根节点和主序列的第一层
        if root_id:
            self.branch_tree.item(root_id, open=True)
            # 展开主序列的几层
            children = self.branch_tree.get_children(root_id)
            if children:
                for i in range(min(3, len(children))):
                    self.branch_tree.item(children[i], open=True)
        
        # 高亮当前步骤
        self.highlight_current_step()
    
    def _build_tree_from_sgf_structure(self, sgf_node, parent_id, path, depth):
        """从SGF树结构递归构建显示树"""
        # 检查当前节点是否有落子信息
        move_info = self._get_move_info_from_node(sgf_node)
        
        # 如果有落子信息，创建节点
        current_node_id = parent_id
        if move_info:
            node_text = f"{move_info['color']} {move_info['coord']}"
            # 根据是否是主分支设置标签
            is_main_branch = len(path) == 0 or (len(path) > 0 and path[-1] == 0)
            node_tag = 'main' if is_main_branch else 'variant'
            
            current_node_id = self.branch_tree.insert(parent_id, 'end',
                                                     text=node_text,
                                                     values=(move_info['comment'],),
                                                     tags=(f'sgf_{depth}_{len(self.branch_tree.get_children())}', node_tag))
            self.branch_nodes[current_node_id] = {'sgf_node': sgf_node, 'depth': depth}
        
        # 递归处理所有子节点
        for i, child_node in enumerate(sgf_node.children):
            # 更新路径信息
            new_path = path + [i]
            self._build_tree_from_sgf_structure(child_node, current_node_id, new_path, depth + 1)
    
    def _get_move_info_from_node(self, node):
        """从节点中提取落子信息"""
        for prop, value in node.properties.items():
            if prop in ['B', 'W']:
                coord = self._format_coordinate(value)
                color = "黑" if prop == 'B' else "白"
                comment = node.get_property('C')
                comment_text = comment[:15] + "..." if comment and len(comment) > 15 else (comment or "")
                return {
                    'color': color,
                    'coord': coord,
                    'comment': comment_text
                }
        return None
    
    
    
    
    
    
    
    
    
    

    

    def highlight_current_step(self):
        """高亮当前步骤 - 实时更新"""
        # 清除所有高亮
        self._clear_all_highlights()
        
        # 查找并高亮当前步骤
        # 尝试使用新的高亮方法，基于branch_nodes字典
        self._highlight_current_step_by_node()
    
    def _highlight_current_step_by_node(self):
        """基于节点信息高亮当前步骤"""
        # 遍历分支树中的所有节点，找到对应当前序列和移动的节点
        def search_and_highlight(items):
            for item in items:
                # 首先检查是否在branch_nodes中有对应信息
                if item in self.branch_nodes:
                    node_info = self.branch_nodes[item]
                    if ('sequence_index' in node_info and 
                        'move_index' in node_info and
                        node_info['sequence_index'] == self.current_sequence and
                        node_info['move_index'] == self.current_move):
                        # 找到匹配的节点，添加高亮
                        tags = self.branch_tree.item(item, 'tags')
                        new_tags = tags + ('current',)
                        self.branch_tree.item(item, tags=new_tags)
                        
                        # 确保节点可见
                        self.branch_tree.see(item)
                        
                        # 展开所有父节点以显示当前步骤
                        parent = self.branch_tree.parent(item)
                        while parent:
                            self.branch_tree.item(parent, open=True)
                            parent = self.branch_tree.parent(parent)
                        
                        return True
                
                # 递归检查子节点
                children = self.branch_tree.get_children(item)
                if children and search_and_highlight(children):
                    return True
            return False
        
        search_and_highlight(self.branch_tree.get_children())
    
    def _clear_all_highlights(self):
        """清除所有高亮"""
        def clear_recursive(items):
            for item in items:
                tags = self.branch_tree.item(item, 'tags')
                new_tags = [tag for tag in tags if tag != 'current']
                self.branch_tree.item(item, tags=new_tags)
                
                # 递归处理子节点
                children = self.branch_tree.get_children(item)
                if children:
                    clear_recursive(children)
        
        clear_recursive(self.branch_tree.get_children())
    
    def _highlight_and_scroll_to(self, target_tag):
        """查找并高亮目标节点，确保可见"""
        def find_and_highlight(items):
            for item in items:
                tags = self.branch_tree.item(item, 'tags')
                if target_tag in tags:
                    # 添加高亮标签，保留其他标签
                    new_tags = tags + ('current',)
                    self.branch_tree.item(item, tags=new_tags)
                    
                    # 确保节点可见
                    self.branch_tree.see(item)
                    
                    # 展开所有父节点以显示当前步骤
                    parent = self.branch_tree.parent(item)
                    while parent:
                        self.branch_tree.item(parent, open=True)
                        parent = self.branch_tree.parent(parent)
                    
                    return True
                
                # 递归检查子节点
                children = self.branch_tree.get_children(item)
                if children and find_and_highlight(children):
                    return True
            return False
        
        find_and_highlight(self.branch_tree.get_children())
    
    def on_branch_click(self, event):
        """分支点击事件 - 处理展开/折叠"""
        # 识别点击位置
        region = self.branch_tree.identify('region', event.x, event.y)
        item = self.branch_tree.identify('item', event.x, event.y)
        
        # 如果点击的是展开/折叠图标区域
        if region == 'tree' and item:
            # 检查是否有子节点
            children = self.branch_tree.get_children(item)
            if children:
                # 切换展开/折叠状态
                current_state = self.branch_tree.item(item, 'open')
                self.branch_tree.item(item, open=not current_state)
    
    def on_branch_double_click(self, event):
        """分支双击事件 - 快速跳转到该节点"""
        item = self.branch_tree.identify('item', event.x, event.y)
        if item:
            # 模拟选择事件
            self.branch_tree.selection_set(item)
            self.on_branch_select(None)
    
    def on_branch_select(self, event):
        """分支选择事件"""
        selection = self.branch_tree.selection()
        if selection:
            item = selection[0]
            tags = self.branch_tree.item(item, 'tags')
            
            # 从标签中提取序列索引和移动索引
            for tag in tags:
                if tag.startswith('seq_'):
                    try:
                        parts = tag.split('_')
                        sequence_index = int(parts[1])
                        move_index = int(parts[2])
                        
                        # 切换到对应的序列和步骤
                        self.sequence_combo.current(sequence_index)
                        self.load_sequence(sequence_index)
                        
                        # 设置到特定步骤
                        if move_index >= -1:
                            self.current_move = move_index
                            self.update_board()
                            self.update_moves_list()
                            self.update_controls()
                        
                        break
                    except:
                        pass

    def _format_coordinate(self, coord):
        """格式化坐标"""
        if len(coord) == 2:
            x = ord(coord[0]) - ord('a') + 1
            y = ord(coord[1]) - ord('a') + 1
            return f"({x},{y})"
        return coord
    
    def update_moves_list(self):
        """更新落子列表"""
        self.moves_listbox.delete(0, tk.END)
        
        # 添加初始状态项
        self.moves_listbox.insert(tk.END, "0. 初始状态")
        
        for i, move in enumerate(self.move_list):
            color = "黑" if move['color'] == 'B' else "白"
            coord = f"({move['x']+1},{move['y']+1})"
            name = f" {move['name']}" if move['name'] else ""
            text = f"{i+1}. {color}{coord}{name}"
            self.moves_listbox.insert(tk.END, text)
        
        # 高亮当前手
        if self.current_move == -1:
            # 初始状态
            self.moves_listbox.selection_set(0)
            self.moves_listbox.see(0)
        elif 0 <= self.current_move < len(self.move_list):
            # 正常状态
            self.moves_listbox.selection_set(self.current_move + 1)  # +1因为第0项是初始状态
            self.moves_listbox.see(self.current_move + 1)
        
        # 更新分支树高亮
        self.highlight_current_step()
    
    def update_controls(self):
        """更新控制按钮状态"""
        has_moves = len(self.move_list) > 0
        
        # 更新按钮状态
        if self.current_move == -1:
            # 初始状态，不能后退，可以前进
            self.prev_btn.config(state=tk.DISABLED)
            self.next_btn.config(state=tk.NORMAL if has_moves else tk.DISABLED)
            self.move_var.set("初始状态")
        else:
            # 正常状态
            self.prev_btn.config(state=tk.NORMAL)
            self.next_btn.config(state=tk.NORMAL if self.current_move < len(self.move_list) - 1 else tk.DISABLED)
            self.move_var.set(str(self.current_move + 1))
        
        # 更新注释
        if self.current_move >= 0 and self.current_move < len(self.move_list):
            comment = self.move_list[self.current_move]['comment']
            self.comment_text.delete(1.0, tk.END)
            self.comment_text.insert(tk.END, comment)
        else:
            # 初始状态，显示初始注释
            self.comment_text.delete(1.0, tk.END)
            if hasattr(self, 'initial_comment') and self.initial_comment:
                # 显示初始状态的注释
                self.comment_text.insert(tk.END, self.initial_comment)
            elif hasattr(self, 'global_comment') and self.global_comment:
                # 如果没有序列级注释，显示全局注释
                self.comment_text.insert(tk.END, self.global_comment)
            elif self.initial_stones:
                # 如果都没有，显示棋子数量信息
                initial_info = f"初始棋子: {len(self.initial_stones)}个\n"
                black_count = sum(1 for stone in self.initial_stones if stone['color'] == 'B')
                white_count = sum(1 for stone in self.initial_stones if stone['color'] == 'W')
                initial_info += f"黑棋: {black_count}个, 白棋: {white_count}个"
                self.comment_text.insert(tk.END, initial_info)
        
        # 更新分支树高亮
        self.highlight_current_step()
    
    
    
    def on_move_select(self, event):
        """落子选择事件"""
        selection = self.moves_listbox.curselection()
        if selection:
            selected_index = selection[0]
            if selected_index == 0:
                # 选择初始状态
                self.current_move = -1
            else:
                # 选择正常落子
                self.current_move = selected_index - 1  # -1因为第0项是初始状态
            self.update_board()
            self.update_controls()
    
    def prev_move(self):
        """上一步"""
        if self.current_move > -1:
            self.current_move -= 1
            self.update_board()
            self.update_moves_list()
            self.update_controls()
        else:
            # 如果已经是初始状态，尝试切换到上一个分支
            self.auto_prev_branch()
    
    def next_move(self):
        """下一步"""
        if self.current_move < len(self.move_list) - 1:
            self.current_move += 1
            self.update_board()
            self.update_moves_list()
            self.update_controls()
        else:
            # 如果已经是最后一步，自动切换到下一个分支
            self.auto_next_branch()
    
    def auto_next_branch(self):
        """自动切换到下一个分支 - 深度优先遍历顺序"""
        if len(self.all_sequences) <= 1:
            return
        
        # 构建深度优先遍历的节点序列
        dfs_nodes = self._get_dfs_node_sequence()
        
        if not dfs_nodes:
            return
        
        # 找到当前节点在DFS序列中的位置
        current_position = -1
        for i, node_info in enumerate(dfs_nodes):
            if (node_info['sequence_index'] == self.current_sequence and 
                node_info['move_index'] == self.current_move):
                current_position = i
                break
        
        if current_position == -1:
            return
        
        # 计算下一个位置
        next_position = (current_position + 1) % len(dfs_nodes)
        
        # 切换到下一个节点
        next_node_info = dfs_nodes[next_position]
        
        # 检查是否需要加载新序列
        if next_node_info['sequence_index'] != self.current_sequence:
            self.load_sequence(next_node_info['sequence_index'])
        
        # 设置当前步骤
        self.current_move = next_node_info['move_index']
        
        # 更新界面
        self.update_board()
        self.update_moves_list()
        self.update_controls()
        
        # 显示状态信息
        if next_node_info['sequence_index'] != self.current_sequence:
            seq_type = "主序列" if self.all_sequences[next_node_info['sequence_index']]['is_main'] else f"变化{next_node_info['sequence_index']}"
            self.status_var.set(f"切换到{seq_type}")
    
    def auto_prev_branch(self):
        """自动切换到上一个分支 - 深度优先遍历顺序"""
        if len(self.all_sequences) <= 1:
            return
        
        # 构建深度优先遍历的节点序列
        dfs_nodes = self._get_dfs_node_sequence()
        
        if not dfs_nodes:
            return
        
        # 找到当前节点在DFS序列中的位置
        current_position = -1
        for i, node_info in enumerate(dfs_nodes):
            if (node_info['sequence_index'] == self.current_sequence and 
                node_info['move_index'] == self.current_move):
                current_position = i
                break
        
        if current_position == -1:
            return
        
        # 计算上一个位置
        prev_position = (current_position - 1) % len(dfs_nodes)
        
        # 切换到上一个节点
        prev_node_info = dfs_nodes[prev_position]
        
        # 检查是否需要加载新序列
        if prev_node_info['sequence_index'] != self.current_sequence:
            self.load_sequence(prev_node_info['sequence_index'])
        
        # 设置当前步骤
        self.current_move = prev_node_info['move_index']
        
        # 更新界面
        self.update_board()
        self.update_moves_list()
        self.update_controls()
        
        # 显示状态信息
        if prev_node_info['sequence_index'] != self.current_sequence:
            seq_type = "主序列" if self.all_sequences[prev_node_info['sequence_index']]['is_main'] else f"变化{prev_node_info['sequence_index']}"
            self.status_var.set(f"切换到{seq_type}")
    
    def _get_dfs_node_sequence(self):
        """获取深度优先遍历的节点序列"""
        sequence = []
        
        # 首先添加初始状态
        sequence.append({
            'sequence_index': 0,  # 初始状态总是在主序列中
            'move_index': -1,     # -1表示初始状态
            'node_id': None
        })
        
        # 从根节点开始深度优先遍历
        root_children = self.branch_tree.get_children()
        if root_children:
            self._dfs_traverse_new(root_children[0], sequence)
        
        return sequence
    
    def _dfs_traverse_new(self, node, sequence):
        """深度优先遍历节点 - 使用新的标签系统"""
        # 添加当前节点到序列
        tags = self.branch_tree.item(node, 'tags')
        node_found = False
        
        # 首先尝试从branch_nodes字典中获取节点信息
        if node in self.branch_nodes:
            node_info = self.branch_nodes[node]
            if 'sequence_index' in node_info and 'move_index' in node_info:
                sequence_index = node_info['sequence_index']
                move_index = node_info['move_index']
                sequence.append({
                    'sequence_index': sequence_index,
                    'move_index': move_index,
                    'node_id': node
                })
                node_found = True
            elif 'sgf_node' in node_info and 'depth' in node_info:
                # 对于SGF节点，我们可能需要不同的处理方式
                # 这里我们使用一个默认的序列索引
                sequence.append({
                    'sequence_index': 0,  # 默认序列索引
                    'move_index': node_info['depth'],  # 使用深度作为移动索引
                    'node_id': node
                })
                node_found = True
        
        # 如果没有在branch_nodes中找到，尝试解析标签
        if not node_found:
            for tag in tags:
                if tag.startswith('sgf_'):
                    try:
                        # 对于sgf_标签，我们尝试使用branch_nodes中的信息
                        if node in self.branch_nodes:
                            node_info = self.branch_nodes[node]
                            # 使用默认值
                            sequence_index = 0
                            move_index = node_info.get('depth', 0) if 'depth' in node_info else 0
                            sequence.append({
                                'sequence_index': sequence_index,
                                'move_index': move_index,
                                'node_id': node
                            })
                        break
                    except:
                        continue
                elif tag.startswith('seq_'):
                    # 兼容旧的标签格式
                    try:
                        parts = tag.split('_')
                        sequence_index = int(parts[1])
                        move_index = int(parts[2])
                        
                        # 验证节点有效性
                        if (0 <= sequence_index < len(self.all_sequences) and 
                            move_index < len(self.all_sequences[sequence_index]['nodes'])):
                            sequence.append({
                                'sequence_index': sequence_index,
                                'move_index': move_index,
                                'node_id': node
                            })
                        break
                    except:
                        continue
        
        # 递归遍历子节点
        children = self.branch_tree.get_children(node)
        for child in children:
            self._dfs_traverse_new(child, sequence)
    
    

    def export_to_pdf(self):
        """导出为PDF"""
        if not self.current_file:
            messagebox.showwarning("警告", "请先加载一个SGF文件")
            return

        # 创建临时PDF文件用于预览
        import tempfile
        temp_dir = tempfile.gettempdir()
        temp_pdf_path = os.path.join(temp_dir, "sgf_preview.pdf")
        
        try:
            # 生成预览PDF
            pdf_exporter = SGFToPDF()
            if pdf_exporter.export_sgf_to_pdf(self.sgf_parser, temp_pdf_path):
                # 显示预览窗口
                self.show_pdf_preview(temp_pdf_path)
            else:
                messagebox.showerror("错误", "生成PDF预览失败")
        except Exception as e:
            messagebox.showerror("错误", f"生成PDF预览失败: {str(e)}")

    def show_pdf_preview(self, pdf_path):
        """显示PDF预览窗口"""
        preview_window = tk.Toplevel(self.root)
        preview_window.title("PDF预览")
        # A4纸比例约为1:1.414，设置窗口大小以适应A4比例
        preview_window.geometry("900x1270")
        
        # 创建框架
        main_frame = ttk.Frame(preview_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 页面信息
        page_info_var = tk.StringVar(value="页面: 1/1")
        page_info = ttk.Label(button_frame, textvariable=page_info_var, font=("Arial", 10))
        page_info.pack(side=tk.LEFT, padx=(10, 20))
        
        # 缩放信息
        zoom_var = tk.StringVar(value="缩放: 75%")
        zoom_info = ttk.Label(button_frame, textvariable=zoom_var, font=("Arial", 10))
        zoom_info.pack(side=tk.LEFT, padx=(0, 20))
        
        # 导航和缩放按钮
        nav_frame = ttk.Frame(button_frame)
        nav_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        # 保存按钮
        def save_pdf():
            save_path = filedialog.asksaveasfilename(
                title="保存PDF文件",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            if save_path:
                try:
                    import shutil
                    shutil.copy2(pdf_path, save_path)
                    messagebox.showinfo("成功", f"PDF已保存到: {save_path}")
                    preview_window.destroy()
                    self.status_var.set(f"已导出PDF: {os.path.basename(save_path)}")
                except Exception as e:
                    messagebox.showerror("错误", f"保存PDF失败: {str(e)}")
        
        ttk.Button(button_frame, text="保存PDF", command=save_pdf).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="取消", command=preview_window.destroy).pack(side=tk.RIGHT)
        
        # PDF预览区域 - 使用Canvas显示图片
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(canvas_frame, bg='white')
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 将PDF转换为图片进行预览
        try:
            from PIL import Image
            import fitz  # PyMuPDF
            
            # 打开PDF文件
            pdf_document = fitz.open(pdf_path)
            total_pages = pdf_document.page_count
            
            # 存储原始页面图片
            original_images = []
            
            # 转换每一页为图片（使用更高分辨率）
            for page_num in range(total_pages):
                page = pdf_document.load_page(page_num)
                # 设置缩放比例以适应屏幕
                pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
                img_data = pix.tobytes("png")
                
                # 从字节数据创建PIL Image
                img = Image.open(io.BytesIO(img_data))
                original_images.append(img)
            
            pdf_document.close()
            
            # 缩放和拖动相关变量
            current_page = [0]
            zoom_level = [0.75]  # 默认75%缩放
            canvas_image = None
            image_position = [0, 0]  # 图片在画布上的位置
            drag_start = [0, 0]  # 拖动起始位置
            
            # 缩放函数
            def zoom_in():
                if zoom_level[0] < 3.0:  # 最大300%
                    zoom_level[0] += 0.25
                    zoom_var.set(f"缩放: {int(zoom_level[0] * 100)}%")
                    show_page(current_page[0])
            
            def zoom_out():
                if zoom_level[0] > 0.25:  # 最小25%
                    zoom_level[0] -= 0.25
                    zoom_var.set(f"缩放: {int(zoom_level[0] * 100)}%")
                    show_page(current_page[0])
            
            def reset_zoom():
                zoom_level[0] = 0.75
                image_position[0] = 0
                image_position[1] = 0
                zoom_var.set(f"缩放: {int(zoom_level[0] * 100)}%")
                show_page(current_page[0])
            
            # 显示页面函数
            def show_page(page_index):
                nonlocal canvas_image
                if 0 <= page_index < len(original_images):
                    # 清除画布
                    canvas.delete("all")
                    
                    # 获取原始图片并缩放
                    original_img = original_images[page_index]
                    new_width = int(original_img.width * zoom_level[0])
                    new_height = int(original_img.height * zoom_level[0])
                    scaled_img = original_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # 创建PhotoImage
                    canvas_image = ImageTk.PhotoImage(scaled_img)
                    
                    # 显示图片（考虑拖动位置）
                    canvas.create_image(image_position[0], image_position[1], 
                                       anchor=tk.NW, image=canvas_image, tags="page_image")
                    
                    # 更新页面信息
                    page_info_var.set(f"页面: {page_index + 1}/{len(original_images)}")
                    
                    # 更新按钮状态
                    prev_btn.config(state=tk.NORMAL if page_index > 0 else tk.DISABLED)
                    next_btn.config(state=tk.NORMAL if page_index < len(original_images) - 1 else tk.DISABLED)
                    
                    # 更新滚动区域
                    canvas.configure(scrollregion=canvas.bbox("all"))
            
            # 导航函数
            def prev_page():
                if current_page[0] > 0:
                    current_page[0] -= 1
                    image_position[0] = 0
                    image_position[1] = 0
                    show_page(current_page[0])
            
            def next_page():
                if current_page[0] < len(original_images) - 1:
                    current_page[0] += 1
                    image_position[0] = 0
                    image_position[1] = 0
                    show_page(current_page[0])
            
            # 鼠标拖动功能
            def on_mouse_down(event):
                drag_start[0] = event.x
                drag_start[1] = event.y
                canvas.config(cursor="fleur")
            
            def on_mouse_drag(event):
                dx = event.x - drag_start[0]
                dy = event.y - drag_start[1]
                image_position[0] += dx
                image_position[1] += dy
                drag_start[0] = event.x
                drag_start[1] = event.y
                show_page(current_page[0])
            
            def on_mouse_up(event):
                canvas.config(cursor="")
            
            # 鼠标滚轮缩放
            def on_mousewheel(event):
                if event.delta > 0:
                    zoom_in()
                else:
                    zoom_out()
            
            # 绑定鼠标事件
            canvas.bind("<Button-1>", on_mouse_down)
            canvas.bind("<B1-Motion>", on_mouse_drag)
            canvas.bind("<ButtonRelease-1>", on_mouse_up)
            canvas.bind("<MouseWheel>", on_mousewheel)
            
            # 添加导航和缩放按钮
            prev_btn = ttk.Button(nav_frame, text="上一页", command=prev_page, state=tk.DISABLED)
            prev_btn.pack(side=tk.LEFT, padx=(0, 5))
            
            next_btn = ttk.Button(nav_frame, text="下一页", command=next_page)
            next_btn.pack(side=tk.LEFT, padx=(0, 5))
            
            zoom_in_btn = ttk.Button(nav_frame, text="放大", command=zoom_in)
            zoom_in_btn.pack(side=tk.LEFT, padx=(0, 5))
            
            zoom_out_btn = ttk.Button(nav_frame, text="缩小", command=zoom_out)
            zoom_out_btn.pack(side=tk.LEFT, padx=(0, 5))
            
            reset_btn = ttk.Button(nav_frame, text="重置", command=reset_zoom)
            reset_btn.pack(side=tk.LEFT)
            
            # 显示第一页
            preview_window.after(100, lambda: show_page(0))
            
        except ImportError:
            # 如果没有安装PyMuPDF，显示提示
            canvas.create_text(400, 300, text="需要安装PyMuPDF库才能预览PDF\n\n请运行: pip install PyMuPDF", 
                               font=("Arial", 14), fill="red", anchor=tk.CENTER)
            
            # 提供替代方案
            def open_external():
                try:
                    import os
                    import subprocess
                    if os.name == 'nt':  # Windows
                        os.startfile(pdf_path)
                    elif os.name == 'posix':  # macOS and Linux
                        subprocess.call(['open', pdf_path])
                except Exception as e:
                    messagebox.showerror("错误", f"无法打开PDF文件: {str(e)}")
            
            open_btn = ttk.Button(canvas_frame, text="使用外部程序打开PDF", command=open_external)
            canvas.create_window(400, 350, window=open_btn, anchor=tk.CENTER)
            
        except Exception as e:
            canvas.create_text(400, 300, text=f"预览失败: {str(e)}", 
                               font=("Arial", 14), fill="red", anchor=tk.CENTER)

def main():
    root = tk.Tk()
    app = SGFViewerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()