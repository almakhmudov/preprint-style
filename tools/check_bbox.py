"""Check that no word of a PDF lies outside the 177.8 mm text block (preprint-style v0.1.0).

    python tools/check_bbox.py                 the four example PDFs, LaTeX and Word
    python tools/check_bbox.py FILE.pdf …      other PDFs on A4 or US letter

pdftotext -bbox (poppler) gives the box of every word. A word whose left or right edge is more than 3 pt outside
the text block, or that is not on the page at all, is reported; the exit status is 1 if there is one. A float
pushed into the margin, as a wide table once was, raises no overfull box in LaTeX, so the log alone cannot tell.
Line numbers (option lineno) lie in the margins by design: do not check a PDF built with them.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ["latex/example/main.pdf", "latex/example/supplement.pdf", "word/example.pdf", "word/example-si.pdf"]
BLOCK = 177.8 * 72 / 25.4  # 504 pt
TOLERANCE = 3.0  # pt: microtype lets punctuation protrude into the margin by up to about 2 pt
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">')
WORD = re.compile(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>')


def outside(pdf: Path) -> list[str]:
    """Words outside the text block, as 'page n: word (x0 to x1 pt)'."""
    xml = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    problems = []
    for n, page in enumerate(xml.split("<page ")[1:], start=1):
        size = PAGE.search("<page " + page)
        if size is None:
            continue
        width, height = float(size.group(1)), float(size.group(2))
        left = (width - BLOCK) / 2
        right = left + BLOCK
        for m in WORD.finditer(page):
            x0, y0, x1, y1 = (float(m.group(i)) for i in range(1, 5))
            if x0 < left - TOLERANCE or x1 > right + TOLERANCE or y0 < 0 or y1 > height:
                problems.append(f"page {n}: {m.group(5)!r} ({x0:.1f} to {x1:.1f} pt; block {left:.1f} to {right:.1f})")
    return problems


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or [ROOT / f for f in EXAMPLES]
    bad = 0
    for pdf in files:
        problems = outside(pdf)
        name = pdf.relative_to(ROOT) if pdf.is_relative_to(ROOT) else pdf
        print(f"{name}: {'every word inside the text block' if not problems else f'{len(problems)} words outside'}")
        for p in problems[:10]:
            print(f"  {p}")
        bad += bool(problems)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
