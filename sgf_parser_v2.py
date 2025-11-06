"""
SGF (Smart Game Format) 解析器
专门用于解析围棋棋谱文件
"""

import re

class SGFNode:
    """SGF节点类"""
    def __init__(self, properties=None):
        self.properties = properties or {}  # 节点属性字典
        self.children = []  # 子节点列表
        self.parent = None  # 父节点引用

    def add_child(self, child_node):
        """添加子节点"""
        child_node.parent = self
        self.children.append(child_node)

    def get_property(self, prop_name):
        """获取属性值"""
        return self.properties.get(prop_name)

class SGFGameTree:
    """SGF游戏树"""
    def __init__(self):
        self.root = SGFNode()  # 根节点
        self.properties = {}   # 全局属性

    def get_main_sequence(self):
        """获取主序列（主分支）"""
        sequence = []
        current = self.root

        while current.children:
            current = current.children[0]  # 总是选择第一个子节点（主分支）
            sequence.append(current)

        return sequence

    def get_all_sequences(self):
        """获取所有序列（主序列和所有变体）"""
        sequences = []

        def collect_sequences(node, path, is_main=True):
            # 如果当前节点有属性，则添加到路径中
            if node.properties:
                path = path + [node]

            # 如果没有子节点，说明到达叶子节点
            if not node.children:
                sequences.append({
                    'nodes': path,
                    'is_main': is_main
                })
                return

            # 递归处理所有子节点
            for i, child in enumerate(node.children):
                # 第一个子节点被认为是主分支，其余为变体
                collect_sequences(child, path, is_main and (i == 0))

        collect_sequences(self.root, [])
        return sequences

