"""05 / Deliverables — the map, the front door, the card."""

from deck_common import (
    BORDER,
    BORDER_STRONG,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    MUTED,
    PANEL,
    PURPLE,
    PURPLE_FILL,
    BLUE,
    BLUE_FILL,
    TEXT,
    BLACK,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("deliver-head") as g:
        eyebrow(g, 72, 56, "WHAT YOU GET / 03")
        g.text(
            72,
            96,
            1120,
            "三件交付物，先给地图，再给门面。",
            size=40,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1100,
            "STUDY_CHECKLIST 是主产物；README 与 Description 只在你要的时候出现。",
            size=18,
            color=MUTED,
        )

    # Primary artifact
    with s.group("deliver-checklist") as g:
        g.rect(72, 176, 260, 30, fill=GOLD_FILL)
        g.text(84, 183, 240, "STUDY_CHECKLIST.md", size=16, font=FONT_MONO, color=BLACK, weight="bold")
        g.rect(72, 206, 600, 398, fill=PANEL, stroke=BORDER_STRONG, stroke_width=1.4)
        g.text(96, 222, 540, "01 / THE MAP", size=16, font=FONT_MONO, color=GOLD, weight="bold", letter_spacing=1.0)
        g.text(96, 248, 540, "自带全局认知的精读清单", size=26, color=TEXT, weight="bold")
        rows = [
            "项目一句话 + 核心概念表",
            "主链路编号链（≤ 8 站）",
            "项目字典表（Redis key / 错误码 / 枚举）",
            "四层分级 + 每步自检题",
        ]
        for i, label in enumerate(rows):
            yy = 300 + i * 38
            g.icon("tabler-outline/circle-check", 96, yy - 2, size=20, fill=GOLD, stroke_width=2)
            g.text(126, yy - 4, 510, label, size=18, color=TEXT)
        g.rule(96, 456, 648, 456, stroke=BORDER, width=1)
        g.text(96, 474, 540, "02 / THE PROOF", size=16, font=FONT_MONO, color=PURPLE, weight="bold", letter_spacing=1.0)
        g.text(96, 500, 300, "14 项机器验收", size=22, color=TEXT, weight="bold")
        g.text(96, 534, 360, "全量覆盖 / 数字自洽 / 范围守卫 / 结构完整", size=16, color=MUTED)
        g.rect(492, 476, 154, 60, fill="none", stroke=GOLD, stroke_width=1.5)
        g.text(504, 486, 130, "14 / 14", size=26, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(504, 516, 130, "PASS", size=16, font=FONT_MONO, color=GOLD, letter_spacing=0.4)
        g.text(96, 574, 540, "七板块  ·  四层分级  ·  三条精读路径", size=16, color=DIM, font=FONT_MONO)

    # README
    with s.group("deliver-readme") as g:
        g.rect(704, 176, 160, 30, fill=PURPLE_FILL)
        g.text(716, 183, 150, "README.md", size=16, font=FONT_MONO, color=BLACK, weight="bold")
        g.rect(704, 206, 504, 190, fill=PANEL, stroke=BORDER, stroke_width=1)
        g.text(728, 242, 360, "OPTIONAL / 2b", size=16, font=FONT_MONO, color=PURPLE, weight="bold", letter_spacing=1.0)
        g.text(728, 268, 380, "README 黄金门面", size=24, color=TEXT, weight="bold")
        g.text(
            728,
            308,
            440,
            "徽章 + mermaid 架构图 + 折叠收纳；已有 README 绝不覆盖。",
            size=16,
            color=MUTED,
            leading=1.45,
        )
        g.icon("tabler-outline/file-text", 1128, 248, size=34, fill=PURPLE, stroke_width=1.8)

    # Description
    with s.group("deliver-description") as g:
        g.rect(704, 386, 180, 30, fill=BLUE_FILL)
        g.text(716, 393, 170, "Description.md", size=16, font=FONT_MONO, color=BLACK, weight="bold")
        g.rect(704, 416, 504, 190, fill=PANEL, stroke=BORDER, stroke_width=1)
        g.text(728, 452, 360, "OPTIONAL / 2c", size=16, font=FONT_MONO, color=BLUE, weight="bold", letter_spacing=1.0)
        g.text(728, 478, 420, "Description 中英名片", size=24, color=TEXT, weight="bold")
        g.text(
            728,
            518,
            440,
            "中文 ≤ 350 字符 / 英文不设限；含金量段写清机制与解决的问题。",
            size=16,
            color=MUTED,
            leading=1.45,
        )
        g.icon("tabler-outline/file-certificate", 1128, 458, size=34, fill=BLUE, stroke_width=1.8)

    with s.group("deliver-note") as g:
        g.text(
            72,
            636,
            1136,
            "不请自来就是越权：README / Description / 清单，已有文档保持原样。",
            size=16,
            color=GOLD,
        )

    footer(s, 5)
    s.save(s.project_path / "svg_output" / "05_deliverables.svg")
