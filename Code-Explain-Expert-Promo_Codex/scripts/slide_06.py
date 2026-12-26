import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 6, '05 / 精读清单')
with s.group('checklist-title') as g:
    eyebrow(g, 64, 94, 'THE STUDY CHECKLIST')
    headline(g, 64, 126, 1120, '一份清单，同时是地图和书签')
    g.text(66, 188, 1050, 'STUDY_CHECKLIST.md 是唯一导航文档：第 0 步先给全局认知，后面逐文件打勾、估时、自测。', size=22, color=MUTED)
with s.group('checklist-doc') as g:
    g.rect(64, 236, 620, 370, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.5)
    g.rect(64, 236, 8, 370, rx=0, fill=BLUE)
    g.text(98, 254, 500, 'STUDY_CHECKLIST.md', size=18, color=BLUE, font=MONO, weight='bold')
    g.rule(98, 286, 648, 286, stroke='#D6DEE6', width=1)
    g.text(98, 304, 180, '第 0 步', size=18, color=AMBER, font=MONO, weight='bold')
    g.text(230, 300, 430, '全局认知 · 四节缺一不可', size=22, color=INK, weight='bold')
    g.text(98, 348, 540, '项目一句话 / 核心概念表 / 主链路 ≤8 站 / 项目字典表', size=18, color=MUTED)
    g.rule(98, 392, 648, 392, stroke='#D6DEE6', width=1)
    g.text(98, 410, 180, '第 1–7 步', size=18, color=BLUE, font=MONO, weight='bold')
    g.text(230, 406, 430, '全量逐文件 · 四层分级', size=22, color=INK, weight='bold')
    items = [('✓','第 1 步 · 公共契约层（6 文件）'), ('✓','第 2 步 · 登录与会话（11 文件）'), ('□','第 5 步 · 优惠券秒杀（17 文件）'), ('□','附录 B · 全量核对表（75 行）')]
    for i, (box, label) in enumerate(items):
        yy = 458 + i * 32
        g.text(98, yy, 26, box, size=18, color=BLUE if box == '✓' else '#647486', font=MONO, weight='bold')
        g.text(130, yy, 520, label, size=17, color=INK if box == '✓' else MUTED)
with s.group('checklist-strategies') as g:
    g.text(730, 242, 460, '三条精读路径', size=22, color=INK, weight='bold')
    paths = [('速览', '≈60%', '面试前 3–4 天', '先抓核心 + 主链路', BLUE, SOFT_BLUE), ('主线', '100%', '7–8 天 · 推荐', '核心、契约逐行精读', TEAL, SOFT_TEAL), ('全量', '×1.8–2', '约 14 天', '配置、SQL、动手改造', AMBER, SOFT_GOLD)]
    for i, (name, pct, time, desc, c, softc) in enumerate(paths):
        y0 = 282 + i * 92
        g.rect(730, y0, 466, 78, rx=0, fill=softc, stroke='#C6D3DF', stroke_width=1)
        g.rect(730, y0, 5, 78, rx=0, fill=c)
        g.text(754, y0 + 12, 90, name, size=22, color=INK, weight='bold')
        g.text(846, y0 + 15, 100, pct, size=21, color=c, font=MONO, weight='bold')
        g.text(954, y0 + 14, 220, time, size=16, color=c, weight='bold')
        g.text(754, y0 + 48, 420, desc, size=17, color=MUTED)
    g.text(730, 575, 460, '每个文件可打勾；每步 2–5 道自检题，核心文件答不出就回炉。', size=16, color=MUTED)
source_line(s, '示范数据来自修订版 STUDY_CHECKLIST.md：75 条源文件条目（73 Java + 2 Lua），约 17 小时。')
s.save(PROJECT / 'svg_output' / '06_checklist.svg')
