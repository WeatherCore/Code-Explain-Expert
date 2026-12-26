"""09 / Proof — measured, not claimed."""

from deck_common import (
    BLACK,
    BORDER,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    GREEN,
    GREEN_FILL,
    MUTED,
    PANEL,
    PURPLE,
    PURPLE_FILL,
    TEXT,
    BLUE,
    BLUE_FILL,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("proof-head") as g:
        eyebrow(g, 72, 56, "PROOF / MEASURED")
        g.text(
            72,
            96,
            1136,
            "可信不是形容词，是机器验收的结果。",
            size=40,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1136,
            "数字不是装饰：它们来自仓库里的脚本、测试和样例。",
            size=18,
            color=MUTED,
        )

    with s.group("proof-tests") as g:
        g.text(72, 178, 500, "352", size=160, font=FONT_MONO, color=GOLD, weight="bold", leading=1.0)
        g.text(72, 382, 500, "项自动化测试", size=24, color=TEXT, weight="bold")
        g.text(72, 416, 500, "7 套测试脚本", size=16, color=MUTED)

    with s.group("proof-checklist") as g:
        g.text(760, 184, 448, "14 / 14", size=80, font=FONT_MONO, color=PURPLE, weight="bold", leading=1.0)
        g.text(760, 318, 420, "清单机器验收", size=24, color=TEXT, weight="bold")
        g.text(760, 352, 430, "75 文件 Java 秒杀项目样例", size=16, color=MUTED)

    with s.group("proof-bar") as g:
        segments = [
            (44, "冒烟", GOLD_FILL),
            (91, "清单", PURPLE_FILL),
            (73, "注释", BLUE_FILL),
            (57, "骨架", GREEN_FILL),
            (43, "并发", GOLD_FILL),
            (22, "取源", PURPLE_FILL),
            (22, "切块", BLUE_FILL),
        ]
        x = 72
        y = 452
        h = 30
        for count, label, color in segments:
            width = round(count * 1112 / 352)
            g.rect(x, y, width, h, fill=color)
            g.text(
                x + width / 2,
                y + 6,
                60,
                str(count),
                size=16,
                font=FONT_MONO,
                color=BLACK,
                weight="bold",
                align="center",
            )
            g.text(x, y + 42, width + 8, label, size=16, color=MUTED)
            x += width + 4
        g.text(
            72,
            520,
            1136,
            "测试数量来自 7 个测试脚本的实测输出",
            size=16,
            font=FONT_MONO,
            color=MUTED,
        )

    with s.group("proof-ledger") as g:
        g.rule(72, 548, 1208, 548, stroke=BORDER, width=1)
        g.rule(332, 562, 332, 646, stroke=BORDER, width=1)
        g.rule(620, 562, 620, 646, stroke=BORDER, width=1)
        g.rule(908, 562, 908, 646, stroke=BORDER, width=1)
        items = [
            ("14", "种语言", "骨架提取"),
            ("55+", "Agent 运行时", "Claude Code / Codex / Cursor…"),
            ("5", "个确定性脚本", "纯 Python 标准库"),
            ("0", "个 pip 依赖", "Python 3.8+"),
        ]
        for i, (value, label, note) in enumerate(items):
            x = 72 + i * 288
            g.text(x, 558, 250, value, size=38, font=FONT_MONO, color=GOLD, weight="bold")
            g.text(x, 602, 250, label, size=16, color=TEXT, weight="bold")
            g.text(x, 628, 250, note, size=16, color=MUTED)

    footer(s, 9)
    s.save(s.project_path / "svg_output" / "09_proof.svg")
