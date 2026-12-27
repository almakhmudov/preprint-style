"""Write word/example.docx (preprint-style v0.1.2): the dummy content of latex/example/main.tex, in the Word styles.

    python tools/build_example_docx.py           write word/example.docx
    python tools/build_example_docx.py --check   build again in memory and compare the XML parts with the file

The styles, numbering, settings, headers and footers are those of word/preprint-style.dotx (same generator).
Citations and the reference list are typed in as achemso.bst writes them in the LaTeX example; Zotero writes the
same text with word/preprint-style-acs.csl (tools/check_csl.py compares the three).
"""

from __future__ import annotations

import struct
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dotx as b  # noqa: E402

V = b.VARIANTS[0]  # A4, two columns
FIGURES = b.ROOT / "latex" / "example" / "figures"
OUT = b.WORD / "example.docx"
THIN = "\u202f"  # narrow no-break space between number and unit, as siunitx

LINKS: list[tuple[str, str, str, str | None]] = []
MEDIA: dict[str, bytes] = {}


# ------------------------------------------------------------------ runs
def t(text: str, rpr: str = "") -> str:
    return b.run(text, rpr)


def it(text: str) -> str:
    return t(text, "<w:i/><w:iCs/>")


def bold(text: str) -> str:
    return t(text, "<w:b/><w:bCs/>")


def sup(text: str) -> str:
    return t(text, '<w:vertAlign w:val="superscript"/>')


def sub(text: str) -> str:
    return t(text, '<w:vertAlign w:val="subscript"/>')


def styled(style: str, text: str) -> str:
    return t(text, f'<w:rStyle w:val="{style}"/>')


def code(text: str) -> str:
    return styled("Code", text)


def cite(numbers: str) -> str:
    return sup(numbers)


def link(url: str, text: str) -> str:
    rid = f"rIdLink{len(LINKS) + 1}"
    LINKS.append((rid, "hyperlink", url, "External"))
    return f'<w:hyperlink r:id="{rid}">{styled("Hyperlink", text)}</w:hyperlink>'


def tab() -> str:
    return "<w:r><w:tab/></w:r>"


def seq(name: str, value: int, rpr: str = "") -> str:
    """A SEQ field; \\* MERGEFORMAT keeps the formatting of the number (bold in a caption label) when Word updates it."""
    props = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return (f'<w:r>{props}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{props}<w:instrText xml:space="preserve"> SEQ {name} \\* ARABIC \\* MERGEFORMAT </w:instrText></w:r>'
            f'<w:r>{props}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{props}<w:t>{value}</w:t></w:r>'
            f'<w:r>{props}<w:fldChar w:fldCharType="end"/></w:r>')


LABEL = '<w:rStyle w:val="CaptionLabel"/>'


def qty(number: str, unit: str) -> str:
    return t(f"{number}{THIN}{unit}")


def p(style: str, *content: str) -> str:
    return b.para(style, "".join(content))


# ------------------------------------------------------------------ maths (Office Math)
def mr(text: str, plain: bool = False) -> str:
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return (f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
            f"<m:t xml:space=\"preserve\">{escape(text)}</m:t></m:r>")


def msub(base: str, script: str) -> str:
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{script}</m:sub></m:sSub>"


def msup(base: str, script: str) -> str:
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{script}</m:sup></m:sSup>"


def frac(num: str, den: str) -> str:
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def oscillator() -> str:
    lhs = mr("x") + "<m:d><m:e>" + mr("t") + "</m:e></m:d>" + mr("=")
    rhs = (
        msub(mr("x"), mr("0", plain=True))
        + mr("\u2009")
        + msup(mr("e", plain=True), mr("\u2212t/\u03c4"))
        + "<m:func><m:fName>" + mr("cos", plain=True) + "</m:fName><m:e><m:d><m:e>" + mr("\u03c9t")
        + "</m:e></m:d></m:e></m:func>"
    )
    omega = (
        mr(",\u2003\u2003\u03c9=")
        + '<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>'
        + frac(mr("k"), mr("m"))
        + mr("\u2212")
        + frac(mr("1", plain=True), msup(mr("\u03c4"), mr("2", plain=True)))
        + "</m:e></m:rad>"
    )
    return f"<m:oMath>{lhs}{rhs}{omega}</m:oMath>"


