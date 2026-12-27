"""Side-by-side picture of the LaTeX and Word examples (preprint-style v0.1.2), for the README.

    pixi run -e figures python tools/compare_pages.py

Renders page 1 of the LaTeX and Word examples with Ghostscript (gs on PATH): LaTeX on the left, Word on the
right. docs/latex-word.png from main.pdf and example.pdf, docs/latex-word-si.png from supplement.pdf and
example-si.pdf.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DPI = 144
GAP = 48


def render(pdf: Path, out: Path) -> Image.Image:
    subprocess.run(
        ["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=png16m", f"-r{DPI}", "-dFirstPage=1", "-dLastPage=1",
         "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4", f"-sOutputFile={out}", str(pdf)],
        check=True,
    )
    return Image.open(out).convert("RGB")


PAIRS = [
    ("latex/example/main.pdf", "word/example.pdf", "preprint-style.dotx", "docs/latex-word.png"),
    ("latex/example/supplement.pdf", "word/example-si.pdf", "preprint-style-si.dotx", "docs/latex-word-si.png"),
]


def main() -> None:
    for tex, word, template, name in PAIRS:
        side_by_side(ROOT / tex, ROOT / word, template, ROOT / name)


def side_by_side(tex: Path, word: Path, template: str, out: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        left = render(tex, Path(tmp) / "l.png")
        right = render(word, Path(tmp) / "r.png")
    head = 56
    width, height = left.width + right.width + 3 * GAP, max(left.height, right.height) + head + GAP
    canvas = Image.new("RGB", (width, height), "#E6E6E6")
    canvas.paste(left, (GAP, head))
    canvas.paste(right, (2 * GAP + left.width, head))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("Arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()
    draw.text((GAP, 14), "LaTeX (pdfLaTeX, preprintstyle.cls)", fill="#333333", font=font)
    draw.text((2 * GAP + left.width, 14), f"Word ({template}, exported to PDF)", fill="#333333", font=font)
    out.parent.mkdir(exist_ok=True)
    canvas.save(out, optimize=True)
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
