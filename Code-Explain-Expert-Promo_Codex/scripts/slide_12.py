import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 12, '11 / 并行隔离')
with s.group('parallel-title') as g:
    eyebrow(g, 64, 94, 'SAFE CONCURRENCY')
    headline(g, 64, 126, 1120, '多任务并行，不互相踩文件')
    g.text(66, 188, 1080, 'task-id 是产物隔离边界：每个任务有自己的 .work 目录，写盘原子替换。', size=22, color=MUTED)
with s.group('parallel-tracks') as g:
    tasks = [('task-20261226-1015-a3f2', '项目 A', BLUE), ('task-20261226-1015-b7k9', '项目 B', TEAL), ('task-20261226-1016-c1m4', '项目 C', AMBER), ('task-20261226-1016-d8x6', '项目 D', '#6B5CA5')]
    for i, (tid, proj, c) in enumerate(tasks):
        y0 = 244 + i * 76
        g.line(64, y0 + 23, 180, y0 + 23, stroke=c, width=3)
        g.circle(180, y0 + 23, 7, fill=c)
        g.text(220, y0 + 4, 340, proj, size=24, color=INK, weight='bold')
        g.text(220, y0 + 38, 360, tid, size=18, color=MUTED, font=MONO)
        g.line(590, y0 + 23, 820, y0 + 23, stroke=c, width=2, dash=(6, 5) if i % 2 else None)
        g.rect(844, y0, 350, 58, rx=0, fill=CARD, stroke='#C6D3DF', stroke_width=1.2)
        g.rect(844, y0, 5, 58, rx=0, fill=c)
        g.text(864, y0 + 5, 320, '.work/' + tid + '/', size=17, color=INK, font=MONO, weight='bold')
        g.text(864, y0 + 33, 310, 'skeleton.json → batch.txt', size=17, color=MUTED, font=MONO)
with s.group('parallel-rules') as g:
    g.rect(64, 580, 1132, 46, rx=0, fill=SOFT_BLUE, stroke='#C4D5E7', stroke_width=1)
    g.text(86, 580, 1088, '交叉污染保险丝：skeleton 记录 project_root；task-id 跨项目复用直接拒绝。', size=18, color=INK, valign='middle', box_h=46)
    g.text(64, 630, 1120, '原子写：临时文件 + os.replace；只清理自己的 .work/<task-id>/，不整删 .work/。', size=18, color=MUTED)
s.save(PROJECT / 'svg_output' / '12_parallel.svg')
