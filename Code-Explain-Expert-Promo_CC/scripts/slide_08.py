"""P08 — Six red lines: client-project protection."""
from __future__ import annotations

from deck_common import *

PAGE = 8


def build() -> None:
    s = Slide(W, H, project_path=PROJECT, role="content", lang="zh-CN",
              bg=BG, font=FONT)
    body_y = title_block(s, "THE RED LINE  ·  客户项目保护",
                          "六条红线：违反即事故",
                          "v3 曾发生「客户项目被误传远端」事故，v4.0 因此全面加固——每一条都写进验证清单可自查。",
                          accent=RED)

    rules = [
        ("01", "不执行任何 git 写操作",
         "commit / push / stash / branch / checkout / reset… 一律禁止，只允许只读查询", "git-branch"),
        ("02", "不污染客户项目目录",
         ".bak / skeleton.json / chunks.json 全部落 skill 目录 .work/，完成后清理", "hash"),
        ("03", "不上传任何远端",
         "GitHub / GitLab / Gitee / 内部 Git / 网盘 / 对象存储，一个都不碰", "cloud-off"),
        ("04", "不替用户做备份决策",
         "备份与版本控制由用户负责，skill 只告知待改清单 + 提醒自行备份", "shield"),
        ("05", "回滚由用户主导",
         "只提示命令（git checkout -- <files>），绝不代为执行", "refresh"),
        ("06", "已有文档绝不覆盖",
         "已有 README / Description 等保持原样；更新只补缺失章节", "file-text"),
    ]
    cols, gap = 3, 20
    cw = (CONTENT_W - gap * (cols - 1)) / cols
    ch = 146
    for i, (num, head, desc, icon) in enumerate(rules):
        r, c = divmod(i, cols)
        x = MARGIN + c * (cw + gap)
        y = body_y + r * (ch + gap)
        with s.group(f"rule-{num}") as g:
            g.preset("roundRect", x, y, cw, ch, fill=SURFACE, stroke=BORDER,
                     stroke_width=1)
            g.rect(x, y, cw, 3, fill=RED, stroke="none")
            g.text(x + 18, y + 20, 44, num, size=13, font=MONO, color=RED,
                   weight="bold", letter_spacing=1)
            g.icon(f"tabler-outline/{icon}", x + cw - 46, y + 16, size=28,
                   fill=RED, stroke_width=1.8)
            g.text(x + 18, y + 44, cw - 36, head, size=19, font=FONT, color=TEXT,
                   weight="bold", leading=1.3)
            g.text(x + 18, y + 78, cw - 36, desc, size=16, font=FONT,
                   color=MUTED, leading=1.45)

    footer(s, PAGE)
    s.save(SVG_OUT / "08_redlines.svg")
