"""P10 — Numeric panorama: the engineering facts that back every claim."""
from __future__ import annotations

from deck_common import *

PAGE = 10


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE FACTS  ·  数字说话",
                          "零依赖、零外传、可验证的工程实现",
                          "纯 Python 标准库 / 5 个确定性脚本 / 352 项自动化测试实测通过。")

    # --- Top: six headline metrics in a 3x2 grid -----------------------------
    kpis = [
        ("352", "自动化测试", "7 套测试 352 passed / 0 failed", GREEN),
        ("14", "覆盖语言", "Java / Python / JS / TS / Go / Lua…", CYAN),
        ("5", "确定性脚本", "纯标准库，零 pip 依赖", VIOLET),
        ("0/0/0", "结构性校验", "review_skill.py 实测零风险", GREEN),
        ("14/14", "清单验收", "黄金样例机器验收全项 PASS", AMBER),
        ("55+", "Agent 运行时", "Claude Code / Codex / Cursor…", CYAN),
    ]
    cols, gap = 3, 18
    cw = (CONTENT_W - gap * (cols - 1)) / cols
    ch = 112
    for i, (num, label, desc, color) in enumerate(kpis):
        r, c = divmod(i, cols)
        x = MARGIN + c * (cw + gap)
        y = body_y + r * (ch + gap)
        with s.group(f"kpi-{i}") as g:
            g.preset("roundRect", x, y, cw, ch, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.rect(x, y, 3, ch, fill=color, stroke="none")
            g.text(x + 22, y + 10, cw - 44, num, size=42, font=HEAD, color=color,
                   weight="bold", leading=1.0)
            g.text(x + 22, y + 60, cw - 44, label, size=19, font=FONT, color=TEXT,
                   weight="bold")
            g.text(x + 22, y + 84, cw - 44, desc, size=16, font=FONT, color=MUTED)

    # --- Bottom: test suite breakdown as a compact bar list ------------------
    y2 = body_y + 2 * (ch + gap) + 2
    with s.group("test-breakdown") as g:
        g.text(MARGIN, y2, 520, "352 项测试分布 — 全部 PASS", size=17, font=FONT,
               color=TEXT, weight="bold")
        suites = [
            ("清单验收", 91, GREEN), ("注释验收", 73, CYAN), ("骨架提取", 57, VIOLET),
            ("冒烟", 44, AMBER), ("并发隔离", 43, GREEN), ("取源", 22, CYAN),
            ("切块", 22, VIOLET),
        ]
        bx = MARGIN
        by = y2 + 36
        row_h = 24
        maxv = 91
        barw = CONTENT_W - 220
        for i, (name, val, color) in enumerate(suites):
            cy = by + i * row_h
            g.text(bx, cy, 110, name, size=16, font=FONT, color=MUTED,
                   valign="middle", box_h=18)
            g.rect(bx + 104, cy + 3, barw, 12, fill="#E2E8F0", rx=3)
            g.rect(bx + 104, cy + 3, barw * val / maxv, 12, fill=color, rx=3,
                   opacity=0.9)
            g.text(bx + CONTENT_W - 60, cy, 60, str(val), size=16, font=MONO,
                   color=color, weight="bold", align="end", valign="middle",
                   box_h=18)

    footer(s, PAGE)
    s.save(SVG_OUT / "10_numbers.svg")
