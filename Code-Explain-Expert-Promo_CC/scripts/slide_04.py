"""P04 — STUDY_CHECKLIST.md: the unique navigation document."""
from __future__ import annotations

from deck_common import *

PAGE = 4


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE MAP  ·  逐文件精读清单",
                          "STUDY_CHECKLIST.md：一份自带全局认知的路线表",
                          "第 0 步讲清“这项目是什么”，第 1–N 步回答“从哪读、读到哪、还有多少没读”。")

    # --- Left: document anatomy (the seven-block skeleton) ------------------
    with s.group("checklist-anatomy") as g:
        x, w = MARGIN, 620
        g.text(x, body_y, w, "清单长这样 · 七板块结构", size=16, font=FONT,
               color=DIM, letter_spacing=1)
        blocks = [
            ("头部三行声明", "覆盖范围 / 分工定位 / 说明来源", MUTED, 44),
            ("一、使用说明", "4 层分级表 + 勾选规则 + 时间估算总表", MUTED, 44),
            ("第 0 步 全局认知", "项目一句话 + 核心概念表 + 主链路 + 字典表", GREEN, 44),
            ("第 1…N 步 模块清单", "每文件一行：标记 → 链接 → 说明", TEXT, 44),
            ("附录 A", "配置与数据文件", MUTED, 44),
            ("附录 B", "全量核对表（折叠，编号 1..N）", MUTED, 44),
            ("附录 C", "三条精读路径：速览 / 主线 / 全量", CYAN, 44),
        ]
        y = body_y + 30
        for i, (name, desc, col, h) in enumerate(blocks):
            is_key = i in (2, 3)
            g.preset("roundRect", x, y, w, h,
                     fill=GREEN_DEEP if i == 2 else (CARD if is_key else SURFACE),
                     stroke="#86C79A" if i == 2 else BORDER, stroke_width=1)
            g.text(x + 14, y, 40, f"{i + 1:02d}", size=15, font=MONO,
                   color=GREEN if i == 2 else MUTED, weight="bold",
                   valign="middle", box_h=h)
            g.text(x + 58, y, 196, name, size=18, font=FONT,
                   color=TEXT if is_key else MUTED, weight="bold",
                   valign="middle", box_h=h)
            g.text(x + 248, y, w - 260, desc, size=16, font=FONT, color=col,
                   valign="middle", box_h=h)
            y += h + 10

    # --- Right: the four commitments -----------------------------------------
    with s.group("checklist-promises") as g:
        x = 744
        w = W - MARGIN - x
        g.text(x, body_y, w, "四条不可让渡的承诺", size=16, font=FONT,
               color=DIM, letter_spacing=1)
        promises = [
            ("全量覆盖", "骨架里的文件一个不漏，能回答“还有多少没读”。", "stack-2"),
            ("数字自洽", "步标题、时间表、附录 B、头部总数四处吻合。", "numbers"),
            ("每题可判分", "每步 2–5 道自检题，答不出就回炉重读。", "target"),
            ("导航自足", "只读这一份清单就能建立全局心智。", "compass"),
        ]
        y = body_y + 30
        for i, (head, desc, icon) in enumerate(promises):
            g.preset("roundRect", x, y, w, 96, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.icon(f"tabler-outline/{icon}", x + 16, y + 30, size=30, fill=CYAN,
                   stroke_width=1.8)
            g.text(x + 60, y + 18, w - 76, head, size=20, font=FONT, color=TEXT,
                   weight="bold")
            g.text(x + 60, y + 54, w - 78, desc, size=16, font=FONT, color=MUTED,
                   leading=1.4)
            y += 106

    footer(s, PAGE)
    s.save(SVG_OUT / "04_checklist.svg")
