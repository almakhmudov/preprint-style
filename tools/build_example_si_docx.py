"""Write word/example-si.docx (preprint-style v0.1.0): the dummy content of latex/example/supplement.tex.

    python tools/build_example_si_docx.py           write word/example-si.docx
    python tools/build_example_si_docx.py --check   build again in memory and compare the XML parts with the file

The styles, numbering, settings, headers and footers are those of word/preprint-style-si.dotx (same generator):
one column across the 177.8 mm block, body 11/14 pt, S numbers, no abstract. The helpers are those of
build_example_docx.py; the reference is typed in as achemso.bst writes it.
"""

from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dotx as b  # noqa: E402
import build_example_docx as ex  # noqa: E402
from build_example_docx import it, mr, msub, msup, p, qty, ref, seq, sup, t, tab  # noqa: E402

V = b.VARIANTS[1]  # A4, supplementary information
OUT = b.WORD / "example-si.docx"
TITLE = "A two-column preprint set with preprint-style: page, type and references"
FLOAT_SEP = 240  # 12 pt between a float placed here and the text, \intextsep in LaTeX


def model() -> str:
    """x(t) = x0 e^(-t/tau) cos(omega t)."""
    lhs = mr("x") + "<m:d><m:e>" + mr("t") + "</m:e></m:d>" + mr("=")
    rhs = (
        msub(mr("x"), mr("0", plain=True))
        + mr("\u2009")
        + msup(mr("e", plain=True), mr("\u2212t/\u03c4"))
        + "<m:func><m:fName>" + mr("cos", plain=True) + "</m:fName><m:e><m:d><m:e>" + mr("\u03c9t")
        + "</m:e></m:d></m:e></m:func>"
        + mr(".")
    )
    return f"<m:oMath>{lhs}{rhs}</m:oMath>"


def spaced(paragraphs: list[str], before: bool = True, after: bool = True) -> list[str]:
    """Space above the first and below the last paragraph of a float set in the text (Word adds the space after
    one paragraph to the space before the next, so a float next to a heading or another float takes none there)."""
    out = list(paragraphs)
    if before:  # right after the paragraph style, where w:spacing belongs
        out[0] = re.sub(r'(<w:pStyle w:val="[^"]+"/>)', rf'\1<w:spacing w:before="{FLOAT_SEP}"/>', out[0], count=1)
    if after:
        out[-1] = re.sub(r'(<w:pStyle w:val="[^"]+"/>)', rf'\1<w:spacing w:after="{FLOAT_SEP}"/>', out[-1], count=1)
    return out


def body() -> str:
    out: list[str] = []
    authors = (
        t("Ada Example") + b.sup("1,2") + ex.orcid("0000-0002-1825-0097") + t(", Ben Sample") + b.sup("2,*")
        + t(" and Cleo Placeholder") + b.sup("1")
    )
    out += b.title_block(
        V,
        title=TITLE,
        authors=authors,
        affiliations=[
            b.sup("1") + t("Department of Examples, Example University, 1000 Example City, Country"),
            b.sup("2") + t("Institute of Samples, Sample Institute, 2000 Sample Town, Country"),
        ],
        corresponding=b.sup("*") + t("Corresponding author: ")
        + ex.link("mailto:ben.sample@example.org", "ben.sample@example.org"),
        dateline=t(ex.DATELINE),
    )

    out.append(p("Heading1", t("Additional methods")))
    out.append(p("Heading2", t("Model")))
    out.append(p("FirstParagraph", t("The model of the main text is repeated here with its own number:")))
    out.append(p("Equation", tab(), model(), tab(), t("(S"), seq("Equation", 1), t(")")))
    out.append(p("FirstParagraph",
        t("Eq. (S1) is fitted to the samples by least squares. The residuals are summarised in Table S1 and shown "
          "with two further examples in Figure S1."), sup("1")))
    out.append(p("Heading2", t("Text in one column")))
    out.append(p("FirstParagraph",
        t("The supplementary information is set in one column across the whole text block of "), qty("177.8", "mm"),
        t(", as wide as the main text, and has no abstract. Sections, equations, figures, tables and pages are "
          "numbered with the prefix S. The headings, captions and tables are those of the main text; only the body "
          "is larger, "), qty("11", "pt"), t(" on "), qty("14", "pt"),
        t(", because a long line is easier to follow in larger type with more space between the lines.")))

    mm = b.tw
    # about the column widths of the LaTeX table; Arial needs a little more room than TeX Gyre Heros
    cols = [(mm(13.5), "left"), (mm(19), "center"), (mm(18), "center"), (mm(14), "center")]
    caption = ex.table_caption(1, "Residuals of the fit of Eq. (S1) for three noise levels.", prefix="S",
                               width=sum(w for w, _ in cols))
    out += spaced([caption], after=False)
    rows = [
        [t("Noise"), t("Mean / mm"), t("RMS / mm"), t("Samples")],
        [t("Low"), t("0.002"), t("0.011"), t("20")],
        [t("Medium"), t("0.004"), t("0.039"), t("20")],
        [t("High"), t("0.010"), t("0.098"), t("20")],
    ]
    out.append(ex.table(cols, rows, narrow=True))

    out.append(p("Heading1", t("Additional figures")))
    out.append(p("FirstParagraph",
        t("A figure drawn for the full width of the main text, such as Figure S1, fills the text block; one drawn "
          "for a column of the main text, "), qty("84.7", "mm"),
        t(" wide, is set flush left with a caption as wide as the figure, as Figure S2 shows. Both go in at their "
          "printed size.")))
    out += spaced(ex.figure("fullwidth", 1, [
        t("Three kinds of panel across the full width of "), qty("177.8", "mm"), t(". (a)\u00a0Histogram of 4000 "
          "synthetic lengths with the normal density. (b)\u00a0Extension against load with a straight-line fit. "
          "(c)\u00a0A signed field on the diverging colour map, with limits symmetric about zero.")], prefix="S"))
    out += spaced(ex.figure("column", 2, [
        t("The figure of one column from the main text, "), qty("84.7", "mm"),
        t(" wide, flush left in the text block, with its caption at the width of the figure.")],
        prefix="S", narrow=True), before=False, after=False)

    out.append(p("Heading1", t("Additional notes")))
    out.append(p("FirstParagraph", t(
        "Supplementary sections continue the numbering S1, S2 and so on; the page numbers carry the same prefix, and "
        "the running head names the supplement. References that are cited only here are listed at the end of the "
        "supplement, in the same style as in the main text.")))
    out.append(p("HeadingUnnumbered", t("References")))
    out.append(ref(1, "Virtanen, P. et al.", "SciPy 1.0: fundamental algorithms for scientific computing in Python",
                   "Nature Methods", "2020", "17", "261\u2013272", "10.1038/s41592-019-0686-2"))

    final = b.sect_pr(V, cols=1, first=True)
    return f'{b.HEAD}<w:document {b.NS}><w:body>{"".join(out)}{final}</w:body></w:document>'


def write(path: Path) -> None:
    ex.LINKS.clear()
    ex.MEDIA.clear()
    document = body()
    b.write_package(path, V, "docx", document, TITLE,
                    ("A two-column preprint set with preprint-style", "Supplementary Information"), ex.MEDIA, ex.LINKS,
                    creator=ex.AUTHORS)


def main() -> int:
    if "--check" not in sys.argv[1:]:
        write(OUT)
        print(OUT.relative_to(b.ROOT))
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / OUT.name
        write(fresh)
        same = b.parts(fresh) == b.parts(OUT)
    print(f"{'identical XML parts' if same else 'DIFFERENT'}: word/{OUT.name}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
