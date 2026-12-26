"""04 / Pipeline — five steps, five deterministic scripts."""

from deck_common import (
    BORDER,
    BORDER_STRONG,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PANEL_2,
    PURPLE,
    TEXT,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("pipeline-head") as g:
        eyebrow(g, 72, 56, "HOW IT WORKS / 5 SCRIPTS")
        g.text(
            72,
            96,
            1120,
            "五步，把一座仓库变成一本书。",
            size=40,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            152,
            1080,
            "先确认，再勘察；先清单，后注释。每一步都有确定性脚本兜底。",
            size=18,
            color=MUTED,
        )

    # Optional branch above the main line
    with s.group("pipeline-optional") as g:
        g.rect(720, 184, 300, 120, fill=PANEL_2, stroke=PURPLE, stroke_width=1.4)
        g.text(
            738,
            198,
            260,
            "OPTIONAL / 2b · 2c",
            size=16,
            font=FONT_MONO,
            color=PURPLE,
            weight="bold",
            letter_spacing=0.8,
        )
        g.text(738, 222, 260, "README / Description", size=20, color=TEXT, weight="bold")
        g.text(
            738,
            254,
            262,
            "只在你要的时候出现；不请自来就是越权。",
            size=16,
            color=MUTED,
            leading=1.35,
        )
        g.line(660, 360, 660, 270, stroke=PURPLE, stroke_width=1.4, dash=(5, 4))
        g.line(660, 270, 720, 270, stroke=PURPLE, stroke_width=1.4, dash=(5, 4))
        g.line(1020, 270, 1000, 270, stroke=PURPLE, stroke_width=1.4, dash=(5, 4))
        g.line(1000, 270, 1000, 360, stroke=PURPLE, stroke_width=1.4, dash=(5, 4))

    # Main pipeline
    with s.group("pipeline-line") as g:
        g.line(120, 360, 1000, 360, stroke=BORDER_STRONG, stroke_width=2)
        for x in (120, 390, 660, 1000):
            g.circle(x, 360, 9, fill=GOLD)
        g.icon("tabler-outline/arrow-right", 1016, 348, size=24, fill=GOLD, stroke_width=2)

    with s.group("pipeline-step-0") as g:
        g.text(120, 316, 100, "00", size=18, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(120, 386, 220, "确认护栏", size=24, color=TEXT, weight="bold")
        g.text(120, 426, 220, "待改清单 + 备份提醒", size=18, color=MUTED, leading=1.4)
        g.text(120, 478, 220, "确认后才动笔", size=17, color=GOLD)

    with s.group("pipeline-step-1") as g:
        g.text(390, 316, 100, "01", size=18, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(390, 386, 230, "勘察", size=24, color=TEXT, weight="bold")
        g.text(390, 426, 240, "extract_skeleton.py", size=17, font=FONT_MONO, color=GOLD)
        g.text(390, 458, 230, "全仓骨架 + 依赖图", size=18, color=MUTED, leading=1.4)

    with s.group("pipeline-step-2") as g:
        g.text(660, 316, 100, "02", size=18, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(660, 386, 260, "精读清单", size=24, color=TEXT, weight="bold")
        g.text(660, 426, 260, "STUDY_CHECKLIST.md", size=17, font=FONT_MONO, color=GOLD)
        g.text(660, 458, 260, "全局认知 + 全量分级", size=18, color=MUTED, leading=1.4)
        g.text(660, 510, 260, "14 项机器验收", size=17, color=GOLD)

    with s.group("pipeline-step-3") as g:
        g.text(1000, 316, 100, "03", size=18, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(1000, 386, 208, "精准注释", size=24, color=TEXT, weight="bold")
        g.text(1000, 426, 208, "fetch_sources.py", size=17, font=FONT_MONO, color=GOLD)
        g.text(1000, 458, 208, "按优先级分批取全文", size=18, color=MUTED, leading=1.4)
        g.text(1000, 510, 208, "verify_annotations.py", size=16, font=FONT_MONO, color=DIM)
        g.text(1000, 538, 208, "零改动 + 密度三门槛", size=18, color=GOLD)

    with s.group("pipeline-scripts") as g:
        g.rule(72, 570, 1208, 570, stroke=BORDER, width=1)
        g.text(
            72,
            584,
            900,
            "5 个确定性脚本  ·  纯 Python 标准库  ·  0 个 pip 依赖",
            size=18,
            font=FONT_MONO,
            color=GOLD,
            letter_spacing=0.2,
        )
        g.text(
            72,
            620,
            1136,
            "extract_skeleton.py  /  fetch_sources.py  /  bigfile_split.py  /  verify_annotations.py  /  verify_checklist.py",
            size=16,
            font=FONT_MONO,
            color=MUTED,
        )
        g.text(
            72,
            656,
            1136,
            ">500 行：800 行 / 块、40 行重叠切块   ·   >200 文件：先单模块样板，再铺全量",
            size=16,
            font=FONT_MONO,
            color=DIM,
        )

    footer(s, 4)
    s.save(s.project_path / "svg_output" / "04_pipeline.svg")
