"""P03 — How it works: two-step skeleton-first pipeline."""
from __future__ import annotations

from deck_common import *

PAGE = 3


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE METHOD  ·  它怎么工作",
                          "先宏观，后微观：两步把陌生仓库变成一本书",
                          "第 1 步只扫骨架不给实现，拿到全局视野后再逐文件下注释。")

    # --- Two stages laid horizontally as a pipeline -------------------------
    stages = [
        dict(num="STEP 1", role="宏观 · 全局视野",
             title="只扫骨架",
             desc="类/方法签名、import、跨文件依赖图——\n不含实现代码。Python 用 ast 解析。",
             cmd="extract_skeleton.py", out="skeleton.json",
             icon="map", color=CYAN),
        dict(num="STEP 2", role="微观 · 逐文件攻坚",
             title="带着地图下注释",
             desc="按优先级分批捞全文，每轮 1–2 个文件，\n逐行为逻辑单元写下意图级注释。",
             cmd="fetch_sources.py → 逐文件写回", out="意图级注释",
             icon="pencil", color=GREEN),
    ]
    gap = 44
    w = (CONTENT_W - gap) / 2
    for i, st in enumerate(stages):
        x = MARGIN + i * (w + gap)
        y = body_y
        with s.group(f"stage-{i}") as g:
            g.preset("roundRect", x, y, w, 344, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            # header strip
            g.rect(x, y, w, 5, fill=st["color"], stroke="none")
            g.text(x + 28, y + 24, 200, st["num"], size=14, font=MONO,
                   color=st["color"], weight="bold", letter_spacing=2)
            g.text(x + 28, y + 46, w - 56, st["role"], size=16, font=FONT,
                   color=DIM, letter_spacing=1)
            g.text(x + 28, y + 74, w - 56, st["title"], size=32, font=HEAD,
                   color=TEXT, weight="bold")
            g.text(x + 28, y + 126, w - 56, st["desc"], size=17, font=FONT,
                   color=MUTED, leading=1.5)
            # command chip
            g.preset("roundRect", x + 28, y + 274, w - 56, 38, fill=CARD,
                     stroke=BORDER_HI, stroke_width=1)
            g.text(x + 42, y + 274, w - 96, st["cmd"], size=16, font=MONO,
                   color=st["color"], valign="middle", box_h=38)
            g.icon(f"tabler-outline/{st['icon']}", x + w - 58, y + 280, size=26,
                   fill=st["color"], stroke_width=1.8)

    # connector arrow between the two stages
    with s.group("stage-arrow", role="decoration") as g:
        cx = MARGIN + w + gap / 2
        cy = body_y + 160
        g.circle(cx, cy, 22, fill=CARD, stroke=GREEN, stroke_width=1.5)
        g.path(f"M{cx - 7} {cy} H{cx + 6} M{cx + 1} {cy - 5} L{cx + 7} {cy} L{cx + 1} {cy + 5}",
               stroke=GREEN, stroke_width=2, cap="round", join="round")

    # --- Bottom band: the loop that guarantees quality ----------------------
    y2 = body_y + 362
    with s.group("loop-band") as g:
        g.preset("roundRect", MARGIN, y2, CONTENT_W, 72, fill=CARD,
                 stroke=BORDER, stroke_width=1)
        g.icon("tabler-outline/refresh", MARGIN + 22, y2 + 19, size=34, fill=CYAN,
               stroke_width=1.8)
        g.text(MARGIN + 72, y2 + 14, 240, "每个文件写完立即验收", size=20,
               font=FONT, color=TEXT, weight="bold")
        g.text(MARGIN + 320, y2 + 16, CONTENT_W - 360,
               "verify_annotations.py：零逻辑改动 + 密度三门槛（函数 100% / 关键行 ≥90% / 注释代码比 ≥0.8）——PASS 才进入下一个文件。",
               size=16, font=FONT, color=MUTED, leading=1.45)

    footer(s, PAGE)
    s.save(SVG_OUT / "03_method.svg")
