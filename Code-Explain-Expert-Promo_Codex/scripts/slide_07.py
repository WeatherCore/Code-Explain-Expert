import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 7, '06 / 机器验收')
with s.group('verify-title') as g:
    eyebrow(g, 64, 94, 'MACHINE-CHECKED MAP')
    headline(g, 64, 126, 1120, '全量不遗漏，不靠自觉')
    g.text(66, 188, 1080, '一份清单的数藏在四个地方。verify_checklist.py 把它们放在一起对账，FAIL 清零才交付。', size=22, color=MUTED)
with s.group('verify-stamp') as g:
    g.circle(188, 372, 112, fill=SOFT_BLUE, stroke=BLUE, stroke_width=2.5)
    g.circle(188, 372, 92, fill='none', stroke='#8CAED4', stroke_width=1.5)
    g.text(188, 326, 220, '14 / 14', size=50, color=BLUE, font=MONO, weight='bold', align='center')
    g.text(188, 392, 180, 'PASS', size=24, color=BLUE, font=MONO, weight='bold', align='center')
    g.text(188, 564, 360, '黄金清单 75 条 → 14 项 PASS', size=17, color=INK, weight='bold', align='center')
    g.text(188, 592, 360, '用 75 路径等价骨架复现', size=15, color=MUTED, align='center')
with s.group('verify-checks') as g:
    rows = [
        ('C2', '全量覆盖', '骨架或 project-root 里的源文件，一个都不能少'),
        ('C4–C8', '四处数字对账', '步标题 / 时间表 / 附录 B / 头部总数'),
        ('C9–C12', '结构守卫', '自检题 / 三条路径 / 范围过滤 / 第 0 步四节'),
        ('C1 / C3', '格式与去重', '可点击路径、层标记、禁止绝对路径与重复条目'),
        ('C13–C14', '声明与附录', '头部三行声明 + 配置与数据文件章节'),
    ]
    for i, (num, name, desc) in enumerate(rows):
        yy = 236 + i * 74
        g.text(412, yy, 100, num, size=19, color=BLUE, font=MONO, weight='bold')
        g.text(526, yy - 2, 560, name, size=23, color=INK, weight='bold')
        g.text(526, yy + 31, 620, desc, size=18, color=MUTED)
        if i < len(rows) - 1:
            g.rule(412, yy + 60, 1196, yy + 60, stroke=LINE, width=1)
source_line(s, '只查结构、覆盖与数字一致性；不判断说明文笔、分级合理性或自检题质量。')
s.save(PROJECT / 'svg_output' / '07_verify.svg')
