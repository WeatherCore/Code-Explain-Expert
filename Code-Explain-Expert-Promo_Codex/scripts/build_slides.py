import sys, importlib
from pathlib import Path
SKILL_DIR = Path(r'D:\\Codex\\config\\.codex\\skills\\PPT-master')
sys.path.insert(0, str(SKILL_DIR / 'scripts'))
from console_encoding import configure_utf8_stdio
configure_utf8_stdio()
project = Path(__file__).resolve().parents[1]
def main(argv=None):
    args = list(argv or sys.argv[1:])
    if args:
        pages = [int(x) for x in args]
    else:
        pages = sorted(int(p.stem.split('_',1)[0]) for p in (project/'scripts').glob('slide_*.py') if p.stem.split('_',1)[0].isdigit())
    for n in pages:
        mod = importlib.import_module(f'slide_{n:02d}')
        print(f'[build] slide {n:02d}')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
