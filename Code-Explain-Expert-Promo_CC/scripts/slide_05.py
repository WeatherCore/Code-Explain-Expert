"""P05 — Four-tier grading: turn 770 files into "read these 85"."""
from __future__ import annotations

from deck_common import *

PAGE = 5


def _tier_row(s, x, y, w, mark, label, desc, read, time, color, idx):
    """One tier row: mark + time | label | criteria | reading-mode pill."""
    h = 88
    with s.group(f"tier-{idx}") as g:
        g.preset("roundRect", x, y, w, h, fill=SURFACE, stroke=BORDER, stroke_width=1)
        g.rect(x, y, 4, h, fill=color, stroke="none")
        g.text(x + 22, y + 8, 80, mark, size=26, font=FONT, color=color,
               weight="bold")
        g.text(x + 22, y + 48, 130, time, size=15, font=MONO, color=MUTED)
        g.text(x + 150, y + 10, 200, label, size=22, font=FONT, color=TEXT,
               weight="bold")
        g.text(x + 150, y + 46, 720, desc, size=17, font=FONT, color=MUTED,
               leading=1.35)
        tag(g, x + w - 200, y + 30, read, color=color, fill=SURFACE, size=13)


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE MAP  ·  四层分级",
                          "把「770 个文件」变成「必读 85 个」",
                          "每个文件按判据贴一个标记，说明密度按层递减——⭐⭐ 给机制链与坑，○ 一句短标签就够。")

    w = CONTENT_W
    rows = [
        ("⭐⭐", "必读·核心",
         "核心业务逻辑 / 并发机制 / 编排中心（秒杀编排、缓存模板、MQ 消费、分布式锁）",
         "逐行精读", "30–60 分钟", GREEN),
        ("⭐", "必读",
         "入口 / 契约 / 机制文件（Controller、拦截器、启动类、配置中心、全局异常）",
         "逐行精读", "15–30 分钟", CYAN),
        ("·", "选读",
         "含业务逻辑但非核心（辅助 Service、工具类、上传、加解密）",
         "读关键方法", "5–15 分钟", VIOLET),
        ("○", "薄文件",
         "方法名自解释（PO / DTO / Mapper 接口 / 空壳实现 / 常量）",
         "读一句话", "1–3 分钟", AMBER),
        ("T", "测试",
         "test / spec 目录下（需 --include-tests 重跑骨架）",
         "验证理解用", "3–10 分钟", "#64748B"),
    ]
    y = body_y
    for i, (mark, label, desc, read, time, color) in enumerate(rows):
        _tier_row(s, MARGIN, y, w, mark, label, desc, read, time, color, i + 1)
        y += 96

    footer(s, PAGE)
    s.save(SVG_OUT / "05_tiers.svg")
