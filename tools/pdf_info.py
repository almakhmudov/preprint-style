"""Write the title and authors into the document information of a PDF exported by Word (preprint-style v0.1.2).

    python tools/pdf_info.py word/example.pdf "Title" "Author, Author"

Word for Mac exports through macOS (Quartz), which leaves the title and authors of the document properties out of
the PDF. This appends an incremental update that replaces the information dictionary with the same entries plus
/Title and /Author; the pages are not touched. Standard library only; needs a PDF with a classic cross-reference
table and trailer, as Quartz writes them. Running it again on the same file replaces the entries again.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def literal(text: str) -> bytes:
    """A PDF literal string (ASCII text)."""
    return b"(" + text.encode("ascii").replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


def set_info(pdf: Path, title: str, author: str) -> None:
    data = pdf.read_bytes()
    trailers = list(re.finditer(rb"trailer\s*<<(.*?)>>\s*startxref\s*(\d+)\s*%%EOF", data, re.S))
    if not trailers:
        sys.exit(f"{pdf}: no classic trailer found")
    trailer, prev = trailers[-1].group(1), int(trailers[-1].group(2))
    info = re.search(rb"/Info\s+(\d+)\s+(\d+)\s+R", trailer)
    size = re.search(rb"/Size\s+(\d+)", trailer)
    if info is None or size is None:
        sys.exit(f"{pdf}: trailer without /Info or /Size")
    num, gen = int(info.group(1)), int(info.group(2))
    objects = list(re.finditer(rb"(?<!\d)%d %d obj\s*<<(.*?)>>\s*endobj" % (num, gen), data, re.S))
    if not objects:
        sys.exit(f"{pdf}: information dictionary {num} {gen} R not found")
    entries = re.sub(rb"/(Title|Author)\s*\((?:\\.|[^\\)])*\)", b"", objects[-1].group(1)).strip()
    body = b"<< " + entries + b" /Title " + literal(title) + b" /Author " + literal(author) + b" >>"
    if not data.endswith(b"\n"):
        data += b"\n"
    offset = len(data)
    update = b"%d %d obj\n" % (num, gen) + body + b"\nendobj\n"
    xref = len(data) + len(update)
    rest = re.sub(rb"/Prev\s+\d+", b"", trailer).strip()
    update += b"xref\n%d 1\n%010d %05d n \ntrailer\n<< " % (num, offset, gen) + rest + b" /Prev %d >>\n" % prev
    update += b"startxref\n%d\n%%%%EOF\n" % xref
    pdf.write_bytes(data + update)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        sys.exit(__doc__)
    set_info(Path(argv[0]), argv[1], argv[2])
    print(f"{argv[0]}: title and authors written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
