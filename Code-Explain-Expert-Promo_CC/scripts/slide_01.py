"""P01 — Cover: the book-with-map-and-annotations metaphor."""
from __future__ import annotations

from deck_common import *

PAGE = 1


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="cover", lang="zh-CN",
              bg=BG, font=FONT)

    # Ambient ground: faint drafting grid + orbit arcs = "map".
    s.pattern("smGrid", fg="#E4EAF1", bg="none", fg_opacity=0.9)
    halo = s.radial_gradient([(0, "#DCFCE7", 0.55), (0.55, "#EFF6FF", 0.35),
                              (1, BG, 0)], cx=0.8, cy=0.45, r=0.75)
    with s.group("ambient", role="decoration") as g:
        g.rect(0, 0, W, H, fill=halo)
        for i, r in enumerate((200, 292, 384)):
            g.circle(1030, 330, r, stroke="#A7C4B0" if i < 2 else "#C3D3E2",
                     stroke_width=1.2, opacity=0.9 - i * 0.16)
        g.circle(1030 + 384 * 0.72, 330 - 384 * 0.69, 5, fill=GREEN)
        g.circle(1030 - 292 * 0.55, 330 + 292 * 0.83, 4, fill=CYAN)
        g.circle(1030, 330, 3.5, fill=GREEN_SOFT)

    # --- Left: editorial block ---------------------------------------------
    with s.group("cover-copy") as g:
        g.rect(MARGIN, 90, 4, 20, fill=GREEN)
        g.text(MARGIN + 16, 84, 760, "OPEN SOURCE SKILL  ·  v4.0 / v4.1",
               size=14, font=MONO, color=GREEN, weight="bold", letter_spacing=2.4)

        g.text(MARGIN, 118, 800, "Code-Explain-Expert", size=COVER_TITLE,
               font=HEAD, color=TEXT, weight="bold", letter_spacing=-1.5)

        g.text(MARGIN, 224, 760, "让代码开口说话", size=42, font=HEAD,
               color=GREEN, weight="bold", letter_spacing=1)

        body = ("通读整个代码库，生成自带全局认知的精读清单，\n"
                "再为每一处代码写下「意图级」注释——只加注释，不改一行逻辑。")
        g.text(MARGIN, 306, 720, body, size=23, font=FONT, color=MUTED, leading=1.62)

        g.text(MARGIN, 412, 740,
               "接手几十万行遗留仓库的工程师  ·  备战面试的开发者",
               size=CAPTION + 1, font=FONT, color=DIM)

    # --- Bottom: three pillars as a horizontal rail ------------------------
    with s.group("cover-pillars") as g:
        hairline(g, MARGIN, MARGIN + 540, 476, BORDER)
        pillars = [
            ("先宏观，后微观", "map", GREEN),
            ("意图级，不流水账", "quote", CYAN),
            ("零风险红线", "shield", AMBER),
        ]
        for i, (label, icon, color) in enumerate(pillars):
            y = 494 + i * 48
            g.icon(f"tabler-outline/{icon}", MARGIN, y, size=26, fill=color,
                   stroke_width=1.8)
            g.text(MARGIN + 40, y, 440, label, size=20, font=FONT, color=TEXT,
                   weight="bold")

    # --- Right: the "annotated book" schematic -----------------------------
    with s.group("cover-schematic") as g:
        for i, (dx, dy, op) in enumerate(((0, 0, 0.32), (14, -13, 0.55), (28, -26, 1.0))):
            g.preset("roundRect", 838 + dx, 178 + dy, 356, 386,
                     fill=CARD if i == 2 else SURFACE,
                     stroke=BORDER_HI if i == 2 else BORDER, stroke_width=1.2,
                     opacity=op)
        px, py = 862, 168
        g.rect(px, py + 26, 128, 10, fill=GREEN, opacity=0.9)
        g.rect(px, py + 46, 196, 6, fill=BORDER_HI)
        for i in range(8):
            ry = py + 86 + i * 32
            is_comment = i in (1, 4, 7)
            if is_comment:
                g.preset("roundRect", px - 8, ry - 7, 288, 24, fill=GREEN_DEEP,
                         stroke="#86C79A", stroke_width=1)
                g.rect(px - 1, ry, 8, 8, fill=GREEN)
                g.rect(px + 15, ry + 1, 120 + (i * 23) % 84, 5, fill=GREEN_SOFT,
                       opacity=0.85)
            else:
                g.rect(px - 1, ry + 1, 22, 6, fill=BORDER_HI)
                g.rect(px + 34, ry + 1, 64 + (i * 29) % 132, 6, fill="#94A3B8")
                if i in (2, 5):
                    g.rect(px + 216, ry + 1, 38, 6, fill=CYAN, opacity=0.7)
        # intent callout anchored to a comment row
        cy = py + 86 + 4 * 32 + 5
        g.circle(px + 292, cy, 3.5, fill=GREEN)
        g.line(px + 296, cy, px + 316, cy, stroke=GREEN, width=1.2, dash=(4, 3))

        # legend chip (sits inside the page's lower-left, clear of the card edge)
        g.preset("roundRect", 884, 470, 244, 78, fill=BG, stroke=BORDER_HI,
                 stroke_width=1)
        g.circle(906, 496, 4, fill=GREEN)
        g.text(918, 484, 190, "意图级注释", size=15, font=FONT, color=TEXT)
        g.circle(906, 526, 4, fill=CYAN)
        g.text(918, 514, 190, "待确认标记", size=15, font=FONT, color=TEXT)

    # --- Footer -------------------------------------------------------------
    with s.group("cover-foot", role="footer") as g:
        g.rule(MARGIN, 650, W - MARGIN, 650, stroke=BORDER, width=1)
        g.text(MARGIN, 660, 600, "Code-Explain-Expert v4.0", size=14, font=MONO,
               color=DIM, letter_spacing=1)
        g.text(W - MARGIN - 420, 660, 420,
               "github.com/WeatherCore/Code-Explain-Expert", size=14, font=MONO,
               color=DIM, align="end")

    s.save(SVG_OUT / "01_cover.svg")
