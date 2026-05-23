#!/usr/bin/env python3
"""
ReAct Framework Diagram Generator
生成 8 张专业的 ReAct 框架技术图表
"""

from PIL import Image, ImageDraw, ImageFont
import os

# 输出目录
OUTPUT_DIR = "./images/react-diagrams"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 配色方案（科技蓝/灰色系，关键信息用橙色/绿色高亮）
COLORS = {
    'bg': '#FFFFFF',           # 白色背景
    'primary': '#2563EB',      # 科技蓝
    'primary_light': '#DBEAFE', # 浅蓝
    'secondary': '#64748B',    # 灰色
    'secondary_light': '#F1F5F9', # 浅灰
    'highlight_orange': '#F97316',  # 橙色高亮
    'highlight_green': '#22C55E',   # 绿色高亮
    'text_dark': '#1E293B',    # 深色文字
    'text_medium': '#475569',  # 中等文字
    'text_light': '#94A3B8',   # 浅色文字
    'border': '#E2E8F0',       # 边框
    'cot': '#8B5CF6',          # CoT 紫色
    'toolformer': '#06B6D4',   # Toolformer 青色
    'plan_execute': '#EC4899', # Plan-and-Execute 粉色
    'react': '#F97316',        # ReAct 橙色（高亮）
}

# 字体大小配置
FONT_SIZES = {
    'title': 28,
    'heading': 20,
    'body': 16,
    'small': 14,
    'code': 14,
}

def get_font(size, bold=False):
    """获取字体（使用系统字体）"""
    # Windows 系统字体
    font_dir = "C:\Windows\Fonts"
    if bold:
        return ImageFont.truetype(f"{font_dir}\simhei.ttf", size)
    return ImageFont.truetype(f"{font_dir}\simsun.ttc", size)

def create_base_image(width, height, bg_color='white'):
    """创建基础图像"""
    return Image.new('RGB', (width, height), bg_color)

def draw_rounded_rect(draw, x1, y1, x2, y2, radius, fill, outline=None, width=1):
    """绘制圆角矩形"""
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)