class SGFParser:
    """SGF解析器"""

    def __init__(self):
        self.tree = SGFGameTree()

    def parse_file(self, file_path):
        """从文件解析SGF"""
        try:
            # 尝试多种编码方式
            encodings = ['utf-8', 'gb2312', 'gbk', 'gb18030', 'utf-8-sig', 'latin1']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    # 如果成功读取，检查是否包含有意义的内容
                    if content and '(' in content and ';' in content:
                        break
                except (UnicodeDecodeError, UnicodeError):
                    continue
            
            if content is None:
                # 最后尝试使用错误忽略模式
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            
            # 确保内容是UTF-8格式
            if isinstance(content, str):
                try:
                    # 尝试检测并修复可能的编码问题
                    content = content.encode('utf-8', errors='ignore').decode('utf-8')
                except:
                    pass
            
            return self.parse_content(content)
        except Exception as e:
            print(f"解析文件时出错: {e}")
            return False

    def parse_content(self, content):
        """解析SGF内容"""
        try:
            # 预处理：移除注释和多余空白（但保留结构）
            content = self._preprocess_content(content)

            # 解析游戏树
            self._parse_game_tree(content)

            return True
        except Exception as e:
            print(f"解析内容时出错: {e}")
            return False

    def _preprocess_content(self, content):
        """预处理SGF内容"""
        # 移除行注释（以#开头的行）
        lines = content.split('\n')
        filtered_lines = [line for line in lines if not line.strip().startswith('#')]
        content = '\n'.join(filtered_lines)

        return content

    def _parse_game_tree(self, content):
        """解析游戏树结构"""
        # 查找第一个游戏树的开始位置
        tree_start = content.find('(')
        if tree_start == -1:
            raise ValueError("未找到有效的游戏树")

        # 解析游戏树
        self._parse_tree_recursive(content[tree_start:], self.tree.root)

        # 提取全局属性（在第一个(之前的部分）
        header_content = content[:tree_start]
        self._extract_properties(header_content, self.tree.properties)

    def _parse_tree_recursive(self, content, parent_node):
        """递归解析游戏树"""
        # 移除开头的(
        if content.startswith('('):
            content = content[1:]

        i = 0
        current_node = None

        while i < len(content):
            char = content[i]

            if char == ';':
                # 新节点开始
                # 查找节点结束位置（下一个;或)或(）
                node_end = len(content)
                for j in range(i + 1, len(content)):
                    if content[j] in [';', '(', ')']:
                        node_end = j
                        break

                # 提取节点内容
                node_content = content[i+1:node_end]

                # 创建新节点
                node = SGFNode()
                self._extract_properties(node_content, node.properties)

                # 添加到父节点
                if current_node is None:
                    # 第一个节点
                    parent_node.add_child(node)
                    current_node = node
                else:
                    # 后续节点作为当前节点的子节点
                    current_node.add_child(node)
                    current_node = node

                i = node_end
            elif char == '(':
                # 新的子树开始
                if current_node is None:
                    current_node = parent_node

                # 查找匹配的)
                paren_count = 1
                j = i + 1
                while j < len(content) and paren_count > 0:
                    if content[j] == '(':
                        paren_count += 1
                    elif content[j] == ')':
                        paren_count -= 1
                    j += 1

                # 递归解析子树
                subtree_content = content[i:j]
                self._parse_tree_recursive(subtree_content, current_node)

                i = j
            elif char == ')':
                # 当前树结束
                break
            else:
                i += 1

    def _extract_properties(self, content, properties_dict):
        """从节点内容中提取属性 - 修复版本，支持跨行AB和AW"""
        # 使用更准确的方法解析，特别是处理AB和AW属性
        i = 0
        while i < len(content):
            # 查找属性名（大写字母）
            if content[i].isupper():
                prop_name = ''
                while i < len(content) and content[i].isupper() and len(prop_name) < 3:
                    prop_name += content[i]
                    i += 1
                
                # 查找所有属性值
                values = []
                while i < len(content) and content[i] == '[':
                    i += 1  # 跳过 '['
                    value = ''
                    while i < len(content) and content[i] != ']':
                        value += content[i]
                        i += 1
                    i += 1  # 跳过 ']'
                    values.append(value)
                
                # 存储属性
                if values:
                    if prop_name in ['AB', 'AW']:
                        # 对于AB和AW，需要累积所有值，而不是覆盖
                        existing_values = properties_dict.get(prop_name, '')
                        properties_dict[prop_name] = existing_values + ''.join(values)
                    else:
                        # 其他属性只取第一个值
                        if prop_name not in properties_dict:
                            properties_dict[prop_name] = values[0]
            else:
                i += 1
        
        # 特殊处理：处理跨行的AB和AW属性
        # 有些SGF文件中，AB和AW可能跨行，如：
        # AB[qr][rq][pq][pp]
        # [dp][fq][fp][co]AW[nk][ol]
        # [rp][so][hq][rl]
        for prop_name in ['AB', 'AW']:
            # 查找prop_name在内容中的所有位置
            prop_positions = []
            start = 0
            while True:
                pos = content.find(prop_name, start)
                if pos == -1:
                    break
                prop_positions.append(pos)
                start = pos + 1
            
            # 对于每个prop_name位置，收集后续的所有[xx]直到遇到其他大写字母
            all_coords = []
            for pos in prop_positions:
                i = pos + len(prop_name)
                while i < len(content):
                    if content[i] == '[':
                        # 找到坐标开始
                        i += 1
                        coord = ''
                        while i < len(content) and content[i] != ']':
                            coord += content[i]
                            i += 1
                        i += 1  # 跳过']'
                        
                        # 检查是否是有效的坐标
                        if len(coord) == 2 and 'a' <= coord[0] <= 's' and 'a' <= coord[1] <= 's':
                            all_coords.append(coord)
                    elif content[i].isupper() and content[i:i+2] != prop_name:
                        # 遇到其他属性，停止
                        break
                    else:
                        i += 1
            
            # 更新属性值
            if all_coords:
                existing_values = properties_dict.get(prop_name, '')
                for coord in all_coords:
                    if coord not in existing_values:
                        existing_values += coord
                
                properties_dict[prop_name] = existing_values

    def get_game_tree(self):
        """获取解析后的游戏树"""
        return self.tree

    def get_formatted_output(self):
        """获取格式化的输出"""
        tree = self.tree
        result = []

        # 输出全局属性
        result.append("=== SGF全局属性 ===")
        for key, value in tree.properties.items():
            result.append(f"{key}: {value}")

        # 获取所有序列
        sequences = tree.get_all_sequences()

        # 输出主序列
        result.append("\n=== 主序列 ===")
        main_seq = tree.get_main_sequence()
        for i, node in enumerate(main_seq):
            result.append(f"第{i+1}手:")
            for prop, value in node.properties.items():
                if prop == 'B':
                    result.append(f"  黑棋: {self._format_coordinate(value)}")
                elif prop == 'W':
                    result.append(f"  白棋: {self._format_coordinate(value)}")
                elif prop == 'C':
                    result.append(f"  注释: {value}")
                else:
                    result.append(f"  {prop}: {value}")

        # 输出所有序列（包括变体）
        result.append("\n=== 所有序列 ===")
        for i, seq_info in enumerate(sequences):
            seq_type = "主序列" if seq_info['is_main'] else "变体"
            result.append(f"\n序列 {i+1} ({seq_type}):")

            for j, node in enumerate(seq_info['nodes']):
                if node.properties:
                    result.append(f"  节点 {j+1}:")
                    for prop, value in node.properties.items():
                        if prop == 'B':
                            result.append(f"    黑棋: {self._format_coordinate(value)}")
                        elif prop == 'W':
                            result.append(f"    白棋: {self._format_coordinate(value)}")
                        elif prop == 'C':
                            result.append(f"    注释: {value}")
                        elif prop == 'N':
                            result.append(f"    名称: {value}")
                        elif prop == 'LB':
                            result.append(f"    标记: {value}")
                        else:
                            result.append(f"    {prop}: {value}")

        return "\n".join(result)

    def _format_coordinate(self, coord):
        """格式化坐标"""
        if len(coord) == 2:
            # SGF坐标是字母形式，转换为常规坐标
            x = ord(coord[0]) - ord('a') + 1
            y = ord(coord[1]) - ord('a') + 1
            return f"({x},{y})"
        return coord

# 测试代码
if __name__ == "__main__":
    parser = SGFParser()

    # 示例SGF内容
    sample_sgf = """
    (;GM[1]FF[4]CA[UTF-8]AP[CGoban:3]ST[2]
    RU[Japanese]SZ[19]KM[6.50]TM[1800]OT[3x30 byo-yomi]
    MN[1]PL[B]PW[White]PB[Black]WR[2k]BR[5k]
    C[示例棋谱]
    ;B[aa]C[黑棋第一手]
    ;W[sa]C[白棋应手]
    (;B[dd]C[变化1])
    (;B[qq]C[变化2]
    ;W[pp]C[白棋应对]))
    """

    if parser.parse_content(sample_sgf):
        print(parser.get_formatted_output())
    else:
        print("解析失败")