# ------------------------------------------------------------------ figures and tables
def png_size(data: bytes) -> tuple[int, int]:
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def figure(name: str, number: int, caption: list[str], prefix: str = "", narrow: bool = False) -> list[str]:
    """A figure at its printed size (drawn at 600 dpi) and its caption; narrow (supplement): the figure is centred and
    its caption indented on both sides to the width of the figure."""
    data = (FIGURES / f"{name}.png").read_bytes()
    MEDIA[f"{name}.png"] = data
    rid = f"rIdImage{len(MEDIA)}"
    LINKS.append((rid, "image", f"media/{name}.png", None))
    px_w, px_h = png_size(data)
    cx, cy = round(px_w * 914400 / 600), round(px_h * 914400 / 600)  # drawn at 600 dpi
    drawing = (
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{len(MEDIA)}" name="Figure {number}"/><wp:cNvGraphicFramePr>'
        '<a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
        f'<pic:nvPicPr><pic:cNvPr id="{len(MEDIA)}" name="{name}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
        "</wp:inline></w:drawing></w:r>"
    )
    label = t(f"Figure {prefix}", LABEL) + seq("Figure", number, LABEL) + t(". ", LABEL)
    caption_p = p("caption", label, *caption)
    if narrow:
        indent = (b.FULL - round(cx / 635)) // 2  # EMU to twips
        caption_p = caption_p.replace('"caption"/>', f'"caption"/><w:ind w:left="{indent}" w:right="{indent}"/>', 1)
    return [p("Figure", drawing), caption_p]


def cell(text: str, width: int, align: str = "left", margin: str = "") -> str:
    return (
        f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{margin}</w:tcPr>'
        f'<w:p><w:pPr><w:pStyle w:val="TableText"/><w:jc w:val="{align}"/></w:pPr>{text}</w:p></w:tc>'
    )


# no inset at the outer edges: the text is flush with the rules, as booktabs with @{} in LaTeX
FLUSH = ('<w:tcMar><w:left w:w="0" w:type="dxa"/></w:tcMar>', '<w:tcMar><w:right w:w="0" w:type="dxa"/></w:tcMar>')


