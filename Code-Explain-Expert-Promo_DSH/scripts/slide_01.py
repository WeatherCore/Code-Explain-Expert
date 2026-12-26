"""01 / Cover — a codebase that becomes a book."""

from deck_common import (
    BG,
    BLACK,
    BORDER,
    BORDER_STRONG,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    MUTED,
    PANEL,
    PANEL_3,
    PURPLE,
    REPO_URL,
    TEXT,
    W,
    code_block,
    eyebrow,
    make_slide,
)


def build():
    s = make_slide(role="cover", grid=True, glow=True)

    # Top rail
    with s.group("top-rail") as g:
        eyebrow(g, 72, 56, "OPEN SOURCE SKILL / v4.1")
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

    # Left editorial block
    with s.group("cover-copy") as g:
        g.text(
            72,
            116,
            610,
            "让代码\n开口说话",
            size=96,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
            leading=1.02,
        )
        g.text(
            72,
            370,
            610,
            "Code-Explain-Expert",
            size=30,
            font=FONT_MONO,
            weight="bold",
            color=GOLD,
            letter_spacing=0.2,
        )
        g.text(
            72,
            416,
            610,
            "大型项目的精读清单与意图级注释 Skill",
            size=22,
            color=MUTED,
        )
        g.text(
            72,
            458,
            600,
            "把陌生仓库，读成一本带地图和批注的书。",
            size=20,
            color=TEXT,
        )

        g.rule(72, 512, 640, 512, stroke=BORDER, width=1)
        g.text(72, 530, 40, "01", size=16, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(112, 528, 170, "先宏观后微观", size=16, color=TEXT)
        g.text(292, 530, 40, "02", size=16, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(332, 528, 150, "意图级注释", size=16, color=TEXT)
        g.text(494, 530, 40, "03", size=16, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(534, 528, 150, "逻辑零改动", size=16, color=TEXT)

        with g.subgroup("cover-repo-link", href=REPO_URL) as link:
            link.icon("tabler-outline/star", 72, 592, size=22, fill=GOLD, stroke_width=1.8)
            link.text(
                104,
                590,
                520,
                "github.com/WeatherCore/Code-Explain-Expert",
                size=16,
                font=FONT_MONO,
                color=MUTED,
            )
        g.text(
            72,
            626,
            560,
            "v4.0 正式目录  ·  现行 v4.1 内容  ·  MIT",
            size=16,
            font=FONT_MONO,
            color=DIM,
            letter_spacing=0.4,
        )

    # Focal visual: an open book made of code pages.
    with s.group("cover-book") as outer:
        with outer.subgroup("cover-book-inner", rotate=-2.5, pivot=(950, 360)) as g:
            # soft under-sheet to give the book a physical stack
            g.rect(688, 166, 512, 438, fill=PANEL_3, stroke=BORDER, stroke_width=1)
            g.rect(700, 152, 240, 432, fill=PANEL, stroke=BORDER_STRONG, stroke_width=1.4)
            g.rect(950, 152, 250, 432, fill=PANEL, stroke=BORDER_STRONG, stroke_width=1.4)
            g.rect(938, 150, 14, 436, fill=BG, stroke=BORDER, stroke_width=1)
            g.rule(945, 154, 945, 582, stroke=GOLD, width=1)

            # Bookmark ribbon
            g.polygon(
                [(916, 124), (936, 124), (936, 258), (926, 247), (916, 258)],
                fill=GOLD_FILL,
            )

            # Left page: the study checklist
            g.text(
                720,
                176,
                200,
                "STUDY_CHECKLIST.md",
                size=16,
                font=FONT_MONO,
                color=GOLD,
                weight="bold",
            )
            rows = [
                "第 0 步 全局认知",
                "四层分级",
                "每步自检题",
                "三条精读路径",
                "14 项机器验收",
            ]
            for i, label in enumerate(rows):
                yy = 224 + i * 42
                g.rect(720, yy + 2, 12, 12, fill="none", stroke=MUTED, stroke_width=1.2)
                g.text(742, yy - 1, 180, label, size=16, color=TEXT)

            # A small PASS stamp on the left page
            g.rect(748, 474, 150, 58, fill="none", stroke=GOLD, stroke_width=1.4)
            g.text(758, 484, 130, "14 / 14", size=26, font=FONT_MONO, color=GOLD, weight="bold")
            g.text(
                758,
                514,
                130,
                "PASS",
                size=16,
                font=FONT_MONO,
                color=GOLD,
                letter_spacing=0.4,
            )

            # Right page: intent-level comments
            g.text(
                972,
                176,
                200,
                "OrderServiceImpl.java",
                size=16,
                font=FONT_MONO,
                color=PURPLE,
                weight="bold",
            )
            code_lines = [
                ("// 幂等闸门", GOLD),
                ("PaymentRecord record =", TEXT),
                ("  paymentMapper", MUTED),
                ("    .findByOrderNo(", MUTED),
                ("      ...);", MUTED),
                ("if (record != null) {", TEXT),
                ("  // 已支付，不重复扣款", GOLD),
                ("return alreadyPaid();", MUTED),
                ("}", MUTED),
            ]
            code_block(g, 972, 224, 210, code_lines, size=16, leading=1.5)

            # Gold star on the right page
            g.icon("tabler-outline/star", 1116, 502, size=42, fill=GOLD, stroke_width=1.8)

    # Thin editorial separator and page mark
    with s.group("cover-chrome") as g:
        g.rule(676, 116, 676, 640, stroke=BORDER, width=1)

    s.save(s.project_path / "svg_output" / "01_cover.svg")
