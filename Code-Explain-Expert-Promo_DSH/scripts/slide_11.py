"""11 / Quick start — install in one sentence or one command."""

from deck_common import (
    BLACK,
    BORDER,
    BORDER_STRONG,
    DIM,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    GREEN,
    MUTED,
    PANEL,
    PANEL_3,
    RED,
    TEXT,
    code_block,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("start-head") as g:
        eyebrow(g, 72, 56, "GET STARTED / 3 STEPS")
        g.text(
            72,
            96,
            1136,
            "现在就能用：一句话，或者一条命令。",
            size=40,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1136,
            "Skill 本体是 Markdown；5 个脚本负责确定性校验。",
            size=18,
            color=MUTED,
        )

    with s.group("start-terminal") as g:
        g.rect(72, 196, 650, 320, fill=PANEL, stroke=BORDER_STRONG, stroke_width=1.2)
        g.rect(72, 196, 650, 34, fill=PANEL_3)
        g.circle(94, 213, 5, fill=RED)
        g.circle(112, 213, 5, fill=GOLD)
        g.circle(130, 213, 5, fill=GREEN)
        g.text(152, 203, 500, "code-explain-expert — bash", size=16, font=FONT_MONO, color=MUTED)
        terminal = [
            ("# 1 / 让 Agent 安装", GREEN),
            ("帮我安装这个 skill：", TEXT),
            ("https://github.com/WeatherCore/Code-Explain-Expert", TEXT),
            ("", TEXT),
            ("# 2 / 或通用 CLI（55+ runtime）", GREEN),
            ("npx skills add WeatherCore/Code-Explain-Expert", TEXT),
            ("", TEXT),
            ("# 3 / 然后，直接开口", GREEN),
            ("> 通读这个项目，给核心业务模块加上中文业务注释", GOLD),
        ]
        code_block(g, 96, 244, 600, terminal, size=17, leading=1.5)

    with s.group("start-cta", href="https://github.com/WeatherCore/Code-Explain-Expert") as g:
        g.rect(72, 540, 650, 80, fill=GOLD_FILL)
        g.icon("tabler-outline/star", 96, 560, size=32, fill=BLACK, stroke_width=2)
        g.text(
            144,
            550,
            550,
            "GitHub → WeatherCore/Code-Explain-Expert",
            size=20,
            font=FONT_MONO,
            color=BLACK,
            weight="bold",
        )
        g.text(
            144,
            584,
            550,
            "点一个 Star，让下一个接手的人少踩一天坑",
            size=16,
            color=BLACK,
        )

    with s.group("start-requirements") as g:
        g.rect(760, 196, 448, 210, fill=PANEL, stroke=BORDER, stroke_width=1.2)
        g.text(784, 212, 360, "REQUIREMENTS", size=16, font=FONT_MONO, color=GOLD, weight="bold", letter_spacing=0.8)
        reqs = [
            ("tabler-outline/device-laptop", "Python 3.8+ / 零 pip 依赖"),
            ("tabler-outline/puzzle", "55+ Agent 运行时 / Claude Code · Codex"),
            ("tabler-outline/terminal", "5 个脚本：骨架 / 取源 / 切块 / 验收"),
            ("tabler-outline/shield-check", "写入前确认 / 待改清单 + 备份提醒"),
        ]
        for i, (icon, label) in enumerate(reqs):
            yy = 248 + i * 42
            g.icon(icon, 784, yy - 2, size=24, fill=GOLD, stroke_width=1.8)
            g.text(818, yy - 4, 372, label, size=16, color=TEXT)

    with s.group("start-modes") as g:
        g.rect(760, 426, 448, 154, fill=PANEL, stroke=BORDER, stroke_width=1.2)
        g.text(784, 442, 360, "6 个入口", size=16, font=FONT_MONO, color=GOLD, weight="bold", letter_spacing=0.8)
        modes = [
            ("A", "全量填充"),
            ("B", "定向攻坚"),
            ("C", "链路追踪"),
            ("D", "README"),
            ("E", "Description"),
            ("F", "精读清单"),
        ]
        for i, (letter, label) in enumerate(modes):
            col = i % 2
            row = i // 2
            x = 784 + col * 208
            y = 478 + row * 32
            g.text(x, y, 24, letter, size=16, font=FONT_MONO, color=GOLD, weight="bold")
            g.text(x + 28, y, 170, label, size=16, color=TEXT)

    with s.group("start-note") as g:
        g.text(
            72,
            636,
            1136,
            "写入前必先给你待改清单，确认后才动笔。",
            size=16,
            color=MUTED,
        )

    footer(s, 11)
    s.save(s.project_path / "svg_output" / "11_start.svg")
