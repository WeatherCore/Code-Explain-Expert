import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 5, '04 / 骨架勘察')
with s.group('scout-title') as g:
    eyebrow(g, 64, 94, 'SCOUT BEFORE YOU READ')
    headline(g, 64, 126, 1120, '先读骨架，不急着扎进实现')
    g.text(66, 188, 1050, '确定性脚本把“先看什么”变成一份可读的全局结构，LLM 再从骨架出发逐层深入。', size=22, color=MUTED)
with s.group('scout-languages') as g:
    g.text(64, 240, 420, '14 种语言文件覆盖', size=22, color=INK, weight='bold')
    row1 = ['Java','Kotlin','Python','JavaScript','TypeScript','Go','Rust']
    row2 = ['C','C++','C#','PHP','Ruby','Swift','Lua']
    for r, row_langs in enumerate([row1, row2]):
        for c, lang in enumerate(row_langs):
            x0 = 64 + c * 64
            y0 = 282 + r * 48
            g.rect(x0, y0, 58, 38, rx=0, fill=SOFT_BLUE if lang == 'Python' else CARD, stroke='#C8D6E4', stroke_width=1)
            label = {'JavaScript':'JS', 'TypeScript':'TS', 'Kotlin':'Kotlin', 'Python':'Python', 'Swift':'Swift'}.get(lang, lang[:3])
            g.text(x0 + 29, y0, 58, label, size=15, color=BLUE if lang in ('Python','Java','TypeScript','Go','Lua') else INK, font=MONO, weight='bold', align='center', valign='middle', box_h=38)
    g.text(64, 392, 450, '完整名单以扩展名登记为准；不同语言解析深度不同。', size=17, color=MUTED, leading=1.5)
    g.text(64, 440, 450, 'Java / Kotlin / Python / JavaScript / TypeScript / Go / Rust / C / C++ / C# / PHP / Ruby / Swift / Lua', size=15, color=MUTED, leading=1.45)
    g.text(64, 488, 430, '解析深度因语言而异：Python 用 ast，Java / TS / Go / Lua 等各有正则或专用解析分支。', size=17, color=MUTED, leading=1.5)
    g.rule(64, 554, 510, 554, stroke=LINE, width=1)
    g.text(64, 568, 446, '依赖边是启发式线索，用于排序和追踪，不是精确调用图。', size=17, color=MUTED, leading=1.5)
with s.group('scout-graph') as g:
    g.rect(566, 232, 650, 378, rx=0, fill=PANEL, stroke='#C2D3E3', stroke_width=1)
    g.text(594, 252, 580, 'Java fixture · 3 个源码文件 · 2 条依赖边', size=17, color=BLUE, font=MONO, weight='bold')
    boxes = [(600, 320, 'PaymentController', '入口'), (842, 320, 'PaymentService', '业务'), (1084, 320, 'PaymentMapper', '契约')]
    for i, (bx, by, name, role) in enumerate(boxes):
        g.rect(bx - 86, by - 40, 172, 80, rx=0, fill=CARD, stroke=BLUE, stroke_width=1.5)
        g.text(bx, by - 28, 160, name, size=14, color=INK, font=MONO, weight='bold', align='center')
        g.text(bx, by + 8, 140, role, size=17, color=MUTED, align='center')
    g.line(690, 320, 756, 320, stroke=BLUE, width=3, marker_end='arrow')
    g.line(932, 320, 998, 320, stroke=BLUE, width=3, marker_end='arrow')
    g.line(930, 366, 930, 436, stroke='#9BB0C4', width=1.5, dash=(5, 4))
    g.text(594, 446, 640, 'skeleton.json: classes · methods · imports · dependency_links', size=18, color=INK, font=MONO)
    g.rect(594, 506, 594, 64, rx=0, fill=CARD, stroke='#C8D6E4', stroke_width=1)
    g.text(612, 519, 560, '先得到全局视野，再决定下一轮读哪些源码。', size=19, color=INK, weight='bold')
    g.text(612, 548, 560, '骨架是索引，不是对实现细节的替代。', size=17, color=MUTED)
source_line(s, '语言扩展名、解析分支与 Pytest 实测见 Code-Explain-Expert-v4.0/scripts/extract_skeleton.py 与 tests/。')
s.save(PROJECT / 'svg_output' / '05_scout.svg')
