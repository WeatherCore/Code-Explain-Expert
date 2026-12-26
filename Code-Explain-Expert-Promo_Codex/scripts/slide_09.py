import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_common import *

s = new_slide('content')
chrome(s, 9, '08 / 注释质量')
with s.group('comments-title') as g:
    eyebrow(g, 64, 94, 'FROM RESTATEMENT TO INTENT')
    headline(g, 64, 126, 1120, '同样是注释，差别在能不能解释「为什么」')
    g.text(66, 188, 1080, '流水账复述代码；意图级注释写业务语义、隐藏约束、代价和后果。', size=22, color=MUTED)
with s.group('comments-left') as g:
    g.rect(64, 236, 520, 228, rx=0, fill='#EEF1F4', stroke='#D0D9E2', stroke_width=1)
    g.text(92, 256, 420, '流水账', size=21, color=MUTED, weight='bold')
    g.text(92, 304, 450, '// 调用 find 方法查订单\n// 如果 record 为空\n// 创建新订单', size=18, color='#5B6B7A', font=MONO, leading=1.6)
    g.text(92, 428, 450, '删掉注释，读者信息几乎零损失。', size=16, color=MUTED)
with s.group('comments-right') as g:
    g.rect(624, 236, 572, 310, rx=0, fill=CARD, stroke=BLUE, stroke_width=1.5)
    g.rect(624, 236, 8, 310, rx=0, fill=AMBER)
    g.text(654, 256, 420, '意图级 · 黄金样例', size=21, color=AMBER, weight='bold')
    g.text(654, 298, 500, '// 幂等闸门：网关回调可能重试，同单号二次进入直接返回，避免重复扣款', size=18, color=INK, font=MONO, leading=1.45)
    g.text(654, 370, 500, '// 先锁后扣：锁定订单，防止并发扣款竞态', size=18, color=INK, font=MONO, leading=1.45)
    g.text(654, 416, 500, '// 网关无补偿接口：扣款失败时保持锁定，由对账任务 2h 后解锁', size=18, color=INK, font=MONO, leading=1.45)
    g.rule(654, 486, 1158, 486, stroke='#D6DEE6', width=1)
    g.text(654, 496, 500, '读不懂就写 // 待确认，绝不编故事。', size=17, color=AMBER, weight='bold')
with s.group('comments-rules') as g:
    rules = [('读什么', '已有英文 docstring 保留；未理解不补写。'), ('怎么写', '解释分支、外部调用、关键赋值与隐藏约束。'), ('写到哪', '单文件写完立即验收，PASS 才进下一个。')]
    for i, (label, desc) in enumerate(rules):
        x0 = 64 + i * 386
        g.text(x0, 594, 340, label, size=18, color=BLUE, font=MONO, weight='bold')
        g.text(x0, 620, 350, desc, size=15, color=MUTED, leading=1.4)
source_line(s, '示例取自 README.md 与 Mall-Order / OrderServiceImpl.java 黄金样例，非虚构效果。')
s.save(PROJECT / 'svg_output' / '09_comments.svg')
