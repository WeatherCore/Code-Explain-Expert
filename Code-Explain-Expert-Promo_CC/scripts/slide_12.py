"""P12 — Version evolution: v1 to v4.1, a timeline."""
from __future__ import annotations

from deck_common import *

PAGE = 12


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE EVOLUTION  ·  版本演进",
                          "四个版本，从「能注释」到「可验收」",
                          "每个版本留下的都是真实教训：丢了什么、找回什么、修掉什么。")

    versions = [
        ("v1.0", "双语言注释", "Java / Python · 备份护栏 + hash 兜底",
         "缺决策树 / 验证，无黄金样例", "归档", MUTED),
        ("v2.0", "14 语言骨架", "依赖图 + 黄金风格样例",
         "丢失 v1 备份护栏，Python 退化为正则", "归档", MUTED),
        ("v3.0", "工程补强", "找回 v1 全部 5 处补强 · 修复 9 个 bug",
         "新增 limitations.md 已知限制", "归档", CYAN),
        ("v4.1", "逐文件精读清单", "第 0 步自足认知 + 14 项机器验收",
         "352 项测试全部通过 · Lua 支持", "正式版", GREEN),
    ]

    gap = 16
    cw = (CONTENT_W - gap * 3) / 4
    top = body_y + 4
    ch = 282
    for i, (ver, head, good, note, status, color) in enumerate(versions):
        x = MARGIN + i * (cw + gap)
        last = i == 3
        with s.group(f"ver-{i}") as g:
            g.preset("roundRect", x, top, cw, ch,
                     fill=GREEN_DEEP if last else SURFACE,
                     stroke="#86C79A" if last else BORDER, stroke_width=1)
            g.rect(x, top, cw, 4, fill=color, stroke="none")
            g.text(x + 18, top + 18, cw - 90, ver, size=30, font=HEAD, color=color,
                   weight="bold")
            tag(g, x + cw - 82, top + 24, status,
                color=color if last else MUTED,
                fill=GREEN_DEEP if last else SURFACE, size=11)
            g.text(x + 18, top + 62, cw - 36, head, size=18, font=FONT,
                   color=TEXT if last else MUTED, weight="bold")
            g.text(x + 18, top + 96, cw - 36, good, size=16, font=FONT,
                   color=MUTED if not last else GREEN_SOFT, leading=1.4)
            # divider + note
            g.rule(x + 18, top + 222, x + cw - 18, top + 222, stroke=BORDER, width=1)
            g.text(x + 18, top + 234, cw - 36, note, size=15, font=FONT,
                   color=MUTED, leading=1.4)

    # --- Bottom: what v4.1 added ---------------------------------------------
    with s.group("v41-additions") as g:
        by = top + ch + 22
        added = [
            ("精读清单", "导航与进度统一由清单承担", "map"),
            ("14 项验收", "C1–C14，FAIL 清零才交付", "check"),
            ("Lua 支持", "extract_skeleton 新增 .lua", "code"),
            ("352 测试", "7 套测试全部通过", "star"),
        ]
        aw = (CONTENT_W - 18 * 3) / 4
        for i, (head, desc, icon) in enumerate(added):
            ax = MARGIN + i * (aw + 18)
            g.preset("roundRect", ax, by, aw, 102, fill=CARD, stroke=BORDER,
                     stroke_width=1)
            g.icon(f"tabler-outline/{icon}", ax + 16, by + 14, size=26,
                   fill=GREEN, stroke_width=1.8)
            g.text(ax + 50, by + 16, aw - 60, head, size=18, font=FONT,
                   color=TEXT, weight="bold")
            g.text(ax + 16, by + 56, aw - 32, desc, size=16, font=FONT,
                   color=MUTED, leading=1.4)

    footer(s, PAGE)
    s.save(SVG_OUT / "12_evolution.svg")
