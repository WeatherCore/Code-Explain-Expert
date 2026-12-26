"""P09 — Checklist machine acceptance: 14 checks."""
from __future__ import annotations

from deck_common import *

PAGE = 9


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE VERIFY  ·  清单机器验收",
                          "14 项检查：把「全量不遗漏」变成可验证",
                          "四个数字分布在 4 个板块，删一个文件要同步改 4 处——人做不到不漂移，脚本能。")

    checks = [
        ("C1", "行格式", "层标记 / 说明 / 链接合规"),
        ("C2", "全量覆盖", "有文件没列进清单（核心承诺）"),
        ("C3", "重复条目", "同一文件列了两次"),
        ("C4", "步标题文件数", "标题写 N 文件、实际 N 条"),
        ("C5", "时间表逐行", "文件数 / 分层四列对账"),
        ("C6", "合计与总数", "合计 = 各行之和 = 条目数"),
        ("C7", "耗时合计", "耗时没重算"),
        ("C8", "附录 B 对账", "编号跳号 / 与主体对应"),
        ("C9", "自检题", "每步必须有自检题块"),
        ("C10", "三条路径", "速览 / 主线 / 全量齐备"),
        ("C11", "范围守卫", "声明只写后端却混入前端"),
        ("C12", "第 0 步四节", "一句话 / 概念表 / 主链路 / 字典"),
        ("C13", "头部声明", "覆盖范围 / 分工 / 来源"),
        ("C14", "附录 A", "『配置与数据文件』存在"),
    ]

    cols, gap = 2, 12
    cw = (CONTENT_W - gap) / cols
    ch = 52
    top = body_y - 4
    for i, (cid, name, desc) in enumerate(checks):
        r, c = divmod(i, cols)
        x = MARGIN + c * (cw + gap)
        y = top + r * (ch + 8)
        with s.group(f"chk-{cid}") as g:
            g.preset("roundRect", x, y, cw, ch, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.preset("roundRect", x + 10, y + 12, 44, 28, fill=GREEN_DEEP,
                     stroke=GREEN, stroke_width=1)
            g.text(x + 10, y + 12, 44, cid, size=13, font=MONO, color=GREEN,
                   weight="bold", align="center", valign="middle", box_h=28)
            g.text(x + 64, y + 6, 176, name, size=17, font=FONT, color=TEXT,
                   weight="bold")
            g.text(x + 64, y + 28, cw - 80, desc, size=16, font=FONT,
                   color=MUTED)

    # bottom verdict strip
    with s.group("verify-verdict") as g:
        vy = top + 7 * (ch + 8) + 6
        g.preset("roundRect", MARGIN, vy, CONTENT_W, 50, fill=GREEN_DEEP,
                 stroke="#86C79A", stroke_width=1)
        g.icon("tabler-outline/check", MARGIN + 18, vy + 11, size=28, fill=GREEN,
               stroke_width=2)
        g.text(MARGIN + 58, vy + 12, CONTENT_W - 80,
               "FAIL 必须清零才交付；WARN 需逐条说明理由（W4 路径大小写不一致为 FAIL 级）。",
               size=18, font=FONT, color=GREEN_SOFT, weight="bold")

    footer(s, PAGE)
    s.save(SVG_OUT / "09_verify.svg")
