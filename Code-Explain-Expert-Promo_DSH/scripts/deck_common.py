"""Shared palette, typography and tiny drawing helpers for the promo deck.

No full-page templates live here: every slide keeps its own composition.
"""

from pathlib import Path
import sys


PROJECT = Path(__file__).resolve().parents[1]
SKILL_DIR = Path(r"C:\Users\lenovo\.dsh\skills\PPT-master")
sys.path.insert(0, str(SKILL_DIR / "scripts"))

from svg_slide import Grid, Slide  # noqa: E402

W, H = 1280, 720
MARGIN_X, MARGIN_Y = 72, 56
GRID = Grid(W, H, margin_x=MARGIN_X, margin_y=MARGIN_Y, cols=12, gutter=20)
REPO_URL = "https://github.com/WeatherCore/Code-Explain-Expert"

# Light editorial paper + ink + star gold + sponsor purple.
BG = "#FAFAF7"
PANEL = "#FFFFFF"
PANEL_2 = "#F2F1EC"
PANEL_3 = "#E9E7DF"
BORDER = "#DCD9CF"
BORDER_STRONG = "#111111"
TEXT = "#111111"
MUTED = "#4B5563"
DIM = "#5F6B7A"
GOLD = "#A16207"
GOLD_DEEP = "#92400E"
GOLD_SOFT = "#FDE68A"
GOLD_FILL = "#F2C14E"
PURPLE = "#6D28D9"
PURPLE_DEEP = "#4C1D95"
PURPLE_FILL = "#C4B5FD"
RED = "#B91C1C"
GREEN = "#047857"
GREEN_FILL = "#86EFAC"
BLUE = "#0369A1"
BLUE_FILL = "#BAE6FD"
WHITE = "#FFFFFF"
BLACK = "#111111"

FONT_BODY = "Segoe UI, Microsoft YaHei"
FONT_MONO = "Consolas, Microsoft YaHei"
FONT_CODE = "Consolas, Microsoft YaHei"


def make_slide(role="content", *, grid=False, glow=False):
    """Create a dark slide with optional depth grid / same-hue glow."""
    s = Slide(
        W,
        H,
        project_path=PROJECT,
        role=role,
        lang="zh-CN",
        bg=BG,
        font=FONT_BODY,
    )
    if glow:
        paint = s.radial_gradient(
            [(0, "#FFFFFF"), (1, BG)],
            cx=0.78,
            cy=0.18,
            r=0.78,
        )
        s.background(paint)
    if grid:
        with s.group("bg-grid") as g:
            g.rect(
                0,
                0,
                W,
                H,
                fill=(s.pattern("smGrid", fg="#E3E0D6", bg="none", fg_opacity=0.7), 0.7),
            )
    return s


def eyebrow(g, x, y, text, color=GOLD):
    """Small mono eyebrow with a square marker."""
    g.rect(x, y + 5, 8, 8, fill=color)
    g.text(
        x + 18,
        y,
        900,
        text,
        size=16,
        font=FONT_MONO,
        color=color,
        weight="bold",
        letter_spacing=1.5,
    )


def footer(s, num, total=12, label="CEE / CODE-EXPLAIN-EXPERT"):
    s.rule(MARGIN_X, 686, W - MARGIN_X, 686, stroke=BORDER, width=1)
    with s.group("footer") as g:
        g.text(
            MARGIN_X,
            694,
            700,
            label,
            size=12.5,
            font=FONT_MONO,
            color=DIM,
            letter_spacing=1.1,
        )
        g.text(
            W - MARGIN_X,
            694,
            120,
            f"{num:02d} / {total:02d}",
            size=12.5,
            font=FONT_MONO,
            color=MUTED,
            align="end",
        )


def mono(g, x, y, w, text, size=14, color=MUTED, **kwargs):
    return g.text(
        x,
        y,
        w,
        text,
        size=size,
        font=FONT_MONO,
        color=color,
        **kwargs,
    )


def body(g, x, y, w, text, size=20, color=MUTED, **kwargs):
    return g.text(
        x,
        y,
        w,
        text,
        size=size,
        font=FONT_BODY,
        color=color,
        **kwargs,
    )


def code_block(g, x, y, w, lines, size=16, leading=1.45, color=TEXT):
    """Draw one measured code line at a time; returns the next baseline top."""
    yy = y
    for line in lines:
        if isinstance(line, tuple):
            text = line[0]
            line_color = line[1]
            line_size = line[2] if len(line) > 2 else size
        else:
            text = line
            line_color = color
            line_size = size
        if not text.strip():
            yy += leading * line_size
            continue
        bottom = g.text(
            x,
            yy,
            w,
            text,
            size=line_size,
            font=FONT_CODE,
            color=line_color,
            leading=leading,
            preserve_space=True,
        )
        yy = bottom + (leading - 1.2) * line_size
    return yy
