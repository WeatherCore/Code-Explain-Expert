"""12 / Closing — the next reader should not have to guess."""

from deck_common import (
    BORDER,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PURPLE,
    REPO_URL,
    TEXT,
    eyebrow,
    make_slide,
)


def build():
    s = make_slide(role="closing", grid=True, glow=True)

    with s.group("closing-rail") as g:
        eyebrow(g, 72, 56, "THE LAST PAGE / READ THE CODE")
        g.text(
            1208,
            56,
            320,
            "CEE / 2026",
            size=16,
            font=FONT_MONO,
            color=MUTED,
            align="end",
            letter_spacing=1.2,
        )

    with s.group("closing-copy") as g:
        g.text(
            72,
            140,
            820,
            "下一个接手这个项目的人，\n不该再靠猜。",
            size=64,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
            leading=1.15,
        )
        g.text(72, 330, 820, "让代码开口说话。", size=32, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(
            72,
            380,
            820,
            "先给地图，再写批注；只加注释，不改逻辑。",
            size=22,
            color=MUTED,
        )
        with g.subgroup("closing-repo-link", href=REPO_URL) as link:
            link.icon("tabler-outline/star", 72, 462, size=28, fill=GOLD, stroke_width=1.8)
            link.text(
                112,
                456,
                760,
                "github.com/WeatherCore/Code-Explain-Expert",
                size=20,
                font=FONT_MONO,
                color=GOLD,
            )
        g.text(
            72,
            502,
            760,
            "如果它帮你读懂了一个仓库，点一个 Star。",
            size=18,
            color=TEXT,
        )
        g.text(
            72,
            624,
            820,
            "Code-Explain-Expert  ·  v4.0 正式目录  ·  现行 v4.1 内容  ·  MIT",
            size=16,
            font=FONT_MONO,
            color=DIM,
            letter_spacing=0.3,
        )

    with s.group("closing-mark") as g:
        g.rect(900, 100, 308, 320, fill="none", stroke=BORDER, stroke_width=1)
        g.rect(900, 100, 5, 320, fill=PURPLE)
        g.text(930, 120, 160, "{", size=200, font=FONT_MONO, color=GOLD, weight="bold", leading=1.0)
        g.text(1048, 120, 160, "}", size=200, font=FONT_MONO, color=GOLD, weight="bold", leading=1.0)
        g.icon("tabler-outline/star", 992, 258, size=84, fill=GOLD, stroke_width=1.6)
        g.rule(920, 410, 1208, 410, stroke=BORDER, width=1)
        g.text(
            920,
            424,
            288,
            "READ / ANNOTATE / VERIFY",
            size=16,
            font=FONT_MONO,
            color=DIM,
            letter_spacing=0.6,
        )

    with s.group("closing-page") as g:
        g.text(
            1208,
            660,
            90,
            "12 / 12",
            size=16,
            font=FONT_MONO,
            color=DIM,
            align="end",
        )

    s.save(s.project_path / "svg_output" / "12_closing.svg")
