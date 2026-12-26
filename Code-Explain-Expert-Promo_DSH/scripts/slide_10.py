"""10 / Audience — four ways to read the same repository."""

from deck_common import (
    BLACK,
    BORDER,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    GOLD_FILL,
    MUTED,
    PANEL,
    PURPLE,
    TEXT,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("audience-head") as g:
        eyebrow(g, 72, 56, "WHO IT'S FOR / 04")
        g.text(72, 96, 1136, "谁需要它？", size=48, font=FONT_BODY, weight="bold", color=TEXT)
        g.text(
            72,
            156,
            1136,
            "同一个仓库，四种完全不同的读法。",
            size=18,
            color=MUTED,
        )

    blocks = [
        {
            "x": 72,
            "y": 206,
            "fill": PANEL,
            "border": BORDER,
            "num_color": GOLD,
            "text_color": TEXT,
            "muted_color": MUTED,
            "num": "01",
            "title": "接手遗留项目",
            "body": "先把地图画出来，再决定从哪读。",
            "note": "不用从头硬啃 770 个文件。",
            "icon": "tabler-outline/folder",
            "icon_color": GOLD,
        },
        {
            "x": 648,
            "y": 206,
            "fill": GOLD_FILL,
            "border": GOLD_FILL,
            "num_color": BLACK,
            "text_color": BLACK,
            "muted_color": BLACK,
            "num": "02",
            "title": "团队交接",
            "body": "让下一个人不用靠口头传承。",
            "note": "清单、注释、门面文档，一次交付。",
            "icon": "tabler-outline/users",
            "icon_color": BLACK,
        },
        {
            "x": 72,
            "y": 430,
            "fill": PANEL,
            "border": BORDER,
            "num_color": PURPLE,
            "text_color": TEXT,
            "muted_color": MUTED,
            "num": "03",
            "title": "代码审计",
            "body": "注释有证据链，路径可追溯。",
            "note": "机制描述能回到骨架行号 / 类名 / 方法。",
            "icon": "tabler-outline/shield-check",
            "icon_color": PURPLE,
            "bar": PURPLE,
        },
        {
            "x": 648,
            "y": 430,
            "fill": PANEL,
            "border": BORDER,
            "num_color": GOLD,
            "text_color": TEXT,
            "muted_color": MUTED,
            "num": "04",
            "title": "面试冲刺",
            "body": "按路线读，不靠运气。",
            "note": "3–4 天速览 / 7–8 天主线 / 14 天全量。",
            "icon": "tabler-outline/target",
            "icon_color": GOLD,
            "bar": GOLD_FILL,
        },
    ]

    for i, block in enumerate(blocks):
        with s.group(f"audience-block-{i + 1}") as g:
            g.rect(block["x"], block["y"], 560, 200, fill=block["fill"], stroke=block["border"], stroke_width=1.2)
            if block.get("bar"):
                g.rect(block["x"], block["y"], 5, 200, fill=block["bar"])
            x = block["x"] + 24
            y = block["y"]
            g.text(x, y + 16, 80, block["num"], size=16, font=FONT_MONO, color=block["num_color"], weight="bold")
            g.text(x, y + 44, 500, block["title"], size=28, color=block["text_color"], weight="bold")
            g.text(x, y + 90, 500, block["body"], size=18, color=block["text_color"])
            g.text(x, y + 122, 500, block["note"], size=18, color=block["muted_color"])
            g.icon(block["icon"], block["x"] + 488, y + 148, size=38, fill=block["icon_color"], stroke_width=1.8)

    footer(s, 10)
    s.save(s.project_path / "svg_output" / "10_audience.svg")
