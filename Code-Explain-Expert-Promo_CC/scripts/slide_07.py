"""P07 — Zero-logic-change + density gates: the machine-enforced acceptance."""
from __future__ import annotations

from deck_common import *

PAGE = 7


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE GUARD  ·  机器验收",
                          "注释质量不靠自觉：三道门槛，单文件判定",
                          "verify_annotations.py 每个文件写完立即跑——零逻辑改动 + 密度三门槛，PASS 才进入下一个文件。")

    # --- Left: the zero-change check ----------------------------------------
    x, w = MARGIN, 560
    with s.group("zero-change") as g:
        g.preset("roundRect", x, body_y, w, 250, fill=SURFACE, stroke=BORDER,
                 stroke_width=1)
        g.icon("tabler-outline/git-branch", x + 24, body_y + 24, size=34,
               fill=GREEN, stroke_width=1.8)
        g.text(x + 70, body_y + 26, w - 100, "逻辑零改动", size=26, font=FONT,
               color=TEXT, weight="bold")
        g.text(x + 28, body_y + 82, w - 56,
               "把注释摘掉后逐字比对原文件：只允许新增注释行。\n字符串字面量也参与比对（Python docstring 除外），\n同长度字符串被改也能检出。",
               size=17, font=FONT, color=MUTED, leading=1.6)
        # diff chip
        g.preset("roundRect", x + 28, body_y + 184, w - 56, 40, fill=CARD,
                 stroke=BORDER_HI, stroke_width=1)
        g.text(x + 44, body_y + 184, w - 90,
               "+ // 只加注释   − 逻辑零改动", size=16, font=MONO, color=GREEN_SOFT,
               valign="middle", box_h=40)

    # --- Right: three density thresholds -------------------------------------
    rx = 672
    rw = W - MARGIN - rx
    with s.group("density-gates") as g:
        g.text(rx, body_y, rw, "密度三门槛 · 单文件判定", size=17, font=FONT,
               color=TEXT, weight="bold")
        gates = [
            ("函数级注释", "100%", 1.0, GREEN, "每个函数都要有说明"),
            ("关键逻辑行覆盖", "≥ 90%", 0.9, CYAN, "分支 / 外部调用 / 关键赋值 / 字段"),
            ("注释-代码比", "≥ 0.8", 0.8, AMBER, "注释行数 ÷ 代码行数"),
        ]
        gy = body_y + 34
        for name, target, ratio, color, hint in gates:
            g.preset("roundRect", rx, gy, rw, 88, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.text(rx + 20, gy + 12, 260, name, size=18, font=FONT, color=TEXT,
                   weight="bold")
            g.text(rx + rw - 110, gy + 8, 90, target, size=22, font=MONO,
                   color=color, weight="bold", align="end")
            g.text(rx + 20, gy + 42, rw - 40, hint, size=16, font=FONT,
                   color=MUTED)
            # progress track
            tx, tw = rx + 20, rw - 40
            g.rect(tx, gy + 70, tw, 6, fill="#E2E8F0", rx=3)
            g.rect(tx, gy + 70, tw * ratio, 6, fill=color, rx=3)
            gy += 96

    # --- Bottom: the rule that closes the loop -------------------------------
    with s.group("density-note") as g:
        ny = body_y + 340
        g.preset("roundRect", MARGIN, ny, CONTENT_W, 54, fill=GREEN_DEEP,
                 stroke="#86C79A", stroke_width=1)
        g.icon("tabler-outline/alert-circle", MARGIN + 18, ny + 12, size=28,
               fill=GREEN, stroke_width=1.8)
        g.text(MARGIN + 58, ny + 14, CONTENT_W - 80,
               "FAIL 按未覆盖行号补注复检；不达标不算完成，绝不“差不多就行”。",
               size=20, font=FONT, color=GREEN_SOFT, weight="bold")

    footer(s, PAGE)
    s.save(SVG_OUT / "07_density.svg")
