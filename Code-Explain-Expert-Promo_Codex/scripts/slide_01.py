import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('cover')
with s.group('cover-title') as g:
    g.icon('tabler-outline/map', 74, 78, size=38, fill=BLUE)
    g.text(126, 82, 520, 'CODE-EXPLAIN-EXPERT', size=18, color=BLUE, font=MONO, weight='bold', letter_spacing=1.2)
    g.text(68, 150, 720, '让陌生代码库', size=58, color=INK, weight='bold', leading=1.12)
    g.text(68, 236, 800, '先给你一张地图', size=80, color=INK, weight='bold', leading=1.08)
    g.text(70, 378, 660, '先宏观 · 后微观 · 只加注释 · 不改逻辑', size=26, color=INK)
    g.rule(70, 444, 618, 444, stroke=BLUE, width=4)
    g.text(70, 466, 620, '为大型项目而生的 AI 代码解读 Skill', size=22, color=MUTED)
with s.group('cover-art') as g:
    g.rect(742, 84, 474, 534, rx=0, fill=PANEL, stroke='#B8CBDE', stroke_width=1.5)
    g.text(770, 112, 400, '一本带地图和批注的书', size=17, color=BLUE, font=SERIF, italic=True)
    g.line(770, 148, 1186, 148, stroke='#B8CBDE', width=1)
    for i, (n, label, sub, c, fillc) in enumerate([
        ('01', '骨架勘察', '签名 · import · 依赖边', BLUE, CARD),
        ('02', '逐文件清单', '四层分级 · 自检题 · 可打勾', BLUE, CARD),
        ('03', '意图级注释', '为什么存在 · 有什么坑', AMBER, CARD),
        ('04', '交付验收', '全量覆盖 · 零逻辑改动', TEAL, CARD),
    ]):
        y0 = 174 + i * 100
        g.rect(770, y0, 416, 78, rx=0, fill=fillc, stroke='#C8D6E4', stroke_width=1)
        g.rect(770, y0, 6, 78, rx=0, fill=c)
        g.text(794, y0 + 13, 44, n, size=25, color=c, font=MONO, weight='bold')
        g.text(852, y0 + 9, 300, label, size=23, color=INK, weight='bold')
        g.text(852, y0 + 44, 310, sub, size=17, color=MUTED)
    
s.save(PROJECT / 'svg_output' / '01_cover.svg')
