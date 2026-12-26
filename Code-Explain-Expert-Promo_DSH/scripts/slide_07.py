"""07 / Intent-level comments — the same line, a different reader."""

from deck_common import (
    BORDER,
    FONT_BODY,
    FONT_MONO,
    GOLD,
    MUTED,
    PANEL,
    RED,
    TEXT,
    code_block,
    eyebrow,
    footer,
    make_slide,
)


def build():
    s = make_slide(role="content")

    with s.group("comments-head") as g:
        eyebrow(g, 72, 56, "ARTIFACT 02 / INTENT-LEVEL COMMENTS")
        g.text(
            72,
            96,
            1136,
            "意图级注释：解释为什么，而不是复述做了什么。",
            size=38,
            font=FONT_BODY,
            weight="bold",
            color=TEXT,
        )
        g.text(
            72,
            148,
            1136,
            "同一条代码，两种注释。差别不是字数，是读者能不能少踩一次坑。",
            size=18,
            color=MUTED,
        )

    with s.group("comments-before") as g:
        g.rect(72, 196, 548, 320, fill=PANEL, stroke=RED, stroke_width=1.2)
        g.icon("tabler-outline/x", 96, 212, size=24, fill=RED, stroke_width=2.2)
        g.text(128, 208, 200, "流水账", size=20, color=RED, weight="bold")
        g.text(240, 212, 340, "删掉注释，信息零损失", size=16, color=MUTED)
        before = [
            ("// 调用 find 方法查订单", RED),
            ("PaymentRecord record =", TEXT),
            ("    paymentMapper.findByOrderNo(...);", MUTED),
            ("// 如果 record 为空", RED),
            ("if (record == null) {", TEXT),
            ("    // 创建新订单", RED),
            ("    return createNewOrder(request);", MUTED),
            ("}", MUTED),
        ]
        code_block(g, 96, 248, 500, before, size=16, leading=1.45)
        g.text(96, 480, 500, "读完只知道「它调用了 find」。", size=16, color=RED)

    with s.group("comments-after") as g:
        g.rect(660, 196, 548, 320, fill=PANEL, stroke=GOLD, stroke_width=1.2)
        g.icon("tabler-outline/circle-check", 684, 212, size=24, fill=GOLD, stroke_width=2.2)
        g.text(716, 208, 200, "意图级", size=20, color=GOLD, weight="bold")
        g.text(820, 212, 360, "为什么存在 · 什么约束 · 哪里有坑", size=16, color=MUTED)
        after = [
            ("// 幂等闸门：网关回调可能重试，", GOLD),
            ("// 同单号二次进入直接返回，避免重复扣款", GOLD),
            ("PaymentRecord record =", TEXT),
            ("    paymentMapper.findByOrderNo(...);", MUTED),
            ("if (record != null) {", TEXT),
            ("    // 已支付/处理中的订单不允许重复发起，", GOLD),
            ("    // 与网关侧 dedup_key 双保险", GOLD),
            ("    return PaymentResult.alreadyPaid();", MUTED),
            ("}", MUTED),
        ]
        code_block(g, 684, 248, 500, after, size=16, leading=1.45)
        g.text(684, 480, 500, "读完知道「为什么不能重复扣款」。", size=16, color=GOLD)

    with s.group("comments-arrow") as g:
        g.icon("tabler-outline/arrow-right", 624, 330, size=32, fill=GOLD, stroke_width=2)

    with s.group("comments-density") as g:
        g.rule(72, 540, 1208, 540, stroke=BORDER, width=1)
        g.text(
            72,
            552,
            1136,
            "密度三门槛  /  单文件判定  ·  不达标不算完成",
            size=16,
            font=FONT_MONO,
            color=GOLD,
            weight="bold",
            letter_spacing=0.3,
        )
        metrics = [
            ("100%", "函数级注释覆盖率"),
            ("≥ 90%", "关键逻辑行覆盖率"),
            ("≥ 0.8", "注释 / 代码比"),
        ]
        for i, (value, label) in enumerate(metrics):
            x = 72 + i * 380
            g.text(x, 580, 330, value, size=28, font=FONT_MONO, color=TEXT, weight="bold")
            g.text(x, 618, 330, label, size=16, color=MUTED)
        g.text(
            72,
            654,
            1136,
            "只加注释，不改逻辑；字符串字面量也校验（Python docstring 除外）。",
            size=16,
            color=MUTED,
        )

    footer(s, 7)
    s.save(s.project_path / "svg_output" / "07_comments.svg")
