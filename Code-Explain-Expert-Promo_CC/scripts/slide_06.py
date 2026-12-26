"""P06 — Intent-level vs log-book comments (the before/after)."""
from __future__ import annotations

from deck_common import *

PAGE = 6


def _code_panel(s, x, y, w, h, slug, label, tag_text, tag_color, tag_fill, rows,
                accent):
    """A code panel with mono lines; rows = [(indent, text, kind)]."""
    with s.group(f"panel-{slug}") as g:
        g.preset("roundRect", x, y, w, h, fill=SURFACE, stroke=BORDER, stroke_width=1)
        g.preset("roundRect", x, y, w, 48, fill=CARD, stroke=BORDER, stroke_width=1)
        g.text(x + 18, y, 240, label, size=15, font=MONO, color=MUTED,
               valign="middle", box_h=48, letter_spacing=1)
        tag(g, x + w - 136, y + 12, tag_text, color=tag_color, fill=tag_fill,
            size=12)
        ly = y + 70
        for indent, text, kind in rows:
            color = {"comment": GREEN_SOFT if accent == "good" else "#64748B",
                     "code": TEXT}[kind]
            g.text(x + 20 + indent * 18, ly, w - 40 - indent * 18, text,
                   size=17, font=MONO, color=color, leading=1.5)
            ly += 38


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE ANNOTATION  ·  意图级 vs 流水账",
                          "同样的代码，两种注释差在哪",
                          "删掉注释，读者信息零损失 = 流水账；解释“为什么、有什么坑” = 意图级。")

    gap = 32
    w = (CONTENT_W - gap) / 2
    h = 340
    y = body_y - 6

    bad = [
        (0, "// 调用 find 方法查订单", "comment"),
        (0, "PaymentRecord r = mapper.find(orderNo);", "code"),
        (0, "// 如果 record 为空", "comment"),
        (0, "if (r == null) {", "code"),
        (1, "// 创建新订单", "comment"),
        (1, "return createNewOrder(req);", "code"),
        (0, "}", "code"),
    ]
    good = [
        (0, "// 幂等闸门：网关回调可能重试", "comment"),
        (0, "// 同单号二次进入直接返回", "comment"),
        (0, "PaymentRecord r = mapper.find(orderNo);", "code"),
        (0, "if (r != null) {", "code"),
        (1, "// 先锁后扣：防并发扣款竞态", "comment"),
        (1, "return PaymentResult.alreadyPaid();", "code"),
        (0, "}", "code"),
    ]

    _code_panel(s, MARGIN, y, w, h, "bad", "BAD  ·  流水账", "删掉无损失", RED,
                RED_DEEP, bad, "bad")
    _code_panel(s, MARGIN + w + gap, y, w, h, "good", "GOOD  ·  意图级", "解释为什么",
                GREEN, GREEN_DEEP, good, "good")

    # --- Bottom: three signals of a real intent comment ---------------------
    y2 = y + h + 26
    with s.group("signals") as g:
        g.text(MARGIN, y2, 600, "真正有价值的注释，至少带一个信号", size=19,
               font=FONT, color=TEXT, weight="bold")
        items = [
            ("为什么这样写", "反事实：不这样会出什么问题", GREEN),
            ("边界与并发", "重试 / 竞态 / 空值 / 状态迁移", CYAN),
            ("坑与取舍", "常量、历史遗留、无人消费的分支", AMBER),
        ]
        cw = (CONTENT_W - 2 * 16) / 3
        for i, (head, desc, color) in enumerate(items):
            cx = MARGIN + i * (cw + 16)
            g.preset("roundRect", cx, y2 + 36, cw, 76, fill=SURFACE,
                     stroke=BORDER, stroke_width=1)
            g.rect(cx, y2 + 36, 3, 76, fill=color, stroke="none")
            g.text(cx + 18, y2 + 46, cw - 36, head, size=19, font=FONT,
                   color=color, weight="bold")
            g.text(cx + 18, y2 + 74, cw - 36, desc, size=16, font=FONT,
                   color=MUTED)

    footer(s, PAGE)
    s.save(SVG_OUT / "06_annotation.svg")