def table(columns: list[tuple[int, str]], rows: list[list[str]], narrow: bool = False) -> str:
    """A booktabs table: across the text block, or (narrow) centred at the width of its columns."""
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w, _ in columns)
    width = (f'<w:tblW w:w="{sum(w for w, _ in columns)}" w:type="dxa"/><w:jc w:val="center"/>' if narrow
             else '<w:tblW w:w="5000" w:type="pct"/>')
    out = [
        f'<w:tbl><w:tblPr><w:tblStyle w:val="Booktabs"/>{width}'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblLook w:val="0460" w:firstRow="1" w:lastRow="1" w:firstColumn="0" w:lastColumn="0" '
        f'w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
    ]
    for i, row in enumerate(rows):
        trpr = '<w:trPr><w:tblHeader/></w:trPr>' if i == 0 else ""
        last = len(columns) - 1
        cells = "".join(
            cell(text, w, align, FLUSH[0] if k == 0 else FLUSH[1] if k == last else "")
            for k, (text, (w, align)) in enumerate(zip(row, columns, strict=True))
        )
        out.append(f"<w:tr>{trpr}{cells}</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def break_paragraph(sect: str, before: int = 0) -> str:
    """An empty paragraph that ends a section (Word keeps section properties in a paragraph); before in points."""
    return (f'<w:p><w:pPr><w:spacing w:before="{before * 20}" w:after="0" w:line="20" w:lineRule="exact"/>{sect}'
            '</w:pPr></w:p>')


def table_caption(number: int, text: str, prefix: str = "", width: int | None = None) -> str:
    """The caption above a table; width (twips): indented on both sides to the width of the narrower, centred table."""
    out = p("TableCaption", t(f"Table {prefix}", LABEL), seq("Table", number, LABEL), t(". ", LABEL), t(text))
    if width is not None:
        indent = (b.FULL - width) // 2
        out = out.replace('"TableCaption"/>', f'"TableCaption"/><w:ind w:left="{indent}" w:right="{indent}"/>', 1)
    return out


def orcid(identifier: str) -> str:
    rid = f"rIdLink{len(LINKS) + 1}"
    LINKS.append((rid, "hyperlink", f"https://orcid.org/{identifier}", "External"))
    return b.orcid(identifier, rid)


AUTHORS = "Ada Example, Ben Sample, Cleo Placeholder"
DATELINE = "Version 1, 27 December 2026"


def ref(n: int, authors: str, title: str, journal: str, year: str, vol: str, pages: str, doi: str) -> str:
    """A reference as achemso.bst writes it (and word/preprint-style-acs.csl)."""
    return p("Bibliography", t(f"({n})"), tab(), t(f"{authors} {title}. "), it(journal), t(" "), bold(year),
             t(", "), it(vol), t(f", {pages}, DOI: "), link(f"https://doi.org/{doi}", doi), t("."))


# ------------------------------------------------------------------ content of main.tex
def body() -> str:
    out: list[str] = []
    authors = (
        t("Ada Example") + b.sup("1,2") + orcid("0000-0002-1825-0097") + t(", Ben Sample") + b.sup("2,*")
        + t(" and Cleo Placeholder") + b.sup("1")
    )
    head = b.title_block(
        V,
        title="A two-column preprint set with preprint-style: page, type and references",
        authors=authors,
        affiliations=[
            b.sup("1") + t("Department of Examples, Example University, 1000 Example City, Country"),
            b.sup("2") + t("Institute of Samples, Sample Institute, 2000 Sample Town, Country"),
        ],
        corresponding=b.sup("*") + t("Corresponding author: ")
        + link("mailto:ben.sample@example.org", "ben.sample@example.org"),
        dateline=t(DATELINE),
        abstract=t(
            "This document shows every element of the preprint-style class with dummy content: the title block, an "
            "abstract and keywords that span the full width, numbered headings on three levels, a figure of one "
            "column, a table across both columns, an equation, quantities with units, a chemical formula, a list, "
            "a placeholder and references in the style of the American Chemical Society. The Word "
            "template of the same version sets the same page with the same fonts, sizes and spacing, so that a "
            "manuscript looks alike in either program."
        ),
        keywords=t("preprint; typesetting; LaTeX; Word template; reproducibility"),
    )
    out += b.end_title_block(V, head)

    out.append(p("Heading1", t("Introduction")))
    out.append(p("FirstParagraph",
        t("A preprint is read on screen and printed on A4 or US letter paper. This class sets it in two columns of "),
        qty("85", "mm"), t(" with a gutter of "), qty("7.8", "mm"), t(", which together give the "), qty("177.8", "mm"),
        t(" of a double-column figure, so that figures drawn at their printed size go in at "), qty("100", "%"),
        t(". The body is set in a Times design at "), qty("10", "pt"), t(" on "), qty("12", "pt"),
        t("; headings, captions and tables are set in a Helvetica design, as is the lettering of the figures.")))
    out.append(p("BodyText",
        t("Colours follow the palette of Okabe and Ito, which stays distinct with the common forms of colour "
          "blindness."), cite("1"),
        t(" The figures were drawn with Matplotlib,"), cite("2"), t(" the data with NumPy and SciPy."), cite("3,4")))
    out.append(p("Heading2", t("Structure of the page")))
    out.append(p("FirstParagraph", t(
        "The title block and the abstract span the full width; the text then runs in two columns. Each page after "
        "the first carries a running head with a short title and the authors, and every page carries its number at "
        "the foot. Paragraphs are indented by one em, except after a heading.")))
    out.append(p("Heading3", t("Third-level headings")))
    out.append(p("FirstParagraph", t("The third level is set in italic. A run-in heading below it is written with "),
                 code("\\paragraph"), t(".")))
    out.append(p("FirstParagraph", styled("RunInHeading", "Run-in heading."),
                 t(" The text continues on the same line, after a full stop.")))

    out.append(p("Heading1", t("Methods")))
    out.append(p("Heading2", t("Equations and units")))
    out.append(p("FirstParagraph", t("Displayed equations are centred and numbered at the right margin:")))
    out.append(p("Equation", tab(), oscillator(), tab(), t("("), seq("Equation", 1), t(")")))
    out.append(p("FirstParagraph",
        t("with the initial displacement "), it("x"), sub("0"), t(" = "), qty("1.0", "mm"),
        t(", the decay time "), it("\u03c4"), t(" and the angular frequency "), it("\u03c9"), t(" = "),
        t(f"1.6{THIN}rad{THIN}s"), sup("\u22121"),
        t(". Quantities and units are set with "), code("siunitx"), t(", for example "),
        qty("298.15", "K"), t(", "), qty("1.013", "bar"), t(" and "), t(f"4.2{THIN}\u00d7{THIN}10"), sup("\u22123"),
        t(f"{THIN}m"), sup("2"), t(f"{THIN}s"), sup("\u22121"), t("; formulas with "), code("mhchem"),
        t(", for example CO"), sub("2"), t(" and CH"), sub("4"), t(" + 2\u00a0O"), sub("2"), t(" \u2192 CO"), sub("2"),
        t(" + 2\u00a0H"), sub("2"), t("O.")))
    out.append(p("Heading2", t("Lists and placeholders")))
    out.append(p("FirstParagraph", t("A list is set without extra space between items:")))
    out.append(p("ListBullet", t("the first item of the list;")))
    out.append(p("ListBullet", t("a second item, long enough to run over to a second line of the column, which hangs;")))
    out.append(p("ListBullet", t("and the last item.")))
    out.append(p("FirstParagraph", t("Text that is still missing is marked as a placeholder: the sample size is "),
                 styled("Placeholder", "N = ?"), t(". The class option "), code("noplaceholders"),
                 t(" turns every placeholder into an error, so that no version is built with one left.")))

    out.append(p("Heading1", t("Results")))
    out.append(p("FirstParagraph", t("Figure 1 shows the decay of three oscillators, Table 1 the values used, and "
                                     "Eq. (1) the model; panel references are written as (a).")))
    out += figure("column", 1, [t("Displacement of three damped oscillators with decay times of 2, 3.5 and "),
                                qty("6", "s"), t(" (lines) and noisy samples of the first one (circles). The figure is "),
                                qty("84.7", "mm"), t(" wide and is included at its printed size.")])

    # full-width table: a one-column section between two continuous breaks
    out.append(break_paragraph(b.sect_pr(V, cols=2, continuous=True)))
    out.append(table_caption(1, "Parameters of the example. A table across both columns is set in a section of one "
                                "column; numbers are aligned on the decimal marker."))
    w = b.FULL // 6
    cols = [(w, "left"), (w, "center"), (w, "center"), (w, "center"), (w, "center"), (b.FULL - 5 * w, "left")]
    rows = [
        [t("Series"), it("\u03c4") + t(" / s"), it("\u03c9") + t(f" / rad{THIN}s") + sup("\u22121"), t("Samples"),
         t("Noise / mm"), t("Note")],
        [t("A"), t("2.0"), t("1.60"), t("20"), t("0.040"), t("sampled")],
        [t("B"), t("3.5"), t("1.60"), t("0"), t("0.000"), t("model only")],
        [t("C"), t("6.0"), t("1.60"), t("0"), t("0.000"), t("model only")],
    ]
    out.append(table(cols, rows))
    out.append(break_paragraph(b.sect_pr(V, cols=1, continuous=True), before=14))  # \dbltextfloatsep

    out.append(p("BodyText", t("The FAIR principles ask that data be findable, accessible, interoperable and "
                               "reusable."), cite("5"),
                 t(" The figures of this example are drawn by a script that is kept with the document.")))

    out.append(p("Heading1", t("Conclusions")))
    out.append(p("FirstParagraph", t(
        "The class and the Word template give one look for preprints and their supplements. Their files carry the "
        "version of the style, and a project keeps a copy of the files pinned to one version.")))
    back = [
        ("Supporting Information", [t("The supplementary information gives the fit of the model, its residuals and "
                                      "two further figures.")]),
        ("Author contributions", [t("A.E. and C.P. drew the figures; B.S. wrote the text. All authors read and "
                                    "approved the manuscript.")]),
        ("Conflicts of interest", [t("There are no conflicts to declare.")]),
        ("Funding", [t("This example received no specific funding.")]),
        ("Data availability", [t("The figures are drawn by the script "), code("make_figures.py"),
                               t(" in the folder "), code("figures"), t(".")]),
        ("Acknowledgements", [t("The statements after the conclusions are unnumbered sections, in this order.")]),
    ]
    for heading, text in back:
        out.append(p("HeadingUnnumbered", t(heading)))
        out.append(p("FirstParagraph", *text))
    out.append(p("HeadingUnnumbered", t("References")))

    out.append(ref(1, "Wong, B.", "Points of view: Color blindness", "Nature Methods", "2011", "8", "441",
                   "10.1038/nmeth.1618"))
    out.append(ref(2, "Hunter, J. D.", "Matplotlib: A 2D Graphics Environment", "Computing in Science & Engineering",
                   "2007", "9", "90\u201395", "10.1109/mcse.2007.55"))
    out.append(ref(3, "Harris, C. R. et al.", "Array programming with NumPy", "Nature", "2020", "585",
                   "357\u2013362", "10.1038/s41586-020-2649-2"))
    out.append(ref(4, "Virtanen, P. et al.", "SciPy 1.0: fundamental algorithms for scientific computing in Python",
                   "Nature Methods", "2020", "17", "261\u2013272", "10.1038/s41592-019-0686-2"))
    out.append(ref(5, "Wilkinson, M. D. et al.", "The FAIR Guiding Principles for scientific data management and "
                   "stewardship", "Scientific Data", "2016", "3", "160018", "10.1038/sdata.2016.18"))

    final = b.sect_pr(V, cols=2, continuous=True)
    return f'{b.HEAD}<w:document {b.NS}><w:body>{"".join(out)}{final}</w:body></w:document>'


def write(path: Path) -> None:
    LINKS.clear()
    MEDIA.clear()
    document = body()
    b.write_package(path, V, "docx", document, "A two-column preprint set with preprint-style: page, type and references",
                    ("A two-column preprint set with preprint-style", "Example et al."), MEDIA, LINKS,
                    notice="This preprint has not been peer reviewed. Licence: CC BY 4.0.", creator=AUTHORS)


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
