"""Thin CLI entry: import only the selected page modules lazily and call them."""
from __future__ import annotations

import importlib
import sys

MODULES = [
    "slide_01", "slide_02", "slide_03", "slide_04", "slide_05",
    "slide_06", "slide_07", "slide_08", "slide_09", "slide_10",
    "slide_11", "slide_12", "slide_13", "slide_14",
]


def main(argv: list[str]) -> int:
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
    targets = [int(a) for a in argv] if argv else list(range(1, len(MODULES) + 1))
    for n in targets:
        name = MODULES[n - 1]
        mod = importlib.import_module(name)
        mod.build()
        print(f"[built] {n:02d}  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
