"""06 / STUDY_CHECKLIST — the map and the progress book."""

from deck_common import (
    BORDER,
    BORDER_STRONG,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PANEL,
    PANEL_2,
    PURPLE,
    TEXT,
    DIM,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("checklist-head") as g:
        eyebrow(g, 72, 56, "ARTIFACT 01 / STUDY_CHECKLIST.MD")
        g.text(
            72,
            96,
            1136,
            "把 770 个文件，变成一张可打勾的路线。",
            size=38,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1136,
            "第 0 步先建立全局认知；第 1…N 步把每个文件放到该读的位置。",
            size=18,
            color=MUTED,
        )

    with s.group("checklist-page") as g:
        g.rect(72, 196, 620, 384, fill=PANEL, stroke=BORDER_STRONG, stroke_width=1.4)
        g.text(96, 212, 400, "STUDY_CHECKLIST.md", size=16, font=FONT_MONO, color=GOLD, weight="bold")
        g.icon("tabler-outline/checklist", 636, 208, size=28, fill=GOLD, stroke_width=1.8)
        g.text(96, 242, 540, "第 0 步 / 全局认知", size=24, color=TEXT, weight="bold")
        rows = [
            "项目一句话 + 技术栈",
            "核心概念表（每个概念落到文件）",
            "主链路编号链（≤ 8 站）",
            "项目字典表（key / 错误码 / 枚举）",
        ]
        for i, label in enumerate(rows):
            yy = 286 + i * 34
            g.icon("tabler-outline/circle-check", 96, yy - 2, size=20, fill=GOLD, stroke_width=2)
            g.text(126, yy - 4, 540, label, size=18, color=TEXT)
        g.rule(96, 420, 668, 420, stroke=BORDER, width=1)
        g.text(96, 436, 540, "第 1…N 步 / 逐文件路线", size=22, color=TEXT, weight="bold")
        checklist_rows = [
            "⭐⭐ VoucherOrderServiceImpl.java — 秒杀总指挥：预热 → Lua → MQ",
            "⭐ QueueConfig.java — MQ 拓扑：TTL + 死信路由",
            "· Shop.java — PO：tb_shop 表（含经纬度）",
        ]
        for i, label in enumerate(checklist_rows):
            yy = 474 + i * 34
            g.rect(96, yy + 2, 13, 13, fill="none", stroke=MUTED, stroke_width=1.2)
            g.text(120, yy - 2, 552, label, size=16, color=TEXT)

    with s.group("checklist-tiers") as g:
        g.text(720, 212, 300, "4 层分级", size=16, font=FONT_MONO, color=GOLD, weight="bold", letter_spacing=0.8)
        tiers = [
            ("⭐⭐", "必读·核心", "逐行精读 30–60 分钟"),
            ("⭐", "必读", "逐行精读 15–30 分钟"),
            ("·", "选读", "类头 + 关键方法 5–15 分钟"),
            ("○", "薄文件", "类注释一句话 1–3 分钟"),
            ("T", "测试", "验证理解，可后读 3–10 分钟"),
        ]
        for i, (mark, label, note) in enumerate(tiers):
            yy = 244 + i * 42
            g.text(720, yy, 50, mark, size=20, color=GOLD, weight="bold")
            g.text(770, yy, 150, label, size=20, color=TEXT, weight="bold")
            g.text(910, yy + 3, 298, note, size=16, color=MUTED)
            if i < len(tiers) - 1:
                g.rule(720, yy + 28, 1208, yy + 28, stroke=BORDER, width=1)

    with s.group("checklist-proof") as g:
        g.rect(720, 448, 488, 140, fill=PANEL_2, stroke=GOLD, stroke_width=1.4)
        g.text(744, 454, 300, "14 / 14", size=54, font=FONT_MONO, color=GOLD, weight="bold")
        g.text(1110, 458, 70, "C1–C14", size=16, font=FONT_MONO, color=PURPLE, align="end", weight="bold")
        g.text(744, 538, 400, "清单机器验收 PASS", size=18, color=TEXT, weight="bold")
        g.text(744, 564, 430, "75 文件 Java 秒杀项目样例", size=16, color=MUTED)

    with s.group("checklist-paths") as g:
        g.text(72, 608, 180, "三条精读路径", size=16, font=FONT_MONO, color=GOLD, weight="bold")
        paths = [
            ("速览 ≈ 60%", "面试前 3–4 天"),
            ("主线 7–8 天", "推荐路线"),
            ("全量 ≈ 14 天", "压测 + 改造记录"),
        ]
        for i, (title, note) in enumerate(paths):
            x = 280 + i * 310
            g.text(x, 604, 290, title, size=18, color=TEXT, weight="bold")
            g.text(x, 632, 290, note, size=16, color=MUTED)

    footer(s, 6)
    s.save(s.project_path / "svg_output" / "06_checklist.svg")
