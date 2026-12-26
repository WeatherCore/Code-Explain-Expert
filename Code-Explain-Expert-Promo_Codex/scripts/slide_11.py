import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 11, '10 / 客户项目保护')
with s.group('safety-title') as g:
    eyebrow(g, 64, 94, 'SIX RED LINES')
    headline(g, 64, 126, 1120, '六条安全红线，把边界写进流程')
    g.text(66, 188, 1080, '写入前先确认；git 只读；中间产物不落客户仓库；回滚由用户主导。', size=22, color=MUTED)
with s.group('safety-gates') as g:
    g.rect(64, 228, 1152, 50, rx=0, fill=SOFT_GOLD, stroke='#E1C99C', stroke_width=1)
    g.text(86, 228, 1100, '客户仓库边界：写入前确认 · 只读 git · 中间产物隔离 · 不主动上传 · 用户主导备份与回滚', size=20, color=INK, weight='bold', valign='middle', box_h=50)
    rules = [
        ('01', 'git 只读', 'commit / push / add / reset 等一律禁止'),
        ('02', '中间产物隔离', '默认写入 .work/<task-id>/，不落客户仓库'),
        ('03', '不上传任何远端', 'GitHub / GitLab / 网盘 / 对象存储都不碰'),
        ('04', '备份由用户决定', '只提醒自行备份，不替你做版本控制'),
        ('05', '回滚由用户主导', '只提示 checkout / restore，不代为执行'),
        ('06', '已有文档不覆盖', '除非用户明确要求重写，否则保持原样'),
    ]
    for i, (num, title, desc) in enumerate(rules):
        col, row = divmod(i, 2)
        x0 = 64 + col * 584
        y0 = 302 + row * 104
        g.rect(x0, y0, 552, 86, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1)
        g.rect(x0, y0, 6, 86, rx=0, fill=AMBER if i == 0 else BLUE)
        g.rect(x0 + 16, y0 + 21, 50, 44, rx=0, fill=SOFT_GOLD if i == 0 else SOFT_BLUE)
        g.text(x0 + 16, y0 + 29, 50, num, size=18, color=AMBER if i == 0 else BLUE, font=MONO, weight='bold', align='center')
        title_x = x0 + 84
        title_y = y0 + 13
        g.text(x0 + 84, y0 + 13, 430, title[:8], size=22, color=INK, weight='bold')
        g.text(x0 + 84, y0 + 47, 430, desc[:12], size=17, color=MUTED)
source_line(s, '红线是执行流程与路径校验约束，不宣称 OS 级网络沙箱；中间产物默认写入 skill 目录。')
s.save(PROJECT / 'svg_output' / '11_safety.svg')
