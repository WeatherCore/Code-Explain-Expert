"""Render selected slides to high-res PNG via PowerPoint COM.

Usage: python render_pages_hd.py <deck.pptx> <out_dir> <width> <page> [page ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import win32com.client


def main() -> int:
    deck = Path(sys.argv[1]).resolve()
    out_dir = Path(sys.argv[2]).resolve()
    width = int(sys.argv[3])
    pages = [int(a) for a in sys.argv[4:]]
    out_dir.mkdir(parents=True, exist_ok=True)

    app = win32com.client.Dispatch("PowerPoint.Application")
    app.Visible = True
    pres = app.Presentations.Open(str(deck), WithWindow=False)
    try:
        height = int(round(width * pres.PageSetup.SlideHeight / pres.PageSetup.SlideWidth))
        for page in pages:
            slide = pres.Slides(page)
            path = out_dir / f"slide-{page:02d}.png"
            slide.Export(str(path), "PNG", width, height)
            print(f"exported {path}  {width}x{height}")
    finally:
        pres.Close()
        app.Quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
