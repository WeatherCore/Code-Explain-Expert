"""P02 — The pain: a legacy repo nobody dares to open."""
from __future__ import annotations

from deck_common import *

PAGE = 2


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE PROBLEM  ·  为什么需要它",
                          "面对 770 个文件，真正的问题不是看不懂代码",
                          "而是不知道从哪读起、读完没有、哪里藏着坑。")

    # --- Left: the wall of files (visual claim) -----------------------------
    with s.group("problem-wall") as g:
        g.text(MARGIN, body_y, 560, "一个 770 文件的后端仓库", size=CAPTION + 1,
               font=MONO, color=DIM, letter_spacing=1)
        cols, rows = 26, 11
        x0, y0 = MARGIN, body_y + 30
        cell, gap = 12, 4
        hot = {(3, 9), (7, 4), (8, 15), (5, 21), (10, 7)}
        for r in range(rows):
            for c in range(cols):
                x = x0 + c * (cell + gap)
                y = y0 + r * (cell + gap)
                if (r, c) in hot:
                    g.rect(x, y, cell, cell, fill=AMBER, opacity=0.9)
                else:
                    g.rect(x, y, cell, cell, fill="#CBD5E1")
        # legend
        ly = y0 + rows * (cell + gap) + 18
        g.rect(x0, ly + 3, 12, 12, fill="#CBD5E1")
        g.text(x0 + 20, ly - 1, 180, "看起来一样的文件", size=CAPTION, font=FONT, color=MUTED)
        g.rect(x0 + 190, ly + 3, 12, 12, fill=AMBER, opacity=0.9)
        g.text(x0 + 210, ly - 1, 260, "真正关键、藏着坑的 5 个", size=CAPTION, font=FONT, color=MUTED)

    # --- Right: three failure modes -----------------------------------------
    cards = [
        ("01", "不知道从哪读起", "目录树复制不出阅读顺序，入口与核心被埋在一起。", "route"),
        ("02", "读完不知有没有漏", "没有勾选、没有总数，永远怀疑自己漏了什么。", "list-check"),
        ("03", "看懂了却读不懂为什么", "代码写着“怎么做”，没人说“为什么这样写”。", "bulb"),
    ]
    x = 720
    w = W - MARGIN - x
    for i, (num, head, desc, icon) in enumerate(cards):
        y = body_y + i * 104
        with s.group(f"pain-{i}") as g:
            g.preset("roundRect", x, y, w, 90, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.text(x + 18, y + 24, 48, num, size=24, font=MONO, color=AMBER,
                   weight="bold")
            g.text(x + 66, y + 16, w - 84, head, size=20, font=FONT, color=TEXT,
                   weight="bold")
            g.text(x + 66, y + 46, w - 80, desc, size=16, font=FONT, color=MUTED,
                   leading=1.4)

    # --- Bottom takeaway strip ----------------------------------------------
    with s.group("problem-takeaway") as g:
        y = 600
        g.preset("roundRect", MARGIN, y, CONTENT_W, 64, fill=GREEN_DEEP,
                 stroke="#86C79A", stroke_width=1)
        g.icon("tabler-outline/target", MARGIN + 20, y + 16, size=32, fill=GREEN,
               stroke_width=1.8)
        g.text(MARGIN + 70, y + 20, CONTENT_W - 100,
               "它不重构你的代码，它让代码开口说话——先画地图，再写批注。",
               size=22, font=FONT, color=GREEN_SOFT, weight="bold")

    footer(s, PAGE)
    s.save(SVG_OUT / "02_problem.svg")
