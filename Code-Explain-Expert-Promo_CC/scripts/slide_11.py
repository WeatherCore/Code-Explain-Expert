"""P11 — Quick start: one sentence, six scenarios."""
from __future__ import annotations

from deck_common import *

PAGE = 11


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE START  ·  快速开始",
                          "一句话安装，六种场景直接说",
                          "告诉你的 agent 一句话，剩下的它自己走流程。")

    # --- Install command block -----------------------------------------------
    with s.group("install-cmd") as g:
        g.preset("roundRect", MARGIN, body_y, CONTENT_W, 96, fill=SURFACE,
                 stroke=BORDER_HI, stroke_width=1)
        g.text(MARGIN + 22, body_y + 12, 200, "安装", size=14, font=MONO,
               color=GREEN, weight="bold", letter_spacing=2)
        g.text(MARGIN + 22, body_y + 36, CONTENT_W - 44,
               "帮我安装这个 skill：https://github.com/WeatherCore/Code-Explain-Expert",
               size=20, font=MONO, color=TEXT)
        g.text(MARGIN + 22, body_y + 66, CONTENT_W - 44,
               "或：npx skills add WeatherCore/Code-Explain-Expert   ·   Python 3.8+，零依赖",
               size=16, font=MONO, color=MUTED)

    # --- Six scenarios --------------------------------------------------------
    scenarios = [
        ("A", "全量填充", "「通读这个项目，给核心业务模块加上中文业务注释」", "map"),
        ("B", "定向攻坚", "「把 payment 包下所有类深度注释一遍」", "target"),
        ("C", "链路追踪", "「追踪下单接口从 Controller 到数据库的调用链并加注释」", "route"),
        ("D", "README", "「帮我给这个项目写个 README」", "file-text"),
        ("E", "Description", "「帮我写个项目简介 / Description」", "book"),
        ("F", "精读清单", "「列个逐文件精读清单，不想跳过任何文件」", "list-check"),
    ]
    cols, gap = 2, 18
    cw = (CONTENT_W - gap) / cols
    ch = 80
    top = body_y + 114
    for i, (key, name, say, icon) in enumerate(scenarios):
        r, c = divmod(i, cols)
        x = MARGIN + c * (cw + gap)
        y = top + r * (ch + 12)
        with s.group(f"scenario-{key}") as g:
            g.preset("roundRect", x, y, cw, ch, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.preset("roundRect", x + 16, y + 22, 38, 36, fill=GREEN_DEEP,
                     stroke=GREEN, stroke_width=1)
            g.text(x + 16, y + 22, 38, key, size=18, font=MONO, color=GREEN,
                   weight="bold", align="center", valign="middle", box_h=36)
            g.text(x + 68, y + 12, 220, name, size=18, font=FONT, color=TEXT,
                   weight="bold")
            g.text(x + 68, y + 42, cw - 96, say, size=16, font=FONT, color=MUTED,
                   leading=1.35)
            g.icon(f"tabler-outline/{icon}", x + cw - 44, y + 14, size=26,
                   fill=DIM, stroke_width=1.8)

    footer(s, PAGE)
    s.save(SVG_OUT / "11_start.svg")
