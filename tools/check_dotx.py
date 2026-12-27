"""List the styles and page settings of a Word template or document (preprint-style v0.1.1). Standard library only.

    python tools/check_dotx.py word/preprint-style.dotx [more files]

Prints every style with its font, size, line spacing, space before and after, indents, alignment and borders, then
the heading numbering and each section's paper, margins and columns. Exits with 1 if the package is not a Word
template or document, or if a style the README promises is missing.
"""

from __future__ import annotations

import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
REQUIRED = [
    "Normal", "Body Text", "First Paragraph", "Supplement Label", "Title", "Author", "Affiliation",
    "Corresponding Author", "Date Line", "Abstract", "Keywords", "heading 1", "heading 2", "heading 3", "Heading Unnumbered",
    "Figure", "caption", "Table Caption", "Table Text", "Booktabs", "Equation", "List Bullet",
    "List Number", "Bibliography", "footnote text", "header", "footer", "Label", "Caption Label", "Placeholder",
    "Hyperlink", "Run-in Heading", "Code", "ORCID", "Preprint Notice",
]
TEMPLATE_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml"
DOCUMENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"


def mm(twips: str | None) -> str:
    return "-" if twips is None else f"{int(twips) * 25.4 / 1440:.1f}"


def pt(twips: str | None) -> str:
    return "-" if twips is None else f"{int(twips) / 20:g}"


def attr(el: ET.Element | None, name: str) -> str | None:
    return None if el is None else el.get(W + name)


def describe(style: ET.Element) -> str:
    ppr, rpr = style.find(W + "pPr"), style.find(W + "rPr")
    bits = []
    if rpr is not None:
        font = attr(rpr.find(W + "rFonts"), "ascii")
        sz = attr(rpr.find(W + "sz"), "val")
        if font:
            bits.append(font)
        if sz:
            bits.append(f"{int(sz) / 2:g} pt")
        for flag, word in (("b", "bold"), ("i", "italic"), ("caps", "caps")):
            if rpr.find(W + flag) is not None:
                bits.append(word)
        colour = attr(rpr.find(W + "color"), "val")
        if colour:
            bits.append(f"#{colour}")
        track = attr(rpr.find(W + "spacing"), "val")
        if track:
            bits.append(f"tracking {pt(track)} pt")
        if rpr.find(W + "vertAlign") is not None:
            bits.append(attr(rpr.find(W + "vertAlign"), "val") or "")
    if ppr is not None:
        sp = ppr.find(W + "spacing")
        if sp is not None:
            rule = attr(sp, "lineRule")
            line = f"line {pt(attr(sp, 'line'))} pt {rule}" if rule != "auto" else "line single"
            bits.append(f"{line}, before {pt(attr(sp, 'before'))}, after {pt(attr(sp, 'after'))}")
        ind = ppr.find(W + "ind")
        if ind is not None:
            for key in ("left", "right", "hanging", "firstLine"):
                if attr(ind, key) not in (None, "0"):
                    bits.append(f"{key} {mm(attr(ind, key))} mm")
        jc = attr(ppr.find(W + "jc"), "val")
        if jc:
            bits.append({"both": "justified"}.get(jc, jc))
        if ppr.find(W + "pBdr") is not None:
            sides = [c.tag.removeprefix(W) for c in ppr.find(W + "pBdr")]
            bits.append("border " + "/".join(sides))
        if ppr.find(W + "shd") is not None:
            bits.append(f"fill #{attr(ppr.find(W + 'shd'), 'fill')}")
        tabs = ppr.find(W + "tabs")
        if tabs is not None:
            bits.append("tabs " + ", ".join(f"{attr(t, 'val')} {mm(attr(t, 'pos'))}" for t in tabs))
        num = ppr.find(W + "numPr")
        if num is not None:
            bits.append(f"list {attr(num.find(W + 'numId'), 'val')}/{attr(num.find(W + 'ilvl'), 'val') or '0'}")
    tbl = style.find(W + "tblPr")
    if tbl is not None and tbl.find(W + "tblBorders") is not None:
        rules = [f"{c.tag.removeprefix(W)} {int(attr(c, 'sz') or 0) / 8:g} pt" for c in tbl.find(W + "tblBorders")]
        bits.append("rules " + ", ".join(rules))
    return "; ".join(bits)


