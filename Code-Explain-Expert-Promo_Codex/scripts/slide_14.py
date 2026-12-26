import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 14, '13 / 诚实边界')
with s.group('limits-title') as g:
    eyebrow(g, 64, 94, 'KNOWN LIMITS, WRITTEN DOWN')
    headline(g, 64, 126, 1120, '先把边界说清，信任才经得起细看')
    g.text(66, 188, 1080, '它给项目地图与可读批注，不是编译器级调用图，也不替你做内容质量判断。', size=22, color=MUTED)
with s.group('limits-map') as g:
    g.circle(230, 396, 122, fill=SOFT_BLUE, stroke=BLUE, stroke_width=2)
    g.circle(230, 396, 78, fill=CARD, stroke='#9AB7D4', stroke_width=1.5)
    g.text(230, 350, 150, '能做', size=24, color=BLUE, weight='bold', align='center')
    g.text(230, 390, 180, '导航 · 清单\n注释 · 校验', size=18, color=INK, weight='bold', align='center', leading=1.45)
    g.text(230, 536, 360, '外圈：不精确 / 不做', size=16, color=AMBER, font=MONO, weight='bold')
    g.text(230, 562, 360, '验收模块守的是覆盖、结构和数字一致性。', size=15, color=MUTED)
with s.group('limits-items') as g:
    items = [
        ('解析', '14 种语言是文件覆盖；Rust / Ruby / Swift 当前没有结构化骨架分支。'),
        ('依赖', '依赖边是启发式匹配，不是调用图；多态、动态分发、通配 import 可能漏边。'),
        ('切块', '按行机械切分，可能打断方法；默认 40 行 overlap 补连续。'),
        ('验收', '14 项不判断说明质量、分层合理性、自检题质量；密度统计是启发式。'),
    ]
    for i, (name, desc) in enumerate(items):
        yy = 230 + i * 90
        g.text(454, yy, 94, name, size=20, color=AMBER, weight='bold')
        g.text(556, yy, 650, desc, size=19, color=INK, leading=1.45)
        if i < 3:
            g.rule(454, yy + 66, 1196, yy + 66, stroke=LINE, width=1)
    g.rect(454, 594, 742, 38, rx=0, fill=SOFT_GOLD, stroke='#E1C99C', stroke_width=1)
    g.text(470, 598, 712, '不做：重构 / 修 bug / 启动调试 / 生成测试 / 单文件讲解 / 增量更新', size=15, color=INK, weight='bold', valign='middle', box_h=38)
source_line(s, '完整限制见 Code-Explain-Expert-v4.0/references/limitations.md；0 逻辑改动比对不是编译级证明。')
s.save(PROJECT / 'svg_output' / '14_limits.svg')
