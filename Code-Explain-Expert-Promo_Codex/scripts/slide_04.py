import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 4, '03 / 工作流')
with s.group('flow-title') as g:
    eyebrow(g, 64, 94, 'FROM PROMPT TO VERIFIED OUTPUT')
    headline(g, 64, 126, 1120, '一句话进来，五站走完')
    g.text(66, 188, 1050, '写入前先确认；清单先验收；注释每轮 1–2 个文件，PASS 才进入下一个。', size=22, color=MUTED)
with s.group('flow-track') as g:
    g.line(112, 360, 1150, 360, stroke='#9BB0C4', width=3)
    nodes = [
        (128, 'Step 0', '写入确认', '待改清单 + 备份提醒\n等你说“可以开始”', AMBER, SOFT_GOLD),
        (354, 'Step 1', '骨架勘察', 'extract_skeleton\n全仓结构与依赖边', BLUE, SOFT_BLUE),
        (580, 'Step 2', '精读清单', 'STUDY_CHECKLIST\n14 项验收当关', BLUE, SOFT_BLUE),
        (806, 'Step 2b/2c', '可选门面', 'README / Description\n按需生成，不擅自覆盖', TEAL, SOFT_TEAL),
        (1032, 'Step 3', '意图级注释', '按优先级分批读源码\n写后逐文件验收', BLUE, SOFT_BLUE),
    ]
    for cx, step, title, body, c, softc in nodes:
        g.circle(cx, 360, 17, fill=softc, stroke=c, stroke_width=3)
        g.circle(cx, 360, 6, fill=c)
        g.text(cx, 238, 160, step, size=17, color=c, font=MONO, weight='bold', align='center')
        g.text(cx, 270, 196, title, size=24, color=INK, weight='bold', align='center')
        g.line(cx, 326, cx, 342, stroke=c, width=2)
        g.text(cx, 402, 200, body, size=18, color=MUTED, align='center', leading=1.55)
with s.group('flow-gates') as g:
    g.rule(64, 574, 1216, 574, stroke=LINE, width=1)
    g.text(64, 593, 300, '写入前都有护栏', size=20, color=INK, weight='bold')
    g.text(360, 593, 820, '先列待改文件与估算 → 提醒备份 → 等确认再动笔。', size=18, color=MUTED)
source_line(s, 'Step 2b/2c 为可选产物；已有 README / Description / STUDY_CHECKLIST 默认保持原样。')
s.save(PROJECT / 'svg_output' / '04_pipeline.svg')