def main(path: Path) -> int:
    with zipfile.ZipFile(path) as z:
        types = z.read("[Content_Types].xml").decode()
        styles = ET.fromstring(z.read("word/styles.xml"))
        numbering = ET.fromstring(z.read("word/numbering.xml"))
        document = ET.fromstring(z.read("word/document.xml"))
    problems = []
    kind = "template (.dotx)" if TEMPLATE_TYPE in types else "document (.docx)" if DOCUMENT_TYPE in types else None
    if kind is None:
        problems.append("main part has neither the template nor the document content type")
    if path.suffix == ".dotx" and kind != "template (.dotx)":
        problems.append(".dotx file without the template content type")
    print(f"{path.name}: Word {kind}")

    defaults = styles.find(f"{W}docDefaults/{W}rPrDefault/{W}rPr")
    print(f"defaults: {attr(defaults.find(W + 'rFonts'), 'ascii')}, {int(attr(defaults.find(W + 'sz'), 'val')) / 2:g} pt")
    print("\nstyles")
    names = []
    for style in styles.findall(W + "style"):
        name = attr(style.find(W + "name"), "val") or "?"
        names.append(name)
        print(f"  [{style.get(W + 'type')[0]}] {name:22s} {describe(style)}")
    missing = [n for n in REQUIRED if n not in names]
    if missing:
        problems.append(f"missing styles: {', '.join(missing)}")

    print("\nnumbering (headings and lists)")
    for absn in numbering.findall(W + "abstractNum"):
        for lvl in absn.findall(W + "lvl"):
            style = attr(lvl.find(W + "pStyle"), "val")
            if style:
                text = attr(lvl.find(W + "lvlText"), "val")
                ind = lvl.find(f"{W}pPr/{W}ind")
                print(f"  {style:12s} '{text}'  number box {mm(attr(ind, 'hanging'))} mm")

    print("\nsections")
    sects = [p for p in document.iter(W + "sectPr")]
    for k, sect in enumerate(sects, 1):
        size, mar, cols = sect.find(W + "pgSz"), sect.find(W + "pgMar"), sect.find(W + "cols")
        width = int(attr(size, "w")) - int(attr(mar, "left")) - int(attr(mar, "right"))
        n = int(attr(cols, "num") or 1)
        col = (width - (n - 1) * int(attr(cols, "space") or 0)) / n
        kind_ = attr(sect.find(W + "type"), "val") or "next page"
        print(
            f"  {k}: {mm(attr(size, 'w'))} x {mm(attr(size, 'h'))} mm, margins top {mm(attr(mar, 'top'))} "
            f"bottom {mm(attr(mar, 'bottom'))} left {mm(attr(mar, 'left'))} right {mm(attr(mar, 'right'))} mm, "
            f"header {mm(attr(mar, 'header'))} footer {mm(attr(mar, 'footer'))} mm; text {mm(str(width))} mm; "
            f"{n} column(s) of {mm(str(round(col)))} mm"
            + (f", gutter {mm(attr(cols, 'space'))} mm" if n > 1 else "")
            + f"; starts: {kind_}"
            + ("; first page different" if sect.find(W + "titlePg") is not None else "")
            + ("; line numbers on" if sect.find(W + "lnNumType") is not None else "")
        )
    for p in problems:
        print(f"PROBLEM: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    codes = []
    for k, name in enumerate(sys.argv[1:]):
        if k:
            print()
        codes.append(main(Path(name)))
    sys.exit(max(codes))
