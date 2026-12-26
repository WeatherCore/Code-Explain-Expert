import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('closing', bg=PAPER)
with s.group('closing-main') as g:
    g.icon('tabler-outline/rocket', 68, 82, size=32, fill=BLUE)
    g.text(114, 86, 560, 'CODE-EXPLAIN-EXPERT  /  GET STARTED', size=16, color=BLUE, font=MONO, weight='bold', letter_spacing=1.0)
    g.text(68, 158, 800, '把下一个陌生仓库', size=57, color=INK, weight='bold', leading=1.12)
    g.text(68, 238, 640, '变成一本能读下去的书', size=64, color=INK, weight='bold', leading=1.08)
    g.rule(70, 354, 620, 354, stroke=BLUE, width=4)
    g.text(70, 380, 760, '先让它画出地图，再决定要不要批量注释。', size=24, color=MUTED)
    g.icon('simple-icons/github', 70, 470, size=28, fill=INK)
    g.text(112, 470, 620, 'github.com/WeatherCore/Code-Explain-Expert', size=20, color=INK, font=MONO, weight='bold')
    g.rect(68, 530, 598, 58, rx=0, fill=BLUE)
    g.text(92, 530, 560, 'npx skills add WeatherCore/Code-Explain-Expert', size=18, color='#FFFFFF', font=MONO, weight='bold', valign='middle', box_h=58)
    g.text(70, 612, 720, 'MIT License  ·  欢迎提交新语言支持、黄金样例与规范改进', size=16, color=MUTED)
with s.group('closing-book') as g:
    g.rect(760, 130, 406, 430, rx=0, fill='#FFFFFF', stroke='#C6D3DF', stroke_width=1.5)
    g.rect(760, 130, 10, 430, rx=0, fill=BLUE)
    g.text(798, 158, 330, '下一步，从这里开始', size=20, color='#F4D28A', serif=SERIF if False else None) if False else g.text(798, 158, 330, '下一步，从这里开始', size=20, color=BLUE, font=SERIF, weight='bold')
    g.rule(798, 194, 1128, 194, stroke='#D6DEE6', width=1)
    steps = [('1', '打开你常用的 Agent'), ('2', '对它说：帮我把这个项目\n生成一份逐文件精读清单'), ('3', '先验收地图，再决定是否\n批量写入意图级注释')]
    for i, (n, text) in enumerate(steps):
        yy = 222 + i * 104
        g.circle(818, yy + 18, 18, fill=SOFT_GOLD)
        g.text(818, yy + 4, 36, n, size=18, color=INK, font=MONO, weight='bold', align='center')
        g.text(850, yy + 2, 286, text, size=18, color=INK, leading=1.45)
    g.line(798, 548, 1128, 548, stroke='#D6DEE6', width=1)
    g.text(798, 568, 332, '先画地图 · 只加注释 · 每步验收', size=15, color=MUTED, font=MONO)
s.save(PROJECT / 'svg_output' / '16_closing.svg')
