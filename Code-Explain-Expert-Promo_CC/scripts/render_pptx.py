"""Render a PPTX to PNG slides + a contact sheet via PowerPoint COM (Windows).

Usage: python render_pptx.py <deck.pptx> <out_dir> [--dpi 96]
"""
from __future__ import annotations

import sys
from pathlib import Path

import win32com.client
from PIL import Image


def render(pptx: Path, out_dir: Path, dpi: int = 96) -> list[Path]:
    pptx = pptx.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("slide-*.png"):
        old.unlink()
    app = win32com.client.Dispatch("PowerPoint.Application")
    app.Visible = True
    pres = app.Presentations.Open(str(pptx), WithWindow=False)
    paths: list[Path] = []
    try:
        for i, slide in enumerate(pres.Slides, start=1):
            path = out_dir / f"slide-{i:02d}.png"
            slide.Export(str(path), "PNG", 1280, 720)
            paths.append(path)
    finally:
        pres.Close()
        app.Quit()
    return paths


def contact_sheet(paths: list[Path], out: Path, cols: int = 3, thumb_w: int = 420):
    if not paths:
        return
    imgs = [Image.open(p).convert("RGB") for p in paths]
    w, h = thumb_w, int(thumb_w * imgs[0].height / imgs[0].width)
    rows = (len(imgs) + cols - 1) // cols
    gap, pad = 14, 18
    sheet = Image.new("RGB", (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap),
                      "#0B1220")
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((w, h), Image.LANCZOS),
                    (gap + c * (w + gap), gap + r * (h + gap)))
    sheet.save(out)


if __name__ == "__main__":
    deck = Path(sys.argv[1])
    out = Path(sys.argv[2])
    paths = render(deck, out)
    contact_sheet(paths, out / "contact_sheet.png")
    print(f"rendered {len(paths)} slides -> {out}")
