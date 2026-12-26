import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 15, '14 / 实测证据')
with s.group('proof-title') as g:
    eyebrow(g, 64, 94, 'WHAT WE ACTUALLY RAN')
    headline(g, 64, 126, 1120, '少说「应该可以」，多给可复现的证据')
    g.text(66, 188, 1080, '数字来自当前仓库实测；没有把历史口号当作今天的结果。', size=22, color=MUTED)
with s.group('proof-metrics') as g:
    metrics = [('68', '测试函数', 'pytest 实测通过', BLUE), ('352', '断言检查', '7 套脚本全过', TEAL), ('0 / 0 / 0', '结构审计', 'v4.0 / v4.1 报告', AMBER), ('14 / 14', '清单检查', '黄金清单结构自洽', '#6B5CA5')]
    for i, (num, label, desc, c) in enumerate(metrics):
        x0 = 64 + i * 286
        g.rect(x0, 238, 264, 166, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.2)
        g.rect(x0, 238, 264, 5, rx=0, fill=c)
        g.text(x0 + 22, 270, 220, num, size=43 if i != 2 else 34, color=c, font=MONO, weight='bold')
        g.text(x0 + 22, 334, 220, label, size=21, color=INK, weight='bold')
        g.text(x0 + 22, 366, 226, desc, size=16, color=MUTED)
with s.group('proof-tests') as g:
    rows = [('test_smoke.py', '44 断言', '零污染生命周期'), ('test_verify_checklist.py', '91 断言', '14 项 + 变异'), ('test_verify_annotations.py', '73 断言', '字符串 / 密度'), ('test_extract_skeleton_unit.py', '57 断言', 'AST / 路径'), ('test_concurrent_isolation.py', '43 断言', '并行 / 原子写'), ('test_fetch_sources.py', '22 断言', '取源 / 路径'), ('test_bigfile_split.py', '22 断言', '阈值 / overlap')]
    for i, (name, count, desc) in enumerate(rows):
        yy = 438 + i * 28
        g.text(64, yy, 320, name, size=18, color=INK, font=MONO, weight='bold')
        g.text(396, yy, 100, count, size=18, color=BLUE if i % 2 == 0 else TEAL, font=MONO, weight='bold')
        g.text(516, yy, 380, desc, size=18, color=MUTED)
with s.group('proof-note') as g:
    g.rect(920, 438, 276, 174, rx=0, fill=SOFT_BLUE, stroke='#C4D5E7', stroke_width=1)
    g.text(944, 456, 230, '口径说明', size=18, color=BLUE, weight='bold')
    g.text(944, 486, 236, '68 是 pytest 测试函数；352 是 7 套脚本里的断言通过数。', size=17, color=INK, leading=1.45)
    g.text(944, 562, 228, '14/14 用 75 路径等价骨架复现。', size=15, color=MUTED, leading=1.4)
source_line(s, '运行命令：python -m pytest tests -q -p no:cacheprovider；断言数按测试脚本实测汇总。')
s.save(PROJECT / 'svg_output' / '15_proof.svg')
