import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 10, '09 / 注释验收')
with s.group('threshold-title') as g:
    eyebrow(g, 64, 94, 'DENSITY WITH A PASS MARK')
    headline(g, 64, 126, 1120, '注释密度，也有机器门槛')
    g.text(66, 188, 1080, '三个阈值都按单个文件判定；数字达标，才算这一文件完成。', size=22, color=MUTED)
with s.group('threshold-meters') as g:
    bars = [('函数级注释覆盖', '100%', 430, BLUE), ('关键逻辑行覆盖', '≥ 90%', 387, TEAL), ('纯注释 / 代码行', '≥ 0.8', 344, AMBER)]
    for i, (label, target, length, c) in enumerate(bars):
        y0 = 250 + i * 112
        g.text(64, y0, 360, label, size=21, color=INK, weight='bold')
        g.text(520, y0 - 2, 140, target, size=27, color=c, font=MONO, weight='bold')
        g.rect(64, y0 + 42, 430, 16, rx=0, fill='#DDE5EC')
        g.rect(64, y0 + 42, length, 16, rx=0, fill=c)
        if i == 0:
            g.text(64, y0 + 68, 520, '函数声明有对应意图注释', size=17, color=MUTED)
        elif i == 1:
            g.text(64, y0 + 68, 520, '分支、外部调用、关键赋值、字段', size=17, color=MUTED)
        else:
            g.text(64, y0 + 68, 520, '只计纯注释行；行尾注释计覆盖、不计比值', size=17, color=MUTED)
with s.group('threshold-diff') as g:
    g.rect(704, 238, 492, 332, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.5)
    g.text(734, 260, 380, '逻辑零改动比对', size=23, color=INK, weight='bold')
    g.text(734, 304, 430, '剥离注释，保留字符串字面量：SQL、URL、报错文案和常量都在比对内。', size=18, color=MUTED, leading=1.45)
    g.rule(734, 386, 1164, 386, stroke='#D6DEE6', width=1)
    g.text(734, 406, 430, 'Python docstring 文案例外；其它语言 Javadoc 按注释处理。', size=18, color=MUTED, leading=1.45)
    g.rect(734, 492, 430, 58, rx=0, fill=SOFT_TEAL, stroke='#B9D7C8', stroke_width=1)
    g.text(949, 492, 430, '同长度字符串改动也能检出', size=18, color=TEAL, weight='bold', align='center', valign='middle', box_h=58)
source_line(s, '默认阈值可在 CLI 覆盖；密度与关键行识别是启发式，需人工复核豁免项。')
s.save(PROJECT / 'svg_output' / '10_thresholds.svg')