def draw_arrow(draw, start, end, color, width=3):
    """绘制箭头"""
    draw.line([start, end], fill=color, width=width)
    # 箭头头部
    arrow_size = 10
    angle = 0
    if end[0] != start[0]:
        angle = -((end[1] - start[1]) / (end[0] - start[0]))
    
    # 简单的箭头头部
    if end[0] > start[0]:  # 向右
        draw.polygon([
            (end[0], end[1]),
            (end[0] - arrow_size, end[1] - arrow_size // 2),
            (end[0] - arrow_size, end[1] + arrow_size // 2)
        ], fill=color)
    elif end[0] < start[0]:  # 向左
        draw.polygon([
            (end[0], end[1]),
            (end[0] + arrow_size, end[1] - arrow_size // 2),
            (end[0] + arrow_size, end[1] + arrow_size // 2)
        ], fill=color)
    elif end[1] > start[1]:  # 向下
        draw.polygon([
            (end[0], end[1]),
            (end[0] - arrow_size // 2, end[1] - arrow_size),
            (end[0] + arrow_size // 2, end[1] - arrow_size)
        ], fill=color)
    else:  # 向上
        draw.polygon([
            (end[0], end[1]),
            (end[0] - arrow_size // 2, end[1] + arrow_size),
            (end[0] + arrow_size // 2, end[1] + arrow_size)
        ], fill=color)

# ==================== 图 1: ReAct 范式对比图 ====================
def generate_figure1():
    """生成图 1：ReAct 范式对比图"""
    width, height = 1400, 800
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 150, 30), "Agent 范式对比", font=font_title, fill=COLORS['text_dark'])
    
    # 四种范式配置
    paradigms = [
        {'name': 'CoT', 'color': COLORS['cot'], 'y': 120, 
         'steps': ['Input', 'Thought₁', 'Thought₂', '...', 'Output'],
         'desc': '纯推理链'},
        {'name': 'Toolformer', 'color': COLORS['toolformer'], 'y': 240,
         'steps': ['Input', '[Tool Call?]', 'Output'],
         'desc': '隐式工具调用'},
        {'name': 'Plan-and-Execute', 'color': COLORS['plan_execute'], 'y': 360,
         'steps': ['Input', 'Plan Generation', 'Execute All Steps', 'Output'],
         'desc': '两阶段'},
        {'name': 'ReAct', 'color': COLORS['react'], 'y': 520,
         'steps': ['Input', 'Thought₁', 'Action₁', 'Observation₁', 'Thought₂', 'Action₂', 'Observation₂', 'Output'],
         'desc': '交替循环（高亮）'},
    ]
    
    # 绘制每种范式
    for i, p in enumerate(paradigms):
        # 范式名称
        draw.text((50, p['y'] - 15), f"{p['name']}", font=font_body, fill=p['color'])
        draw.text((180, p['y'] - 15), f"({p['desc']})", font=font_small, fill=COLORS['text_medium'])
        
        # 绘制步骤框
        x_start = 350
        box_width = 100
        box_height = 40
        gap = 15
        
        for j, step in enumerate(p['steps']):
            x = x_start + j * (box_width + gap)
            y = p['y'] - box_height // 2
            
            # 高亮 ReAct 的 Thought/Action/Observation
            fill_color = p['color'] if p['name'] == 'ReAct' else p['color']
            alpha = 0.2 if step not in ['Thought₁', 'Thought₂', 'Action₁', 'Action₂', 'Observation₁', 'Observation₂'] else 0.3
            
            draw_rounded_rect(draw, x, y, x + box_width, y + box_height, 5, 
                            fill=p['color'] + '33', outline=p['color'], width=2)
            draw.text((x + box_width // 2 - len(step) * 4, y + 12), step, font=font_small, fill=COLORS['text_dark'])
            
            # 绘制箭头
            if j < len(p['steps']) - 1:
                draw_arrow(draw, (x + box_width, y + box_height // 2), 
                          (x + box_width + gap, y + box_height // 2), p['color'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "01_paradigm_comparison.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 1 已生成：{filepath}")
    return filepath

# ==================== 图 2: 问题 - 解决方案映射图 ====================
def generate_figure2():
    """生成图 2：问题 - 解决方案映射图"""
    width, height = 1200, 900
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 200, 30), "传统 Agent 痛点 vs ReAct 解决方案", font=font_title, fill=COLORS['text_dark'])
    
    # 问题 - 解决方案对
    pairs = [
        ('幻觉问题', '外部检索验证', '🎭', '✅'),
        ('知识时效性', '实时工具调用', '⏰', '🔄'),
        ('工具使用能力弱', '推理指导工具选择', '🔧', '🎯'),
        ('决策不透明', '显式推理轨迹', '❓', '📋'),
    ]
    
    # 列标题
    draw.text((200, 100), "传统 Agent 痛点", font=font_body, fill=COLORS['secondary'])
    draw.text((800, 100), "ReAct 解决方案", font=font_body, fill=COLORS['highlight_green'])
    
    # 绘制每对
    for i, (problem, solution, problem_icon, solution_icon) in enumerate(pairs):
        y = 180 + i * 150
        
        # 问题框（左侧）
        draw_rounded_rect(draw, 100, y, 500, y + 100, 10, fill='#FEE2E2', outline='#EF4444', width=2)
        draw.text((150, y + 20), f"{problem_icon} {problem}", font=font_body, fill='#DC2626')
        
        # 解决方案框（右侧）
        draw_rounded_rect(draw, 700, y, 1100, y + 100, 10, fill='#DCFCE7', outline=COLORS['highlight_green'], width=2)
        draw.text((750, y + 20), f"{solution_icon} {solution}", font=font_body, fill=COLORS['highlight_green'])
        
        # 连接箭头
        for j in range(3):
            arrow_y = y + 50 + (j - 1) * 20
            draw_arrow(draw, (500, arrow_y), (700, arrow_y), COLORS['primary'], width=2)
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "02_problem_solution.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 2 已生成：{filepath}")
    return filepath

# ==================== 图 3: ReAct 架构时序图 ====================
def generate_figure3():
    """生成图 3：ReAct 架构时序图"""
    width, height = 1000, 1000
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 150, 20), "ReAct 架构时序图", font=font_title, fill=COLORS['text_dark'])
    
    # 模块位置
    modules = [
        ('User Task', 100),
        ('Thought', 200),
        ('Action', 350),
        ('Observation', 500),
        ('Final Answer', 850),
    ]
    
    # 绘制模块框
    for name, y in modules:
        if name in ['Thought', 'Action', 'Observation']:
            color = COLORS['primary']
            fill = COLORS['primary_light']
        elif name == 'User Task':
            color = COLORS['secondary']
            fill = COLORS['secondary_light']
        else:
            color = COLORS['highlight_green']
            fill = '#DCFCE7'
        
        draw_rounded_rect(draw, 300, y - 25, 700, y + 25, 8, fill=fill, outline=color, width=2)
        draw.text((500 - len(name) * 5, y - 7), name, font=font_body, fill=COLORS['text_dark'])
    
    # 绘制流程箭头
    # User Task → Thought
    draw_arrow(draw, (500, 125), (500, 175), COLORS['primary'], width=3)
    draw.text((510, 140), "输入任务", font=font_small, fill=COLORS['text_medium'])
    
    # Thought → Action
    draw_arrow(draw, (500, 225), (500, 325), COLORS['primary'], width=3)
    draw.text((510, 260), "选择动作", font=font_small, fill=COLORS['text_medium'])
    
    # Action → Observation
    draw_arrow(draw, (500, 375), (500, 475), COLORS['primary'], width=3)
    draw.text((510, 410), "执行并观察", font=font_small, fill=COLORS['text_medium'])
    
    # Observation → Thought (循环)
    draw.line([(500, 525), (500, 575), (200, 575), (200, 175), (300, 175)], fill=COLORS['highlight_orange'], width=3)
    draw_arrow(draw, (290, 175), (300, 175), COLORS['highlight_orange'], width=3)
    draw.text((210, 350), "循环", font=font_small, fill=COLORS['highlight_orange'])
    
    # Thought → Final Answer
    draw_arrow(draw, (500, 525), (500, 825), COLORS['highlight_green'], width=3)
    draw.text((510, 650), "输出答案", font=font_small, fill=COLORS['text_medium'])
    
    # 数据流标注
    draw.text((50, 200), "当前状态\n任务历史", font=font_small, fill=COLORS['text_light'])
    draw.text((50, 350), "工具选择\n参数生成", font=font_small, fill=COLORS['text_light'])
    draw.text((50, 500), "执行结果\n新信息", font=font_small, fill=COLORS['text_light'])
    draw.text((50, 850), "最终响应", font=font_small, fill=COLORS['text_light'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "03_architecture_sequence.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 3 已生成：{filepath}")
    return filepath

# ==================== 图 4: Prompt 结构示例图 ====================
def generate_figure4():
    """生成图 4：Prompt 结构示例图"""
    width, height = 1200, 1000
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_code = get_font(FONT_SIZES['code'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 150, 20), "ReAct Prompt 结构示例", font=font_title, fill=COLORS['text_dark'])
    
    # 各部分配置
    sections = [
        {'title': 'System Prompt', 'y': 80, 'height': 120, 'color': COLORS['primary_light'], 'label': '定义角色和任务'},
        {'title': 'Few-shot Examples', 'y': 220, 'height': 350, 'color': COLORS['secondary_light'], 'label': '2-3 个 Thought-Action-Observation 示例'},
        {'title': 'User Task', 'y': 590, 'height': 120, 'color': COLORS['primary_light'], 'label': '用户输入的任务'},
        {'title': '格式说明', 'y': 730, 'height': 150, 'color': COLORS['secondary_light'], 'label': '输出格式要求'},
    ]
    
    # 绘制各部分
    for section in sections:
        draw_rounded_rect(draw, 100, section['y'], 1100, section['y'] + section['height'], 8, 
                         fill=section['color'], outline=COLORS['primary'], width=2)
        draw.text((120, section['y'] + 15), section['title'], font=font_body, fill=COLORS['primary'])
        draw.text((120, section['y'] + 45), f"// {section['label']}", font=font_small, fill=COLORS['text_medium'])
        
        # 示例代码内容
        code_y = section['y'] + 70
        if section['title'] == 'System Prompt':
            code = "You are a helpful assistant that uses ReAct framework.\nThink step by step and use tools when needed."
        elif section['title'] == 'Few-shot Examples':
            code = "Thought: I need to find...\nAction: search(query='...')\nObservation: Found results...\n---\nThought: Now I can calculate...\nAction: calculate(expression='...')\nObservation: Result is..."
        elif section['title'] == 'User Task':
            code = "Task: 查询 2024 年诺贝尔物理学奖得主的年龄"
        else:
            code = "Format:\nThought: <your reasoning>\nAction: <tool_name>(<params>)\nObservation: <result>\nFinal Answer: <conclusion>"
        
        # 绘制代码背景
        draw_rounded_rect(draw, 140, code_y, 1060, section['y'] + section['height'] - 20, 5, 
                         fill='white', outline=COLORS['border'], width=1)
        
        # 绘制代码文本（简化）
        lines = code.split('\n')
        for i, line in enumerate(lines[:6]):
            draw.text((160, code_y + 10 + i * 22), line, font=font_code, fill=COLORS['text_dark'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "04_prompt_structure.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 4 已生成：{filepath}")
    return filepath

# ==================== 图 5: 代码架构图 ====================
def generate_figure5():
    """生成图 5：代码架构图（UML 类图）"""
    width, height = 1000, 900
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    font_code = get_font(FONT_SIZES['code'])
    
    # 标题
    draw.text((width // 2 - 120, 20), "ReActAgent 类架构图", font=font_title, fill=COLORS['text_dark'])
    
    # ReActAgent 类框
    class_x, class_y = 300, 100
    class_width, class_height = 400, 350
    
    # 类名区域
    draw_rounded_rect(draw, class_x, class_y, class_x + class_width, class_y + 50, 8, 
                     fill=COLORS['primary'], outline=COLORS['primary'], width=2)
    draw.text((class_x + class_width // 2 - 70, class_y + 15), "ReActAgent", font=font_body, fill='white')
    
    # 属性区域
    draw_rounded_rect(draw, class_x, class_y + 50, class_x + class_width, class_y + 150, 8, 
                     fill=COLORS['primary_light'], outline=COLORS['primary'], width=2)
    attrs = [
        "- llm_client: LLMClient",
        "- tools: ToolRegistry",
        "- max_iterations: int",
        "- conversation_history: List[Dict]",
    ]
    for i, attr in enumerate(attrs):
        draw.text((class_x + 20, class_y + 65 + i * 22), attr, font=font_code, fill=COLORS['text_dark'])
    
    # 方法区域
    draw_rounded_rect(draw, class_x, class_y + 150, class_x + class_width, class_y + class_height, 8, 
                     fill='white', outline=COLORS['primary'], width=2)
    methods = [
        "+ generate_thought(context: str) -> str",
        "+ select_action(thought: str) -> Action",
        "+ execute_action(action: Action) -> Observation",
        "+ handle_observation(obs: Observation) -> None",
        "+ run(task: str) -> FinalAnswer",
    ]
    for i, method in enumerate(methods):
        draw.text((class_x + 20, class_y + 165 + i * 28), method, font=font_code, fill=COLORS['text_dark'])
    
    # ToolRegistry 类
    tool_x, tool_y = 50, 500
    draw_rounded_rect(draw, tool_x, tool_y, tool_x + 250, tool_y + 120, 8, 
                     fill=COLORS['secondary_light'], outline=COLORS['secondary'], width=2)
    draw.text((tool_x + 60, tool_y + 20), "ToolRegistry", font=font_body, fill=COLORS['text_dark'])
    draw.text((tool_x + 20, tool_y + 50), "- tools: Dict[str, Tool]", font=font_code, fill=COLORS['text_medium'])
    draw.text((tool_x + 20, tool_y + 75), "+ register(name, tool)", font=font_code, fill=COLORS['text_medium'])
    draw.text((tool_x + 20, tool_y + 100), "+ execute(name, args)", font=font_code, fill=COLORS['text_medium'])
    
    # ExecutionContext 类
    exec_x, exec_y = 700, 500
    draw_rounded_rect(draw, exec_x, exec_y, exec_x + 250, exec_y + 120, 8, 
                     fill=COLORS['secondary_light'], outline=COLORS['secondary'], width=2)
    draw.text((exec_x + 40, exec_y + 20), "ExecutionContext", font=font_body, fill=COLORS['text_dark'])
    draw.text((exec_x + 20, exec_y + 50), "- task: str", font=font_code, fill=COLORS['text_medium'])
    draw.text((exec_x + 20, exec_y + 75), "- history: List", font=font_code, fill=COLORS['text_medium'])
    draw.text((exec_x + 20, exec_y + 100), "- iteration: int", font=font_code, fill=COLORS['text_medium'])
    
    # 关联线（使用实线替代虚线）
    draw.line([(class_x + 200, class_y + class_height), (class_x + 200, 480), (tool_x + 125, 480), (tool_x + 125, tool_y)], 
              fill=COLORS['text_light'], width=2)
    draw.line([(class_x + 200, class_y + class_height), (class_x + 200, 480), (exec_x + 125, 480), (exec_x + 125, exec_y)], 
              fill=COLORS['text_light'], width=2)
    
    # 关联标签
    draw.text((180, 455), "uses", font=font_small, fill=COLORS['text_light'])
    draw.text((750, 455), "manages", font=font_small, fill=COLORS['text_light'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "05_code_architecture.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 5 已生成：{filepath}")
    return filepath

# ==================== 图 6: 执行流程截图 ====================
def generate_figure6():
    """生成图 6：执行流程截图（模拟控制台输出）"""
    width, height = 1200, 900
    img = create_base_image(width, height, bg_color='#1E1E1E')  # 深色终端背景
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_code = get_font(FONT_SIZES['code'])
    
    # 标题
    draw.text((width // 2 - 200, 20), "ReAct 执行流程示例", font=font_title, fill='#FFFFFF')
    
    # 终端窗口背景
    draw_rounded_rect(draw, 50, 70, 1150, 870, 8, fill='#0D1117', outline='#30363D', width=2)
    
    # 终端标题栏
    draw_rounded_rect(draw, 50, 70, 1150, 110, 8, fill='#161B22', outline='#30363D', width=1)
    # 窗口控制按钮
    draw.ellipse([(70, 85), (85, 100)], fill='#FF5F56')
    draw.ellipse([(95, 85), (110, 100)], fill='#FFBD2E')
    draw.ellipse([(120, 85), (135, 100)], fill='#27C93F')
    draw.text((160, 88), "ReAct Agent - Task Execution", font=font_code, fill='#8B949E')
    
    # 任务输入
    y = 140
    draw.text((80, y), "> Task: 查询\"2024 年诺贝尔物理学奖得主年龄\"", font=font_code, fill='#58A6FF')
    
    # Thought-Action-Observation 循环
    cycles = [
        {
            'thought': '我需要先查找 2024 年诺贝尔物理学奖得主是谁',
            'action': "search(query='2024 Nobel Prize Physics winner')",
            'observation': 'Result: John J. Hopfield and Geoffrey E. Hinton won the 2024 Nobel Prize in Physics'
        },
        {
            'thought': '我找到了两位得主，现在需要查询他们的出生年份来计算年龄',
            'action': "search(query='John J. Hopfield birth date')",
            'observation': 'Result: John J. Hopfield was born on July 15, 1933'
        },
        {
            'thought': '现在查询 Geoffrey Hinton 的出生日期',
            'action': "search(query='Geoffrey Hinton birth date')",
            'observation': 'Result: Geoffrey Hinton was born on December 6, 1947'
        },
        {
            'thought': '现在我有了所有信息，可以计算他们的年龄并给出最终答案',
            'action': "calculate(expression='2024-1933, 2024-1947')",
            'observation': 'Result: 91, 77'
        },
    ]
    
    y = 190
    for cycle in cycles:
        # Thought（蓝色）
        draw.text((80, y), f"💭 Thought: {cycle['thought']}", font=font_code, fill='#58A6FF')
        y += 35
        
        # Action（绿色）
        draw.text((80, y), f"🔧 Action: {cycle['action']}", font=font_code, fill='#3FB950')
        y += 35
        
        # Observation（灰色）
        draw.text((80, y), f"📄 Observation: {cycle['observation']}", font=font_code, fill='#8B949E')
        y += 50
    
    # Final Answer
    draw.text((80, y), f"✅ Final Answer: 2024 年诺贝尔物理学奖得主 John J. Hopfield 91 岁，Geoffrey Hinton 77 岁", 
              font=font_code, fill='#F97316')
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "06_execution_flow.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 6 已生成：{filepath}")
    return filepath

# ==================== 图 7: 应用场景矩阵图 ====================
def generate_figure7():
    """生成图 7：应用场景矩阵图"""
    width, height = 1000, 900
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 150, 30), "ReAct 应用场景矩阵", font=font_title, fill=COLORS['text_dark'])
    
    # 坐标轴
    margin = 100
    matrix_size = 600
    center_x = width // 2
    center_y = height // 2 + 50
    
    # X 轴（自动化程度）
    draw.line([(margin, center_y), (width - margin, center_y)], fill=COLORS['text_medium'], width=2)
    draw.text((width - margin - 100, center_y + 20), "自动化程度 →", font=font_body, fill=COLORS['text_dark'])
    draw.text((margin, center_y + 20), "低", font=font_small, fill=COLORS['text_light'])
    draw.text((width - margin - 30, center_y + 20), "高", font=font_small, fill=COLORS['text_light'])
    
    # Y 轴（任务复杂度）
    draw.line([(center_x, margin), (center_x, height - margin)], fill=COLORS['text_medium'], width=2)
    draw.text((margin, margin - 20), "任务复杂度", font=font_body, fill=COLORS['text_dark'])
    draw.text((center_x - 10, margin - 30), "高", font=font_small, fill=COLORS['text_light'])
    draw.text((center_x - 10, height - margin), "低", font=font_small, fill=COLORS['text_light'])
    
    # 四个象限
    quadrants = [
        {'x': center_x, 'y': margin, 'w': 280, 'h': 280, 
         'title': '智能问答', 'icon': '💬', 'desc': '高复杂度\n中自动化', 'color': COLORS['primary_light']},
        {'x': center_x, 'y': center_y, 'w': 280, 'h': 280, 
         'title': '代码辅助', 'icon': '💻', 'desc': '高复杂度\n高自动化', 'color': COLORS['secondary_light']},
        {'x': margin, 'y': margin, 'w': 280, 'h': 280, 
         'title': '数据分析', 'icon': '📊', 'desc': '中复杂度\n中自动化', 'color': COLORS['secondary_light']},
        {'x': margin, 'y': center_y, 'w': 280, 'h': 280, 
         'title': '自动化任务', 'icon': '⚙️', 'desc': '中复杂度\n高自动化', 'color': COLORS['primary_light']},
    ]
    
    # 绘制象限
    for q in quadrants:
        draw_rounded_rect(draw, q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'], 10, 
                         fill=q['color'], outline=COLORS['primary'], width=2)
        draw.text((q['x'] + q['w'] // 2 - 40, q['y'] + 60), q['icon'], font=font_body, fill=COLORS['primary'])
        draw.text((q['x'] + q['w'] // 2 - 40, q['y'] + 100), q['title'], font=font_body, fill=COLORS['text_dark'])
        for i, line in enumerate(q['desc'].split('\n')):
            draw.text((q['x'] + q['w'] // 2 - 35, q['y'] + 140 + i * 20), line, font=font_small, fill=COLORS['text_medium'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "07_application_matrix.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 7 已生成：{filepath}")
    return filepath

# ==================== 图 8: 企业部署架构图 ====================
def generate_figure8():
    """生成图 8：企业部署架构图"""
    width, height = 1200, 1000
    img = create_base_image(width, height)
    draw = ImageDraw.Draw(img)
    font_title = get_font(FONT_SIZES['title'], bold=True)
    font_body = get_font(FONT_SIZES['body'])
    font_small = get_font(FONT_SIZES['small'])
    
    # 标题
    draw.text((width // 2 - 180, 20), "ReAct Agent 企业部署架构", font=font_title, fill=COLORS['text_dark'])
    
    # 层级配置
    layers = [
        {'name': '用户界面', 'items': ['Web 应用', '移动 App', 'API 客户端'], 'y': 100, 'color': COLORS['primary_light']},
        {'name': 'API Gateway', 'items': ['认证', '限流', '日志'], 'y': 250, 'color': COLORS['secondary_light']},
        {'name': 'ReAct Agent Core', 'items': ['Thought 引擎', 'Action 引擎', 'Observation 处理'], 'y': 400, 'color': COLORS['primary_light']},
        {'name': '工具层', 'items': ['内部 API', '外部服务', '数据库', '知识库'], 'y': 600, 'color': COLORS['secondary_light']},
    ]
    
    # 绘制各层
    for layer in layers:
        # 层背景
        draw_rounded_rect(draw, 150, layer['y'], 950, layer['y'] + 100, 8, 
                         fill=layer['color'], outline=COLORS['primary'], width=2)
        
        # 层名称
        draw.text((180, layer['y'] + 15), layer['name'], font=font_body, fill=COLORS['primary'])
        
        # 层内项目
        for i, item in enumerate(layer['items']):
            item_x = 350 + i * 140
            draw_rounded_rect(draw, item_x, layer['y'] + 40, item_x + 120, layer['y'] + 85, 5, 
                             fill='white', outline=COLORS['border'], width=1)
            draw.text((item_x + 60 - len(item) * 4, layer['y'] + 55), item, font=font_small, fill=COLORS['text_dark'])
        
        # 向下箭头
        if layer['y'] < 550:
            draw_arrow(draw, (width // 2, layer['y'] + 100), (width // 2, layer['y'] + 130), COLORS['primary'], width=3)
    
    # 监控系统（侧边）
    monitor_x = 980
    draw_rounded_rect(draw, monitor_x, 250, 1150, 650, 8, 
                     fill='#FEF3C7', outline='#F59E0B', width=2)
    draw.text((monitor_x + 50, 270), "监控系统", font=font_body, fill='#D97706')
    
    monitor_items = ['📝 日志收集', '📈 指标监控', '🔔 告警通知']
    for i, item in enumerate(monitor_items):
        draw.text((monitor_x + 30, 320 + i * 50), item, font=font_small, fill=COLORS['text_dark'])
    
    # 监控连接线（使用实线替代虚线）
    for layer_y in [300, 450, 650]:
        draw.line([(970, layer_y), (monitor_x, layer_y)], fill=COLORS['highlight_orange'], width=2)
    
    # 数据流标注
    draw.text((50, 350), "请求", font=font_small, fill=COLORS['text_light'])
    draw.text((50, 500), "任务分发", font=font_small, fill=COLORS['text_light'])
    draw.text((50, 700), "工具调用", font=font_small, fill=COLORS['text_light'])
    
    # 保存
    filepath = os.path.join(OUTPUT_DIR, "08_enterprise_deployment.png")
    img.save(filepath, 'PNG', dpi=(150, 150))
    print(f"[OK] 图 8 已生成：{filepath}")
    return filepath

# ==================== 主程序 ====================
if __name__ == "__main__":
    print("=" * 60)
    print("ReAct 框架配图生成器")
    print("=" * 60)
    
    try:
        # 生成所有 8 张图
        figures = [
            generate_figure1(),
            generate_figure2(),
            generate_figure3(),
            generate_figure4(),
            generate_figure5(),
            generate_figure6(),
            generate_figure7(),
            generate_figure8(),
        ]
        
        print("\n" + "=" * 60)
        print("[SUCCESS] 所有图片生成完成！")
        print("=" * 60)
        print("\n图片列表：")
        for i, fig in enumerate(figures, 1):
            print(f"  图{i}: {fig}")
        
        print("\nMarkdown 插入语法：")
        for i, fig in enumerate(figures, 1):
            filename = os.path.basename(fig)
            print(f"  ![图{i}]({filename})")
            
    except Exception as e:
        print(f"[ERROR] 生成失败：{e}")
        import traceback
        traceback.print_exc()
