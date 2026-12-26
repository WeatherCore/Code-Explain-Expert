import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 8, '07 / 可选产物')
with s.group('artifacts-title') as g:
    eyebrow(g, 64, 94, 'THREE DELIVERABLES')
    headline(g, 64, 126, 1120, '地图之外，也顺手把门面写好')
    g.text(66, 188, 1060, '可选产物只在用户要求时生成；已有文档默认绝不覆盖。', size=22, color=MUTED)
with s.group('artifact-readme') as g:
    g.rect(64, 238, 528, 268, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.5)
    g.text(92, 258, 380, 'README.md', size=20, color=BLUE, font=MONO, weight='bold')
    g.rect(472, 254, 92, 30, rx=15, fill=SOFT_TEAL)
    g.text(518, 255, 92, '可选', size=15, color=TEAL, weight='bold', align='center')
    g.text(92, 304, 460, '项目门面模板', size=26, color=INK, weight='bold')
    g.text(92, 346, 462, '徽章 · mermaid 架构图 · 折叠章节 · 编号快速开始', size=18, color=MUTED, leading=1.45)
    g.text(92, 420, 462, '篇幅不设硬限制；已有 README 只补缺失章节并标注新增。', size=16, color=MUTED, leading=1.5)
with s.group('artifact-desc') as g:
    g.rect(624, 238, 572, 268, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.5)
    g.text(652, 258, 380, 'Description.md', size=20, color=BLUE, font=MONO, weight='bold')
    g.rect(1074, 254, 92, 30, rx=15, fill=SOFT_TEAL)
    g.text(1120, 255, 92, '可选', size=15, color=TEAL, weight='bold', align='center')
    g.text(652, 304, 480, '中英双版项目名片', size=26, color=INK, weight='bold')
    g.text(652, 346, 500, '中文 ≤350 字符，英文不设限；先列 5–8 个候选机制，再挑最值得写的。', size=18, color=MUTED, leading=1.45)
    g.text(652, 420, 500, '本仓库的 Description.md 实测：中文 315 字符，可直接贴 GitHub About。', size=16, color=MUTED, leading=1.5)
with s.group('artifact-rules') as g:
    g.rect(64, 544, 1132, 72, rx=0, fill=SOFT_GOLD, stroke='#E1C99C', stroke_width=1)
    g.text(88, 562, 1080, '边界：不替用户写 README / Description，除非用户明确要求；已有文档先读再决定，不静默重写。', size=19, color=INK, weight='bold', valign='middle', box_h=36)
source_line(s, 'KEEP YOUR PROJECT\'s OWNER IN CONTROL — 可选产物不是默认越权。')
s.save(PROJECT / 'svg_output' / '08_artifacts.svg')
