import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 3, '02 / 核心主张')
with s.group('pillar-title') as g:
    eyebrow(g, 64, 94, 'THREE PROMISES, ONE WORKFLOW')
    headline(g, 64, 126, 1130, '地图、批注、验收，一条完整链路')
    g.text(66, 188, 1040, '它把“读懂一个项目”拆成三件可以展示、可以检查、可以交付的事。', size=22, color=MUTED)
with s.group('pillar-book') as g:
    g.rect(64, 238, 408, 304, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.5)
    g.rect(64, 238, 14, 304, rx=0, fill=BLUE)
    g.text(102, 260, 330, '先宏观，后微观', size=25, color=BLUE, font=SERIF, weight='bold')
    g.rule(102, 312, 438, 312, stroke='#D6DEE6', width=1)
    g.text(102, 330, 332, '01  先画地图', size=17, color=MUTED, font=MONO, weight='bold')
    g.text(102, 362, 332, '骨架勘察 + STUDY_CHECKLIST', size=21, color=INK, weight='bold')
    g.rule(102, 438, 438, 438, stroke='#D6DEE6', width=1)
    g.text(102, 458, 332, '02  再看批注', size=17, color=MUTED, font=MONO, weight='bold')
    g.text(102, 490, 332, '按优先级分批精读，逐文件写成意图级注释', size=20, color=INK, weight='bold', leading=1.35)
with s.group('pillar-one') as g:
    g.text(530, 242, 60, '01', size=26, color=BLUE, font=MONO, weight='bold')
    g.text(590, 238, 580, '先给地图', size=32, color=INK, weight='bold')
    g.text(590, 288, 590, '先只扫类、方法签名、import 与依赖，拿到全局视野，再按优先级决定读什么。', size=20, color=MUTED, leading=1.45)
    g.rule(530, 356, 1196, 356, stroke=LINE, width=1)
    g.text(530, 376, 60, '02', size=26, color=AMBER, font=MONO, weight='bold')
    g.text(590, 372, 580, '写批注，不写流水账', size=32, color=INK, weight='bold')
    g.text(590, 422, 590, '每条注释回答“为什么存在、代价是什么、有什么坑”；读不懂就标待确认。', size=20, color=MUTED, leading=1.45)
    g.rule(530, 490, 1196, 490, stroke=LINE, width=1)
    g.text(530, 510, 60, '03', size=26, color=TEAL, font=MONO, weight='bold')
    g.text(590, 506, 580, '写完还能验', size=32, color=INK, weight='bold')
    g.text(590, 556, 590, '清单 14 项结构检查，注释零逻辑改动比对与密度三门槛，FAIL 清零再交付。', size=20, color=MUTED, leading=1.45)
source_line(s, '约束与验收口径来自 Code-Explain-Expert v4.0 目录内 SKILL.md 与引用规范。')
s.save(PROJECT / 'svg_output' / '03_promise.svg')
