"""P13 — Who it is for / when it triggers (and when it doesn't)."""
from __future__ import annotations

from deck_common import *

PAGE = 13


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE FIT  ·  它适合谁",
                          "为大项目量身定做，也诚实告诉你它不做什么",
                          "存在标准项目结构（pom.xml / build.gradle / package.json / go.mod / pyproject.toml 等）的多文件工程。")

    gap = 30
    w = (CONTENT_W - gap) / 2
    h = 356
    y = body_y

    # --- Left: triggers ------------------------------------------------------
    with s.group("triggers") as g:
        g.preset("roundRect", MARGIN, y, w, h, fill=GREEN_DEEP, stroke="#86C79A",
                 stroke_width=1)
        g.icon("tabler-outline/check", MARGIN + 22, y + 20, size=30, fill=GREEN,
               stroke_width=2.2)
        g.text(MARGIN + 62, y + 22, 300, "会触发", size=24, font=FONT, color=GREEN,
               weight="bold")
        items = [
            "帮我通读这个项目，给所有核心业务模块加上中文业务注释",
            "帮我把 XX 包 / 模块下所有类深度注释一遍",
            "追踪 XX 接口从 Controller 到数据库的完整调用链并加注释",
            "帮我给这个项目写个 README / 写个项目简介",
            "帮我列个逐文件精读清单 / 全量阅读顺序",
            "想让新人阅读陌生仓库像看一本带批注的书",
        ]
        iy = y + 70
        for it in items:
            g.circle(MARGIN + 26, iy + 10, 3.5, fill=GREEN)
            g.text(MARGIN + 40, iy, w - 62, it, size=16, font=FONT, color=TEXT,
                   leading=1.4)
            iy += 48

    # --- Right: non-triggers -------------------------------------------------
    rx = MARGIN + w + gap
    with s.group("non-triggers") as g:
        g.preset("roundRect", rx, y, w, h, fill=SURFACE, stroke=BORDER,
                 stroke_width=1)
        g.icon("tabler-outline/alert-circle", rx + 22, y + 20, size=30,
               fill=RED, stroke_width=2)
        g.text(rx + 62, y + 22, 300, "不会触发", size=24, font=FONT, color=RED,
               weight="bold")
        g.text(rx + 26, y + 62, w - 52,
               "下面这些会走普通问答，不进入本 skill：", size=16, font=FONT,
               color=MUTED)
        items = [
            ("单段代码讲解", "没有完整项目结构"),
            ("代码重构 / 改业务实现", "这是修改逻辑，不是加注释"),
            ("运行故障修复 / 调试", "这是排查问题，不是阅读理解"),
            ("多项目对比 / 技术选型", "这是决策，不是通读"),
        ]
        iy = y + 108
        for head, desc in items:
            g.preset("roundRect", rx + 26, iy, w - 52, 52, fill=CARD,
                     stroke=BORDER, stroke_width=1)
            g.text(rx + 44, iy + 7, w - 88, head, size=16, font=FONT, color=TEXT,
                   weight="bold")
            g.text(rx + 44, iy + 28, w - 88, desc, size=14, font=FONT,
                   color=MUTED)
            iy += 60

    # --- Bottom: honesty note -------------------------------------------------
    with s.group("fit-honesty") as g:
        ny = y + h + 18
        g.preset("roundRect", MARGIN, ny, CONTENT_W, 50, fill=CARD, stroke=BORDER,
                 stroke_width=1)
        g.icon("tabler-outline/eye", MARGIN + 18, ny + 11, size=26, fill=CYAN,
               stroke_width=1.8)
        g.text(MARGIN + 56, ny + 12, CONTENT_W - 80,
               "已知限制诚实记录：依赖图为启发式匹配的「结构推断」，非精确调用图；Java 泛型 / Lombok / 动态分发等无法 100% 精确。",
               size=16, font=FONT, color=MUTED, leading=1.4)

    footer(s, PAGE)
    s.save(SVG_OUT / "13_fit.svg")
