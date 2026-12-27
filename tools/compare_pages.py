"""Side-by-side picture of the LaTeX and Word examples (preprint-style v0.1.0), for the README.

    pixi run -e figures python tools/compare_pages.py

Renders page 1 of latex/example/main.pdf and word/example.pdf with Ghostscript (gs on PATH) and writes
docs/latex-word.png: LaTeX on the left, Word on the right.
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


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        left = render(ROOT / "latex/example/main.pdf", Path(tmp) / "l.png")
        right = render(ROOT / "word/example.pdf", Path(tmp) / "r.png")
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
    draw.text((2 * GAP + left.width, 14), "Word (preprint-style.dotx, exported to PDF)", fill="#333333", font=font)
    out = ROOT / "docs" / "latex-word.png"
    out.parent.mkdir(exist_ok=True)
    canvas.save(out, optimize=True)
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
