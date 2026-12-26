"""03 / Promise — map, annotation, zero logic change."""

from deck_common import (
    BLACK,
    BORDER,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    MUTED,
    PURPLE,
    TEXT,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("promise-head") as g:
        eyebrow(g, 72, 56, "THE PROMISE / 02")
        g.text(
            72,
            96,
            1120,
            "不是重构，不是文档搬运。\n是让代码第一次被真正读懂。",
            size=42,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
            leading=1.2,
        )

    with s.group("promise-cols") as g:
        g.rule(432, 246, 432, 632, stroke=BORDER, width=1)
        g.rule(852, 246, 852, 632, stroke=BORDER, width=1)

        # 01 — map
        g.text(72, 250, 340, "01", size=120, font=FONT_MONO, color=GOLD, weight="bold", leading=1.0)
        g.text(72, 414, 340, "先给地图", size=30, color=TEXT, weight="bold")
        g.text(
            72,
            464,
            330,
            "先扫全仓骨架，生成自带全局认知的精读清单。先看地图，再进城。",
            size=19,
            color=MUTED,
            leading=1.5,
        )
        g.icon("tabler-outline/map-2", 72, 576, size=42, fill=GOLD, stroke_width=1.8)

        # 02 — annotations
        g.text(452, 276, 340, "02", size=100, font=FONT_MONO, color=PURPLE, weight="bold", leading=1.0)
        g.text(452, 414, 340, "再写批注", size=30, color=TEXT, weight="bold")
        g.text(
            452,
            464,
            370,
            "每条注释解释：为什么存在、解决什么、哪里有坑。读不懂就标「待确认」。",
            size=19,
            color=MUTED,
            leading=1.5,
        )
        g.icon("tabler-outline/code", 452, 576, size=42, fill=PURPLE, stroke_width=1.8)

    with s.group("promise-zero") as g:
        g.rect(872, 236, 336, 396, fill=GOLD_FILL)
        g.text(896, 256, 290, "03", size=100, font=FONT_MONO, color=BLACK, weight="bold", leading=1.0)
        g.text(896, 398, 290, "不动逻辑", size=32, color=BLACK, weight="bold")
        g.text(
            896,
            448,
            282,
            "只加注释；写入前确认；零改动校验。",
            size=20,
            color=BLACK,
            leading=1.45,
        )
        g.icon("tabler-outline/shield-check", 896, 540, size=48, fill=BLACK, stroke_width=2)
        g.text(
            956,
            548,
            220,
            "ZERO LOGIC CHANGE",
            size=16,
            font=FONT_MONO,
            color=BLACK,
            weight="bold",
            letter_spacing=0.8,
        )

    with s.group("promise-foot") as g:
        g.text(
            72,
            654,
            700,
            "先宏观，后微观；只加注释，不改逻辑。",
            size=18,
            font=FONT_MONO,
            color=GOLD,
            letter_spacing=0.3,
        )

    footer(s, 3)
    s.save(s.project_path / "svg_output" / "03_promise.svg")
