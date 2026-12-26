import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 2, '01 / 为什么需要它')
with s.group('problem-title') as g:
    eyebrow(g, 64, 94, 'THE FIRST WEEK PROBLEM')
    headline(g, 64, 126, 1120, '770 个文件，0 张地图')
    g.text(66, 188, 1000, '真正拖慢接手的，不只是看不懂代码，而是不知道先读什么、读完没有。', size=22, color=MUTED)
with s.group('problem-number') as g:
    g.text(54, 220, 520, '770', size=208, color=BLUE, font=MONO, weight='bold', leading=1.0)
    g.text(72, 506, 560, '文件铺满屏幕，入口在哪里？', size=24, color=INK, weight='bold')
    g.text(72, 534, 550, '路径树只告诉你“有什么”，回答不了“为什么这样写”。', size=18, color=MUTED)
with s.group('problem-questions') as g:
    qs = [
        ('先读什么？', '入口、契约、核心编排，和可以最后翻的薄文件。'),
        ('为什么存在？', '业务约束、隐藏坑、跨文件契约，不只复述语法。'),
        ('还有多少没读？', '可勾选进度、估时与自检题，把“读完”变成可核对的事。'),
    ]
    for i, (q, body) in enumerate(qs):
        yy = 228 + i * 120
        g.circle(654, yy + 43, 7, fill=BLUE)
        g.text(684, yy, 440, q, size=28, color=INK, weight='bold')
        g.text(684, yy + 42, 470, body, size=18, color=MUTED, leading=1.45)
source_line(s, '“770 个文件”为 README 情景示例，不是客户实测平均值。')
s.save(PROJECT / 'svg_output' / '02_problem.svg')
