#!/usr/bin/env python3
"""
PlanAndTool Architecture Diagram Generator
Generates a professional layered architecture diagram
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Configuration
WIDTH = 1200
HEIGHT = 900
OUTPUT_PATH = r"C:\Users\admin\.openclaw\workspace-leader\planandtool-architecture.png"

# Color scheme (tech blue/gray)
COLORS = {
    'bg': '#F8F9FA',
    'layer_ui': '#4A90E2',
    'layer_planner': '#5BA3F0',
    'layer_executor': '#6FB8FF',
    'layer_registry': '#89C9FF',
    'layer_state': '#A8D8FF',
    'text_light': '#FFFFFF',
    'text_dark': '#2C3E50',
    'arrow': '#7F8C8D',
    'box_border': '#34495E',
}

# Layer definitions
LAYERS = [
    {
        'name': 'User Interface Layer',
        'subtitle': '自然语言指令输入/输出',
        'components': ['Natural Language Input', 'Natural Language Output'],
        'color': COLORS['layer_ui'],
        'y_start': 80,
        'height': 120,
    },
    {
        'name': 'Planner Layer',
        'subtitle': '任务规划与依赖分析',
        'components': ['LLM Core', 'Task Parser', 'Dependency Graph Builder'],
        'color': COLORS['layer_planner'],
        'y_start': 240,
        'height': 120,
    },
    {
        'name': 'Executor Layer',
        'subtitle': '任务执行与结果聚合',
        'components': ['Scheduler', 'Tool Caller', 'Result Aggregator'],
        'color': COLORS['layer_executor'],
        'y_start': 400,
        'height': 120,
    },
    {
        'name': 'Tool Registry Layer',
        'subtitle': '工具注册与路由',
        'components': ['Tool Metadata', 'Param Validator', 'Call Router'],
        'color': COLORS['layer_registry'],
        'y_start': 560,
        'height': 120,
    },
    {
        'name': 'State Manager Layer',
        'subtitle': '状态管理与版本控制',
        'components': ['GlobalState', 'Checkpoint', 'Version Control'],
        'color': COLORS['layer_state'],
        'y_start': 720,
        'height': 120,
    },
]

def get_font(size, bold=False):
    """Get font for drawing"""
    # Try to use system fonts
    font_paths = [
        f"C:\\Windows\\Fonts\\arial.ttf",
        f"C:\\Windows\\Fonts\\segoeui.ttf",
        f"C:\\Windows\\Fonts\\msyh.ttc",  # Microsoft YaHei
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    
    # Fallback to default
    return ImageFont.load_default()

def draw_rounded_rect(draw, x1, y1, x2, y2, radius, fill, outline=None):
    """Draw a rounded rectangle"""
    # Main rectangle
    draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill, outline=outline)
    draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill, outline=outline)
    
    # Corners
    draw.pieslice([x1, y1, x1 + 2*radius, y1 + 2*radius], 180, 270, fill=fill, outline=outline)
    draw.pieslice([x2 - 2*radius, y1, x2, y1 + 2*radius], 270, 360, fill=fill, outline=outline)
    draw.pieslice([x1, y2 - 2*radius, x1 + 2*radius, y2], 90, 180, fill=fill, outline=outline)
    draw.pieslice([x2 - 2*radius, y2 - 2*radius, x2, y2], 0, 90, fill=fill, outline=outline)

def draw_arrow(draw, x1, y1, x2, y2, color=COLORS['arrow'], width=3):
    """Draw an arrow from (x1, y1) to (x2, y2)"""
    draw.line([x1, y1, x2, y2], fill=color, width=width)
    
    # Arrow head
    head_size = 12
    angle = 0
    if x2 != x1:
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
    
    # Only draw arrow head if there's enough space
    if abs(y2 - y1) > head_size:
        arrow_y = y2 - 5
        draw.polygon([
            (x2, arrow_y),
            (x2 - head_size//2, arrow_y - head_size),
            (x2 + head_size//2, arrow_y - head_size),
        ], fill=color)

def generate_diagram():
    """Generate the architecture diagram"""
    # Create image
    img = Image.new('RGB', (WIDTH, HEIGHT), COLORS['bg'])
    draw = ImageDraw.Draw(img)
    
    # Title
    title_font = get_font(36, bold=True)
    subtitle_font = get_font(18)
    
    title = "PlanAndTool Architecture"
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (WIDTH - title_width) // 2
    
    draw.text((title_x, 20), title, fill=COLORS['text_dark'], font=title_font)
    
    # Draw layers
    layer_fonts = {
        'title': get_font(20, bold=True),
        'subtitle': get_font(14),
        'component': get_font(14),
    }
    
    for i, layer in enumerate(LAYERS):
        x1 = 100
        x2 = WIDTH - 100
        y1 = layer['y_start']
        y2 = y1 + layer['height']
        
        # Draw layer background with rounded corners
        draw_rounded_rect(draw, x1, y1, x2, y2, 10, layer['color'], COLORS['box_border'])
        
        # Layer name
        name_x = x1 + 20
        draw.text((name_x, y1 + 15), layer['name'], fill=COLORS['text_light'], font=layer_fonts['title'])
        
        # Subtitle
        draw.text((name_x, y1 + 45), layer['subtitle'], fill=COLORS['text_light'], font=layer_fonts['subtitle'])
        
        # Components (boxes inside layer)
        num_components = len(layer['components'])
        comp_width = (x2 - x1 - 40 - (num_components - 1) * 20) // num_components
        comp_height = 50
        comp_y = y1 + 70
        
        for j, comp in enumerate(layer['components']):
            comp_x1 = x1 + 20 + j * (comp_width + 20)
            comp_x2 = comp_x1 + comp_width
            comp_y1 = comp_y
            comp_y2 = comp_y + comp_height
            
            # Component box
            draw_rounded_rect(draw, comp_x1, comp_y1, comp_x2, comp_y2, 5, 'white', COLORS['box_border'])
            
            # Component text
            text_bbox = draw.textbbox((0, 0), comp, font=layer_fonts['component'])
            text_width = text_bbox[2] - text_bbox[0]
            text_x = comp_x1 + (comp_width - text_width) // 2
            text_y = comp_y1 + (comp_height - 16) // 2
            
            draw.text((text_x, text_y), comp, fill=COLORS['text_dark'], font=layer_fonts['component'])
        
        # Draw arrow to next layer (except last)
        if i < len(LAYERS) - 1:
            arrow_x = WIDTH // 2
            arrow_y1 = y2 + 5
            arrow_y2 = LAYERS[i + 1]['y_start'] - 5
            draw_arrow(draw, arrow_x, arrow_y1, arrow_x, arrow_y2)
    
    # Add flow arrows between components in same layer
    for layer in LAYERS[1:]:  # Skip UI layer
        num_components = len(layer['components'])
        if num_components > 1:
            comp_width = 180
            comp_y = layer['y_start'] + 95
            for j in range(num_components - 1):
                x1 = 120 + j * (comp_width + 20) + comp_width + 10
                x2 = x1 + 15
                draw_arrow(draw, x1, comp_y, x2, comp_y)
    
    # Save image
    img.save(OUTPUT_PATH, 'PNG', dpi=(300, 300))
    print(f"Architecture diagram saved to: {OUTPUT_PATH}")
    return OUTPUT_PATH

if __name__ == '__main__':
    generate_diagram()
