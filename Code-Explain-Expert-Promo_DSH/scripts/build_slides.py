"""Build one or more slide modules in order."""

import importlib
import sys


MODULES = {
    1: "slide_01",
    2: "slide_02",
    3: "slide_03",
    4: "slide_04",
    5: "slide_05",
    6: "slide_06",
    7: "slide_07",
    8: "slide_08",
    9: "slide_09",
    10: "slide_10",
    11: "slide_11",
    12: "slide_12",
}


def main():
    pages = [int(arg) for arg in sys.argv[1:]] or sorted(MODULES)
    for page in pages:
        module = importlib.import_module(MODULES[page])
        module.build()
        print(f"built slide {page:02d}")


if __name__ == "__main__":
    main()
