"""P14 — Closing: the call to action."""
from __future__ import annotations

from deck_common import *

PAGE = 14


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="closing", lang="zh-CN",
              bg=BG, font=FONT)

    # Ground: soft green bloom bottom-left + orbit motif echoing the cover.
    halo = s.radial_gradient([(0, "#DCFCE7", 0.55), (0.55, "#EFF6FF", 0.35),
                              (1, BG, 0)], cx=0.22, cy=0.78, r=0.8)
    with s.group("ambient", role="decoration") as g:
        g.rect(0, 0, W, H, fill=halo)
        for i, r in enumerate((230, 330, 430)):
            g.circle(1010, 560, r, stroke="#A7C4B0" if i < 2 else "#C3D3E2",
                     stroke_width=1.2, opacity=0.9 - i * 0.16)
        g.circle(1010 + 430 * 0.7, 560 - 430 * 0.71, 5, fill=GREEN)

    # --- Central claim ---------------------------------------------------------
    with s.group("closing-claim") as g:
        g.rect(MARGIN, 118, 4, 20, fill=GREEN)
        g.text(MARGIN + 16, 112, 800, "THE END  ·  BUT YOUR REPO IS WAITING",
               size=14, font=MONO, color=GREEN, weight="bold",
               letter_spacing=2.4)
        g.text(MARGIN, 152, 1040, "如果这个 Skill 帮你读懂了一个陌生仓库，", size=44,
               font=HEAD, color=TEXT, weight="bold", leading=1.2)
        g.text(MARGIN, 214, 520, "欢迎点一个", size=44, font=HEAD,
               color=GREEN, weight="bold", leading=1.2)
        g.icon("tabler-outline/star", MARGIN + 248, 224, size=44, fill=GREEN,
               stroke_width=2)
        g.text(MARGIN + 300, 214, 320, "Star", size=44, font=HEAD,
               color=GREEN, weight="bold", leading=1.2)
        g.text(MARGIN, 294, 760,
               "让下一个接手遗留项目的人，少踩一天坑。", size=24, font=FONT,
               color=MUTED)

    # --- Install / links -------------------------------------------------------
    with s.group("closing-install") as g:
        y = 372
        g.preset("roundRect", MARGIN, y, 620, 96, fill=SURFACE, stroke=BORDER_HI,
                 stroke_width=1)
        g.text(MARGIN + 22, y + 12, 200, "安装", size=13, font=MONO, color=GREEN,
               weight="bold", letter_spacing=2)
        g.text(MARGIN + 22, y + 34, 580,
               "npx skills add WeatherCore/Code-Explain-Expert",
               size=19, font=MONO, color=TEXT)
        g.text(MARGIN + 22, y + 64, 580,
               "github.com/WeatherCore/Code-Explain-Expert  ·  MIT License",
               size=14, font=MONO, color=MUTED)

        g.preset("roundRect", MARGIN + 644, y, CONTENT_W - 644, 96,
                 fill=GREEN_DEEP, stroke="#86C79A", stroke_width=1)
        g.text(MARGIN + 666, y + 14, 300, "Fork → Branch → PR", size=13,
               font=MONO, color=GREEN, weight="bold", letter_spacing=2)
        g.text(MARGIN + 666, y + 38, CONTENT_W - 690,
               "欢迎提交新语言支持、新黄金样例与规范改进", size=17, font=FONT,
               color=GREEN_SOFT, weight="bold")
        g.text(MARGIN + 666, y + 64, CONTENT_W - 690,
               "MIT License © 2026 Weather-Report", size=14, font=MONO,
               color=MUTED)

    # --- Closing pillars --------------------------------------------------------
    with s.group("closing-pillars") as g:
        y = 502
        g.rule(MARGIN, y, W - MARGIN, y, stroke=BORDER, width=1)
        items = [
            ("先画地图，再写批注", "map", GREEN),
            ("只加注释，不改逻辑", "code", CYAN),
            ("不碰 git，不上传远端", "shield", AMBER),
        ]
        for i, (label, icon, color) in enumerate(items):
            cx = MARGIN + i * 388
            g.icon(f"tabler-outline/{icon}", cx, y + 22, size=30, fill=color,
                   stroke_width=1.8)
            g.text(cx + 44, y + 22, 340, label, size=20, font=FONT, color=TEXT,
                   weight="bold")

    with s.group("cover-foot", role="footer") as g:
        g.rule(MARGIN, 650, W - MARGIN, 650, stroke=BORDER, width=1)
        g.text(MARGIN, 660, 600, "Code-Explain-Expert v4.0", size=14, font=MONO,
               color=DIM, letter_spacing=1)
        g.text(W - MARGIN - 320, 660, 320, "14 / 14", size=14, font=MONO,
               color=DIM, align="end")

    s.save(SVG_OUT / "14_closing.svg")
