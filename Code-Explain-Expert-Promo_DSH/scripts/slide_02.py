"""02 / Pain — the wall of files."""

from deck_common import (
    BG,
    BORDER,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PANEL,
    RED,
    TEXT,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("pain-bg") as g:
        g.rule(72, 100, 1208, 100, stroke=BORDER, width=1)

    with s.group("pain-number") as g:
        g.text(
            72,
            120,
            520,
            "770",
            size=260,
            font=FONT_MONO,
            weight="bold",
            color=GOLD,
            leading=1.0,
        )
        g.text(72, 452, 520, "个文件", size=30, font=FONT_BODY, color=TEXT, weight="bold")
        g.text(
            72,
            502,
            520,
            "15 万行  ·  0 张地图",
            size=18,
            font=FONT_MONO,
            color=MUTED,
            letter_spacing=0.5,
        )
        g.rule(72, 552, 536, 552, stroke=RED, width=2)
        g.text(
            72,
            572,
            500,
            "不是能力问题，是导航问题。",
            size=24,
            color=RED,
            weight="bold",
        )
        g.text(
            72,
            640,
            500,
            "README 场景示例",
            size=16,
            font=FONT_MONO,
            color=DIM,
            letter_spacing=0.8,
        )

    with s.group("pain-copy") as g:
        eyebrow(g, 620, 120, "THE PROBLEM / 01", color=RED)
        g.text(
            620,
            160,
            588,
            "你不是读不懂代码。\n你只是不知道从哪开始。",
            size=44,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
            leading=1.18,
        )
        g.text(
            620,
            292,
            580,
            "接手一个几十万行的遗留仓库：入口不明、文件成海、注释只复述语法，还不敢让 AI 碰客户项目。",
            size=20,
            color=MUTED,
            leading=1.5,
        )

        items = [
            ("x", "没有地图，不知道先读哪"),
            ("x", "注释是流水账，读完零收获"),
            ("x", "怕 AI 改坏逻辑，不敢用"),
            ("x", "客户源码，不能出本机"),
        ]
        for i, (_, label) in enumerate(items):
            col = i % 2
            row = i // 2
            x = 620 + col * 300
            y = 410 + row * 58
            g.icon("tabler-outline/x", x, y - 3, size=20, fill=RED, stroke_width=2.2)
            g.text(x + 30, y - 4, 260, label, size=17, color=TEXT)

        g.rule(620, 530, 1208, 530, stroke=BORDER, width=1)
        g.text(
            620,
            548,
            588,
            "结果：越读越慢，越不敢动。",
            size=22,
            color=GOLD,
            weight="bold",
        )

    footer(s, 2)
    s.save(s.project_path / "svg_output" / "02_pain.svg")
