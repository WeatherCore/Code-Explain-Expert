"""Shared palette, type scale, and lightweight chrome for the promo deck."""
from pathlib import Path
import sys
SKILL_DIR = Path(r'D:\Codex\config\.codex\skills\PPT-master')
if str(SKILL_DIR / 'scripts') not in sys.path:
    sys.path.insert(0, str(SKILL_DIR / 'scripts'))
from svg_slide import Grid, Rect, Slide
PROJECT = Path(__file__).resolve().parents[1]
W, H = 1280, 720
INK = '#102A43'
MUTED = '#4F6578'
BLUE = '#1F4E8C'
AMBER = '#8A5A12'
TEAL = '#256B5A'
PAPER = '#F7F5EE'
PANEL = '#EEF3F8'
CARD = '#FFFFFF'
LINE = '#D6DEE6'
SOFT_BLUE = '#E6EEF7'
SOFT_GOLD = '#F4E8D4'
SOFT_TEAL = '#E4F1EB'
SANS = 'Microsoft YaHei'
SERIF = 'Cambria'
MONO = 'Consolas'
KICKER = 17
TITLE = 42
BODY = 20
SMALL = 16
SOURCE = 13
GRID = Grid(W, H, margin_x=64, margin_y=48, cols=12, gutter=20)
def new_slide(role='content', bg=PAPER):
    return Slide(W, H, project_path=PROJECT, role=role, lang='zh-CN', bg=bg, font=SANS)
def chrome(s, page, section, dark=False):
    fg = '#FFFFFF' if dark else INK
    sub = '#D7E3EF' if dark else MUTED
    with s.group('chrome', role='footer') as cg:
        cg.rect(64, 43, 18, 3, fill='#F4D28A' if dark else BLUE)
        cg.text(92, 32, 620, f'CODE-EXPLAIN-EXPERT  /  {section}', size=13, color=sub, font=MONO, weight='bold', letter_spacing=0.8)
        cg.rule(64, 676, 1216, 676, stroke='#36506A' if dark else LINE, width=1)
        cg.text(64, 686, 780, 'v4.0 发布目录 · 现行文档标记 v4.1 内容', size=14, color=sub)
        cg.text(1216, 684, 120, f'{page:02d} / 16', size=14, color=fg, font=MONO, weight='bold', align='end')
def eyebrow(g, x, y, label, color=BLUE, w=640):
    g.text(x, y, w, label, size=KICKER, color=color, font=MONO, weight='bold', letter_spacing=0.8)
def headline(g, x, y, w, text, size=TITLE, color=INK, leading=1.18):
    return g.text(x, y, w, text, size=size, color=color, weight='bold', leading=leading)
def source_line(s, text, y=638, dark=False):
    with s.group('source', role='footer') as g:
        g.text(64, y, 1150, text, size=14, color='#C7D4E0' if dark else MUTED)
