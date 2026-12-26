"""Shared design system for the Code-Explain-Expert v4.0 promo deck.

Visual identity: light documentation style (ui-ux-pro-max "Knowledge Base/
Documentation" + "Developer Mono" typography). Canvas 1280x720. Near-white
ground #F8FAFC, white cards with hairline borders, deep slate type #1E293B.
Primary semantic green is deepened to #15803D so it clears 4.5:1 on white
(the bright #22C55E run-green stays as a fill / accent bar only).
Latin display/body Segoe UI, code/labels Consolas, CJK Microsoft YaHei.
"""
from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(r"C:\Users\lenovo\.claude\skills\PPT-master")
if str(SKILL_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(SKILL_DIR / "scripts"))

PROJECT = Path(__file__).resolve().parents[1]
SVG_OUT = PROJECT / "svg_output"

from svg_slide import Grid, Rect, Slide  # noqa: E402

W, H = 1280, 720

# --- Palette (light documentation / swiss-minimal) ------------------------
BG = "#F8FAFC"          # near-white page ground
SURFACE = "#FFFFFF"     # white panel
CARD = "#F1F5F9"        # softly tinted inset card
CARD_HI = "#E2E8F0"     # strongest inset
BORDER = "#E2E8F0"      # hairline
BORDER_HI = "#CBD5E1"   # stronger divider
TEXT = "#1E293B"        # primary copy
MUTED = "#475569"       # secondary copy
DIM = "#64748B"         # tertiary / captions
GREEN = "#15803D"       # accent / validation pass (deep enough on white)
GREEN_BRIGHT = "#22C55E"  # fills & accent bars only (never text on white)
GREEN_SOFT = "#166534"  # emphasis green text on light-green ground
GREEN_DEEP = "#DCFCE7"  # light-green panel ground
CYAN = "#0369A1"        # secondary accent (deep enough on white)
CYAN_SOFT = "#0C4A6E"
CYAN_DEEP = "#E0F2FE"
AMBER = "#B45309"        # amber is deepened for white ground
AMBER_DEEP = "#FEF3C7"
RED = "#B91C1C"
RED_DEEP = "#FEE2E2"
VIOLET = "#6D28D9"
VIOLET_DEEP = "#EDE9FE"

# --- Typography ------------------------------------------------------------
CJK = "Microsoft YaHei"
FONT = f"Segoe UI, {CJK}"
HEAD = FONT
MONO = "Consolas"

COVER_TITLE = 74
TITLE = 46
SUBTITLE = 23
BODY = 20
BODY_SM = 18
CAPTION = 15
MICRO = 13
SRC = 12

MARGIN = 72
CONTENT_W = W - 2 * MARGIN


def title_block(s, kicker: str, title: str, sub: str | None = None,
                y: float = 56, accent: str = GREEN):
    """Standard page title: accent tick + mono kicker + display title + subtitle.

    Returns the y where body content may start.
    """
    with s.group("title-block") as g:
        g.rect(MARGIN, y - 2, 4, 16, fill=accent)
        g.text(MARGIN + 14, y - 6, 900, kicker, size=MICRO, font=MONO,
               color=accent, weight="bold", letter_spacing=2)
        bottom = g.text(MARGIN, y + 20, CONTENT_W, title, size=TITLE,
                        font=HEAD, color=TEXT, weight="bold", leading=1.14)
        if sub:
            bottom = g.text(MARGIN, bottom + 8, CONTENT_W, sub, size=SUBTITLE,
                            font=FONT, color=MUTED, leading=1.35)
        return bottom + 24


def footer(s, page: int, total: int = 14, label: str = "Code-Explain-Expert v4.0  ·  WeatherReport  ·  MIT"):
    """Running chrome: hairline + page counter (excluded from motion)."""
    with s.group("footer", role="footer") as g:
        g.rule(MARGIN, H - 46, W - MARGIN, H - 46, stroke=BORDER, width=1)
        g.text(MARGIN, H - 38, 700, label, size=SRC, font=MONO, color=DIM,
               letter_spacing=1)
        g.text(W - MARGIN - 140, H - 38, 140, f"{page:02d} / {total:02d}",
               size=SRC, font=MONO, color=DIM, align="end")


def tag(g, x: float, y: float, text: str, *, color: str = GREEN,
        fill: str = GREEN_DEEP, size: float = 12.5) -> float:
    """Monochrome mono tag with a 1px border; returns its box width."""
    tw = 0.0
    for ch in text:
        tw += size * (0.62 if ord(ch) < 128 else 1.06)
    w = max(44, tw + 36)
    g.preset("roundRect", x, y, w, 24, fill=fill, stroke=color, stroke_width=1,
             adjustments=None)
    g.text(x + 4, y, w - 8, text, size=size, font=MONO, color=color,
           weight="bold", valign="middle", box_h=24, align="center")
    return w


def hairline(g, x1: float, x2: float, y: float, color: str = BORDER, width: float = 1):
    g.rule(x1, y, x2, y, stroke=color, width=width)


def glow_line(s, y: float, x1: float = MARGIN, x2: float = W - MARGIN,
              color: str = GREEN, opacity: float = 0.5):
    """Accent hairline with a soft glow filter (used sparingly)."""
    glow = s.glow(blur=6, color=color, opacity=opacity)
    s.rule(x1, y, x2, y, stroke=color, width=1.5, filter=glow)
