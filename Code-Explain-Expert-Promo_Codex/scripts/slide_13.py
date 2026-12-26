import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 13, '12 / 场景')
with s.group('scenarios-title') as g:
    eyebrow(g, 64, 94, 'WHERE IT SHINES')
    headline(g, 64, 126, 1120, '它最适合这四类时刻')
    g.text(66, 188, 1080, '接手、交接、审计、面试准备——都需要先建立可信的全局认知。', size=22, color=MUTED)
with s.group('scenarios-timeline') as g:
    g.line(120, 340, 1150, 340, stroke='#9BB0C4', width=3)
    nodes = [('01', '接手', '第 1 天先看地图', '全量填充 / 精读清单', BLUE), ('02', '交接', '把隐含机制写下来', '覆盖模块 / 链路追踪', TEAL), ('03', '审计', '追清主链路与坑', '定向攻坚 / 链路追踪', AMBER), ('04', '面试', '按路径掌握项目', '三条精读路径', '#6B5CA5')]
    for i, (num, name, desc, mode, c) in enumerate(nodes):
        cx = 150 + i * 305
        g.circle(cx, 340, 18, fill=CARD, stroke=c, stroke_width=3)
        g.circle(cx, 340, 6, fill=c)
        g.text(cx, 270, 260, name, size=27, color=INK, weight='bold', align='center')
        g.text(cx, 384, 270, desc, size=18, color=MUTED, align='center')
        g.rect(cx - 110, 432, 220, 44, rx=22, fill=CARD, stroke='#C8D6E4', stroke_width=1)
        g.text(cx, 434, 220, mode, size=16, color=c, weight='bold', align='center', valign='middle', box_h=44)
with s.group('scenarios-modes') as g:
    modes = ['全量填充', '定向攻坚', '链路追踪', 'README', 'Description', '精读清单']
    g.text(64, 520, 1132, '六种调用方式', size=17, color=BLUE, font=MONO, weight='bold')
    for i, mode in enumerate(modes):
        x0 = 64 + i * 190
        g.rect(x0, 556, 172, 48, rx=0, fill=SOFT_BLUE if i % 2 == 0 else CARD, stroke='#C8D6E4', stroke_width=1)
        g.text(x0 + 86, 556, 172, mode, size=20, color=INK, weight='bold', align='center', valign='middle', box_h=48)
s.save(PROJECT / 'svg_output' / '13_scenarios.svg')
