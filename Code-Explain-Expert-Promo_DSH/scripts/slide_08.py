"""08 / Trust — six red lines, zero source-code uploads."""

from deck_common import (
    BORDER,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PANEL,
    PANEL_3,
    PURPLE,
    RED,
    TEXT,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("trust-head") as g:
        eyebrow(g, 72, 56, "TRUST LAYER / SIX RED LINES")
        g.text(
            72,
            96,
            1136,
            "把 AI 放进客户项目之前，先把红线焊死。",
            size=40,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1136,
            "v3 的一次真实事故，换来了 v4 的六条红线。",
            size=18,
            color=MUTED,
        )

    with s.group("trust-visual") as g:
        g.text(72, 200, 380, "0", size=220, font=FONT_MONO, color=PANEL_3, weight="bold", leading=1.0)
        g.icon("tabler-outline/shield-lock", 126, 236, size=224, fill=GOLD, stroke_width=1.4)
        g.text(72, 512, 380, "ZERO", size=36, font=FONT_MONO, color=GOLD, weight="bold", letter_spacing=1.0)
        g.text(72, 556, 380, "越界", size=22, color=TEXT, weight="bold")
        g.rule(72, 590, 420, 590, stroke=PURPLE, width=2)
        g.text(72, 606, 400, "源码不出本机。", size=18, color=MUTED)

    with s.group("trust-rows") as g:
        rows = [
            ("01", "不写 git", "commit / push / checkout 一律禁止，只读查询"),
            ("02", "不落中间文件", "skeleton / batch / chunks 全在 .work/<task-id>/"),
            ("03", "不上传源码", "本地处理；GitHub / 网盘 / 对象存储都不碰"),
            ("04", "不替你备份", "只提醒你自行备份，不替你做决定"),
            ("05", "不代你回滚", "只给命令，执行权在你"),
            ("06", "不覆盖已有文档", "README / Description / 清单保持原样"),
        ]
        for i, (num, label, detail) in enumerate(rows):
            yy = 184 + i * 68
            g.text(520, yy, 40, num, size=16, font=FONT_MONO, color=RED, weight="bold")
            g.text(560, yy - 4, 620, label, size=24, color=TEXT, weight="bold")
            g.text(560, yy + 30, 620, detail, size=16, color=MUTED)
            if i < len(rows) - 1:
                g.rule(520, yy + 58, 1208, yy + 58, stroke=BORDER, width=1)
        g.text(
            520,
            606,
            688,
            "源码不出本机  ·  git 只读  ·  中间产物隔离  ·  已有文档不覆盖",
            size=16,
            color=GOLD,
        )

    footer(s, 8)
    s.save(s.project_path / "svg_output" / "08_trust.svg")
