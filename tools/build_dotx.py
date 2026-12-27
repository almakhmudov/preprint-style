"""Build the Word templates of preprint-style v0.1.0 from this script alone (standard library only).

The page, fonts, sizes and spacing are those of latex/preprintstyle.cls; the numbers below are the same numbers.

    python tools/build_dotx.py           write word/preprint-style.dotx and word/preprint-style-si.dotx
    python tools/build_dotx.py --check   build again in a temporary folder and compare with the files in word/

The archives are reproducible: fixed part order, fixed time stamps, no author or date in the document properties.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parent.parent
WORD = ROOT / "word"
ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def tw(mm: float) -> int:
    """Millimetres to twentieths of a point (twips)."""
    return round(mm * 1440 / 25.4)


# ------------------------------------------------------------------ layout (as in preprintstyle.cls)
FULL = 10080  # 177.8 mm = 7 in: the text block, and a double-column figure
GUTTER = tw(7.8)  # 442
COLUMN = (FULL - GUTTER) // 2  # 4819 = 85 mm
TOP = tw(23)
HEADER_DIST = tw(10.65)  # header baseline 14.5 mm from the top, as in LaTeX (measured)
FOOTER_DIST = tw(13.2)  # footer baseline 14 mm from the bottom, as in LaTeX (measured)
LABEL = tw(25)  # label column of abstract and keywords
NUM_BOX = {False: (tw(6), tw(8.5), tw(11.5)), True: (tw(8), tw(10.5), tw(14))}  # heading numbers; SI wider
LIST_INDENT = tw(5)
BIB_HANG = 285  # 14.27 pt, measured in the LaTeX PDF
PARINDENT = 200  # 10 pt = 1 em

BLUE = "0072B2"
ORCID_GREEN = "A6CE39"
RED = "CC0000"
GREY = "666666"
RULE = "808080"
SERIF = "Times New Roman"
SANS = "Arial"
MONO = "Courier New"


@dataclass(frozen=True)
class Paper:
    name: str
    width: int
    height: int
    lines: int  # whole 12 pt lines in the text block, 10 pt first line

    @property
    def text_height(self) -> int:
        return (10 + 12 * (self.lines - 1)) * 20

    @property
    def bottom(self) -> int:
        return self.height - TOP - self.text_height


A4 = Paper("a4", 11906, 16838, 59)


@dataclass(frozen=True)
class Variant:
    stem: str
    paper: Paper
    si: bool  # supplementary information: one column across the 177.8 mm block, S numbers, 11/14, no abstract

    @property
    def body_width(self) -> int:
        return FULL

    @property
    def column(self) -> int:
        return FULL if self.si else COLUMN

    @property
    def leading(self) -> int:
        """Leading of the body in points: 14 on the long line of the supplement, as in LaTeX."""
        return 14 if self.si else 12

    @property
    def body_size(self) -> int:
        """Size of the body in points: 11 in the supplement, as in LaTeX."""
        return 11 if self.si else 10

    def side_margin(self, width: int) -> tuple[int, int]:
        left = (self.paper.width - width) // 2
        return left, self.paper.width - width - left


VARIANTS = (
    Variant("preprint-style", A4, si=False),
    Variant("preprint-style-si", A4, si=True),
)

# ------------------------------------------------------------------ XML helpers
NS = (
    'xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:o="urn:schemas-microsoft-com:office:office" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:v="urn:schemas-microsoft-com:vml" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:w10="urn:schemas-microsoft-com:office:word" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
    'mc:Ignorable="w14"'
)
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def fonts(name: str) -> str:
    return f'<w:rFonts w:ascii="{name}" w:hAnsi="{name}" w:eastAsia="{name}" w:cs="{name}"/>'


def size(pt: float) -> str:
    half = round(pt * 2)
    return f'<w:sz w:val="{half}"/><w:szCs w:val="{half}"/>'


def spacing(before: float = 0, after: float = 0, line: float | None = None, rule: str = "exact") -> str:
    """Paragraph spacing in points; line=None gives single (auto) spacing."""
    if line is None:
        return f'<w:spacing w:before="{round(before * 20)}" w:after="{round(after * 20)}" w:line="240" w:lineRule="auto"/>'
    return (
        f'<w:spacing w:before="{round(before * 20)}" w:after="{round(after * 20)}" '
        f'w:line="{round(line * 20)}" w:lineRule="{rule}"/>'
    )


def border(side: str, colour: str, eighths: int, space_pt: int) -> str:
    return f'<w:{side} w:val="single" w:sz="{eighths}" w:space="{space_pt}" w:color="{colour}"/>'


def label_rpr() -> str:
    """Small capitals of the sans font: bold 8 pt, upper case, tracked by 0.5 pt."""
    return f'{fonts(SANS)}<w:b/><w:bCs/><w:caps/><w:spacing w:val="10"/>{size(8)}'


# ------------------------------------------------------------------ styles
def pstyle(
    sid: str,
    name: str,
    ppr: str = "",
    rpr: str = "",
    based: str | None = "Normal",
    nxt: str | None = None,
    extra: str = "",
) -> str:
    parts = [f'<w:style w:type="paragraph" w:customStyle="{0 if name[0].islower() or name in BUILTIN else 1}" '
             f'w:styleId="{sid}"><w:name w:val="{name}"/>']
    if based:
        parts.append(f'<w:basedOn w:val="{based}"/>')
    if nxt:
        parts.append(f'<w:next w:val="{nxt}"/>')
    parts.append(f"{extra}<w:qFormat/>")
    if ppr:
        parts.append(f"<w:pPr>{ppr}</w:pPr>")
    if rpr:
        parts.append(f"<w:rPr>{rpr}</w:rPr>")
    parts.append("</w:style>")
    return "".join(parts)


def cstyle(sid: str, name: str, rpr: str, extra: str = "") -> str:
    custom = 0 if name in BUILTIN else 1
    return (
        f'<w:style w:type="character" w:customStyle="{custom}" w:styleId="{sid}"><w:name w:val="{name}"/>'
        f'<w:basedOn w:val="DefaultParagraphFont"/>{extra}<w:qFormat/><w:rPr>{rpr}</w:rPr></w:style>'
    )


BUILTIN = {"Normal", "Title", "Body Text", "Hyperlink", "Bibliography", "List Bullet", "List Number",
           "Default Paragraph Font", "Normal Table", "No List", "Strong", "Emphasis"}


def styles_xml(v: Variant) -> str:
    eq_tabs = (
        f'<w:tabs><w:tab w:val="center" w:pos="{v.column // 2}"/><w:tab w:val="right" w:pos="{v.column}"/></w:tabs>'
    )
    hdr_tabs = f'<w:tabs><w:tab w:val="center" w:pos="{v.body_width // 2}"/><w:tab w:val="right" w:pos="{v.body_width}"/></w:tabs>'
    a, b, c = NUM_BOX[v.si]
    s = [
        HEAD,
        f"<!-- preprint-style v{VERSION}: built by tools/build_dotx.py -->",
        f"<w:styles {NS}>",
        "<w:docDefaults><w:rPrDefault><w:rPr>",
        fonts(SERIF),
        '<w:kern w:val="16"/>',
        size(v.body_size),
        '<w:lang w:val="en-GB" w:eastAsia="en-GB" w:bidi="ar-SA"/>',
        '<w14:ligatures w14:val="standard"/>',
        "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>",
        spacing(0, 0, v.leading),
        "</w:pPr></w:pPrDefault></w:docDefaults>",
        # ---- defaults Word expects
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
        f'<w:pPr><w:widowControl/>{spacing(0, 0, v.leading)}<w:jc w:val="both"/></w:pPr>'
        f"<w:rPr>{fonts(SERIF)}{size(v.body_size)}</w:rPr></w:style>",
        '<w:style w:type="character" w:default="1" w:styleId="DefaultParagraphFont">'
        '<w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/><w:unhideWhenUsed/></w:style>',
        '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/>'
        '<w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
        '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/>'
        '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>',
        '<w:style w:type="numbering" w:default="1" w:styleId="NoList"><w:name w:val="No List"/>'
        '<w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/></w:style>',
        # ---- body
        pstyle("BodyText", "Body Text", f'<w:ind w:firstLine="{PARINDENT}"/>', nxt="BodyText"),
        pstyle("FirstParagraph", "First Paragraph", '<w:ind w:firstLine="0"/>', nxt="BodyText"),
        # ---- title block
        # the label "Supplementary Information" above the title of the supplement
        pstyle("SupplementLabel", "Supplement Label", f'<w:keepNext/>{spacing(0, 5, 10)}<w:jc w:val="left"/>',
               f"{label_rpr()}<w:color w:val=\"{BLUE}\"/>", nxt="Title"),
        pstyle("Title", "Title", f'<w:keepNext/>{spacing(0, 9, 20)}<w:jc w:val="left"/>',
               f"{fonts(SANS)}<w:b/><w:bCs/>{size(17)}", nxt="Author"),
        pstyle("Author", "Author", f'<w:keepNext/>{spacing(0, 5, 13)}<w:jc w:val="left"/>',
               f"{fonts(SANS)}{size(10)}", nxt="Affiliation"),
        pstyle("Affiliation", "Affiliation", f'<w:keepNext/>{spacing(0, 0, 10)}<w:jc w:val="left"/>',
               f"{fonts(SANS)}{size(8)}", nxt="Affiliation"),
        pstyle("CorrespondingAuthor", "Corresponding Author", f'<w:keepNext/>{spacing(0, 0, 10)}<w:jc w:val="left"/>',
               f"{fonts(SANS)}{size(8)}", nxt="DateLine"),
        # "Version 1, 27 December 2026"; the supplement has no abstract, so the rule under its title block is the
        # bottom border of this paragraph
        pstyle("DateLine", "Date Line",
               (f'<w:keepNext/><w:pBdr>{border("bottom", RULE, 4, 9)}</w:pBdr>{spacing(3, 14, 10)}' if v.si
                else f'<w:keepNext/>{spacing(3, 9, 10)}') + '<w:jc w:val="left"/>',
               f"{fonts(SANS)}{size(8)}", nxt="FirstParagraph" if v.si else "Abstract"),
        pstyle("Abstract", "Abstract",
               f'<w:pBdr>{border("top", RULE, 4, 7)}</w:pBdr>{spacing(0, 4, 12)}'
               f'<w:ind w:left="{LABEL}" w:hanging="{LABEL}"/><w:jc w:val="both"/>',
               nxt="Keywords"),
        pstyle("Keywords", "Keywords",
               f'<w:pBdr>{border("bottom", RULE, 4, 7)}</w:pBdr>{spacing(0, 14, 12)}'
               f'<w:ind w:left="{LABEL}" w:hanging="{LABEL}"/><w:jc w:val="left"/>',
               nxt="FirstParagraph"),
        # ---- headings, numbered through numbering.xml (numId 1)
        pstyle("Heading1", "heading 1",
               f'<w:keepNext/><w:keepLines/><w:numPr><w:numId w:val="1"/></w:numPr>{spacing(12, 4, 14)}'
               f'<w:ind w:left="{a}" w:hanging="{a}"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/>',
               f"{fonts(SANS)}<w:b/><w:bCs/>{size(12)}", nxt="FirstParagraph"),
        pstyle("Heading2", "heading 2",
               f'<w:keepNext/><w:keepLines/><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr>'
               f'{spacing(9, 3, 12)}<w:ind w:left="{b}" w:hanging="{b}"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/>',
               f"{fonts(SANS)}<w:b/><w:bCs/>{size(10)}", nxt="FirstParagraph"),
        pstyle("Heading3", "heading 3",
               f'<w:keepNext/><w:keepLines/><w:numPr><w:ilvl w:val="2"/><w:numId w:val="1"/></w:numPr>'
               f'{spacing(6, 2, 12)}<w:ind w:left="{c}" w:hanging="{c}"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/>',
               f"{fonts(SANS)}<w:i/><w:iCs/>{size(10)}", nxt="FirstParagraph"),
        pstyle("HeadingUnnumbered", "Heading Unnumbered",
               f'<w:keepNext/><w:keepLines/>{spacing(12, 4, 14)}<w:jc w:val="left"/><w:outlineLvl w:val="0"/>',
               f"{fonts(SANS)}<w:b/><w:bCs/>{size(12)}", nxt="FirstParagraph"),
        # ---- figures, captions, tables, equations
        # in the supplement a figure narrower than the block stands flush left, its caption as wide as it
        pstyle("Figure", "Figure", f'<w:keepNext/>{spacing(0, 0)}<w:jc w:val="{"left" if v.si else "center"}"/>',
               nxt="caption"),
        pstyle("caption", "caption", f'{spacing(6, 4, 10)}<w:jc w:val="both"/>',
               f"{fonts(SANS)}{size(8)}", nxt="FirstParagraph", extra='<w:uiPriority w:val="35"/><w:unhideWhenUsed/>'),
        # a caption above a table: the caption kept on the page of the table below it
        pstyle("TableCaption", "Table Caption", "<w:keepNext/><w:keepLines/>", based="caption", nxt="TableText"),
        pstyle("TableText", "Table Text", f'{spacing(0, 0, 10)}<w:jc w:val="left"/>', f"{fonts(SANS)}{size(8)}"),
        pstyle("Equation", "Equation", f"{eq_tabs}{spacing(6, 6)}<w:jc w:val=\"left\"/>", nxt="FirstParagraph"),
        # ---- lists, references, notes
        pstyle("ListBullet", "List Bullet",
               f'<w:numPr><w:numId w:val="2"/></w:numPr><w:ind w:left="{LIST_INDENT}" w:hanging="{LIST_INDENT}"/>',
               nxt="ListBullet"),
        pstyle("ListNumber", "List Number",
               f'<w:numPr><w:numId w:val="3"/></w:numPr><w:ind w:left="{LIST_INDENT}" w:hanging="{LIST_INDENT}"/>',
               nxt="ListNumber"),
        pstyle("Bibliography", "Bibliography",
               f'{spacing(0, 1.5, 10)}<w:ind w:left="{BIB_HANG}" w:hanging="{BIB_HANG}"/><w:jc w:val="left"/>',
               size(8), extra='<w:uiPriority w:val="37"/><w:unhideWhenUsed/>'),
        pstyle("FootnoteText", "footnote text", spacing(0, 0, 10), size(8),
               extra='<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'),
        pstyle("Header", "header", f"{hdr_tabs}{spacing(0, 0, 10)}<w:jc w:val=\"left\"/>",
               f"{fonts(SANS)}{size(8)}<w:color w:val=\"{GREY}\"/>", extra='<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'),
        # a line above the page number on page 1: licence, "not peer reviewed"
        pstyle("PreprintNotice", "Preprint Notice", f'{spacing(0, 2, 10)}<w:jc w:val="center"/>',
               f"{fonts(SANS)}{size(8)}<w:color w:val=\"{GREY}\"/>", based="Footer"),
        pstyle("Footer", "footer", f"{hdr_tabs}{spacing(0, 0, 10)}<w:jc w:val=\"center\"/>",
               f"{fonts(SANS)}{size(8)}<w:color w:val=\"{GREY}\"/>", extra='<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'),
        # ---- character styles
        cstyle("Label", "Label", label_rpr()),
        cstyle("CaptionLabel", "Caption Label", "<w:b/><w:bCs/>"),
        cstyle("ORCID", "ORCID", f'{fonts(SANS)}<w:b/><w:bCs/><w:color w:val="{ORCID_GREEN}"/>'
               '<w:vertAlign w:val="superscript"/>'),
        cstyle("Placeholder", "Placeholder", f'<w:b/><w:bCs/><w:color w:val="{RED}"/>'),
        cstyle("Hyperlink", "Hyperlink", f'<w:color w:val="{BLUE}"/>', extra='<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'),
        cstyle("RunInHeading", "Run-in Heading", f"{fonts(SANS)}<w:b/><w:bCs/>{size(10)}"),
        cstyle("Code", "Code", fonts(MONO)),
        cstyle("FootnoteReference", "footnote reference", '<w:vertAlign w:val="superscript"/>',
               extra='<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'),
        cstyle("LineNumber", "line number", f'{fonts(SANS)}{size(6)}<w:color w:val="{GREY}"/>',
               extra='<w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/>'),
        # ---- table style: rules as in booktabs (0.75 pt top and bottom, 0.5 pt under the header row)
        '<w:style w:type="table" w:customStyle="1" w:styleId="Booktabs"><w:name w:val="Booktabs"/>'
        '<w:basedOn w:val="TableNormal"/><w:uiPriority w:val="59"/><w:qFormat/>'
        f'<w:pPr>{spacing(0, 0, 10)}<w:jc w:val="left"/></w:pPr><w:rPr>{fonts(SANS)}{size(8)}</w:rPr>'
        '<w:tblPr><w:tblStyleRowBandSize w:val="1"/><w:tblStyleColBandSize w:val="1"/>'
        f'<w:tblBorders>{border("top", "000000", 6, 0)}{border("bottom", "000000", 6, 0)}</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
        '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblStylePr w:type="firstRow"><w:tblPr/><w:tcPr><w:tcBorders>'
        f'{border("bottom", "000000", 4, 0)}</w:tcBorders>'
        '<w:tcMar><w:top w:w="40" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/></w:tcMar></w:tcPr></w:tblStylePr>'
        '<w:tblStylePr w:type="lastRow"><w:tblPr/><w:tcPr>'
        '<w:tcMar><w:bottom w:w="40" w:type="dxa"/></w:tcMar></w:tcPr></w:tblStylePr>'
        "</w:style>",
        "</w:styles>",
    ]
    return "".join(s)


# ------------------------------------------------------------------ numbering
def numbering_xml(v: Variant) -> str:
    prefix = "S" if v.si else ""
    a, b, c = NUM_BOX[v.si]

    def lvl(i: int, text: str, style: str, ind: int) -> str:
        return (
            f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="{style}"/>'
            f'<w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/><w:suff w:val="tab"/>'
            f'<w:pPr><w:tabs><w:tab w:val="num" w:pos="{ind}"/></w:tabs><w:ind w:left="{ind}" w:hanging="{ind}"/></w:pPr>'
            "</w:lvl>"
        )

    def unused(i: int) -> str:
        return (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="none"/><w:lvlText w:val=""/>'
                '<w:lvlJc w:val="left"/></w:lvl>')

    headings = (
        '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="multilevel"/>'
        '<w:name w:val="preprint-style headings"/>'
        + lvl(0, f"{prefix}%1", "Heading1", a)
        + lvl(1, f"{prefix}%1.%2", "Heading2", b)
        + lvl(2, f"{prefix}%1.%2.%3", "Heading3", c)
        + "".join(unused(i) for i in range(3, 9))
        + "</w:abstractNum>"
    )

    def simple(aid: int, fmt: str, text: str, style: str, rpr: str) -> str:
        return (
            f'<w:abstractNum w:abstractNumId="{aid}"><w:multiLevelType w:val="singleLevel"/>'
            f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:pStyle w:val="{style}"/>'
            f'<w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/><w:suff w:val="tab"/>'
            f'<w:pPr><w:tabs><w:tab w:val="num" w:pos="{LIST_INDENT}"/></w:tabs>'
            f'<w:ind w:left="{LIST_INDENT}" w:hanging="{LIST_INDENT}"/></w:pPr><w:rPr>{rpr}</w:rPr></w:lvl>'
            "</w:abstractNum>"
        )

    return "".join(
        [
            HEAD,
            f"<w:numbering {NS}>",
            headings,
            simple(1, "bullet", "\u2022", "ListBullet", fonts(SERIF)),
            simple(2, "decimal", "%1.", "ListNumber", ""),
            '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>',
            '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>',
            '<w:num w:numId="3"><w:abstractNumId w:val="2"/></w:num>',
            "</w:numbering>",
        ]
    )


# ------------------------------------------------------------------ settings, fonts, headers
def settings_xml() -> str:
    return (
        f"{HEAD}<w:settings {NS}>"
        '<w:zoom w:percent="100"/><w:defaultTabStop w:val="709"/>'
        '<w:autoHyphenation/><w:consecutiveHyphenLimit w:val="0"/><w:hyphenationZone w:val="357"/>'
        '<w:doNotHyphenateCaps/><w:characterSpacingControl w:val="doNotCompress"/>'
        '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" '
        'w:val="15"/></w:compat>'
        '<m:mathPr><m:mathFont m:val="Cambria Math"/><m:brkBin m:val="before"/><m:brkBinSub m:val="--"/>'
        '<m:smallFrac m:val="0"/><m:dispDef/><m:lMargin m:val="0"/><m:rMargin m:val="0"/>'
        '<m:defJc m:val="centerGroup"/><m:wrapIndent m:val="1440"/><m:intLim m:val="subSup"/>'
        '<m:naryLim m:val="undOvr"/></m:mathPr>'
        '<w:themeFontLang w:val="en-GB"/><w:decimalSymbol w:val="."/><w:listSeparator w:val=","/>'
        "</w:settings>"
    )


def font_table_xml() -> str:
    def f(name: str, family: str, pitch: str) -> str:
        return f'<w:font w:name="{name}"><w:charset w:val="00"/><w:family w:val="{family}"/><w:pitch w:val="{pitch}"/></w:font>'

    return (
        f"{HEAD}<w:fonts {NS}>"
        + f(SERIF, "roman", "variable")
        + f(SANS, "swiss", "variable")
        + f(MONO, "modern", "fixed")
        + f("Cambria Math", "roman", "variable")
        + "</w:fonts>"
    )


def run(text: str, rpr: str = "") -> str:
    space = ' xml:space="preserve"' if text != text.strip() or "  " in text else ""
    props = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return f"<w:r>{props}<w:t{space}>{escape(text)}</w:t></w:r>"


def page_field(v: Variant) -> str:
    prefix = run("S") if v.si else ""
    return f'{prefix}<w:fldSimple w:instr=" PAGE \\* Arabic "><w:r><w:t>1</w:t></w:r></w:fldSimple>'


def header_xml(v: Variant, left: str, right: str) -> str:
    return (
        f'{HEAD}<w:hdr {NS}><w:p><w:pPr><w:pStyle w:val="Header"/></w:pPr>'
        f"{run(left)}<w:r><w:tab/></w:r><w:r><w:tab/></w:r>{run(right)}</w:p></w:hdr>"
    )


def empty_header_xml() -> str:
    return f'{HEAD}<w:hdr {NS}><w:p><w:pPr><w:pStyle w:val="Header"/></w:pPr></w:p></w:hdr>'


def footer_xml(v: Variant, notice: str = "") -> str:
    """The page number; on page 1 (notice given), the preprint notice in a line above it."""
    above = f'<w:p><w:pPr><w:pStyle w:val="PreprintNotice"/></w:pPr>{run(notice)}</w:p>' if notice else ""
    return f'{HEAD}<w:ftr {NS}>{above}<w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>{page_field(v)}</w:p></w:ftr>'


# ------------------------------------------------------------------ sections
def sect_pr(v: Variant, cols: int = 1, first: bool = False, continuous: bool = False) -> str:
    """Section properties: the 177.8 mm block, in one or two columns."""
    left, right = v.side_margin(FULL)
    refs = '<w:headerReference w:type="default" r:id="rIdHeader"/><w:footerReference w:type="default" r:id="rIdFooter"/>'
    if first:
        refs += '<w:headerReference w:type="first" r:id="rIdHeaderFirst"/><w:footerReference w:type="first" r:id="rIdFooterFirst"/>'
    col = (
        f'<w:cols w:num="2" w:space="{GUTTER}" w:equalWidth="1"/>' if cols == 2 else '<w:cols w:space="720"/>'
    )
    return (
        f"<w:sectPr>{refs}"
        + ('<w:type w:val="continuous"/>' if continuous else "")
        + f'<w:pgSz w:w="{v.paper.width}" w:h="{v.paper.height}"/>'
        + f'<w:pgMar w:top="{TOP}" w:right="{right}" w:bottom="{v.paper.bottom}" w:left="{left}" '
        f'w:header="{HEADER_DIST}" w:footer="{FOOTER_DIST}" w:gutter="0"/>'
        + col
        + ("<w:titlePg/>" if first else "")
        + '<w:docGrid w:linePitch="240"/></w:sectPr>'
    )


def para(style: str, content: str, sect: str = "") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{sect}</w:pPr>{content}</w:p>'


def labelled(style: str, label: str, text: str, sect: str = "") -> str:
    return para(style, f'<w:r><w:rPr><w:rStyle w:val="Label"/></w:rPr><w:t>{label}</w:t></w:r><w:r><w:tab/></w:r>{text}', sect)


def sup(text: str) -> str:
    return run(text, '<w:vertAlign w:val="superscript"/>')


def orcid(identifier: str, rid: str) -> str:
    """A green "iD" after an author's name, linked (relationship rid) to https://orcid.org/<identifier>."""
    return (f'<w:r><w:rPr><w:rStyle w:val="ORCID"/></w:rPr><w:t xml:space="preserve">\u2009</w:t></w:r>'
            f'<w:hyperlink r:id="{rid}"><w:r><w:rPr><w:rStyle w:val="ORCID"/></w:rPr><w:t>iD</w:t></w:r></w:hyperlink>')


def title_block(v: Variant, *, title: str, authors: str, affiliations: list[str], corresponding: str,
                dateline: str, abstract: str = "", keywords: str | None = None) -> list[str]:
    """Paragraphs of the title block; the last one carries the section break when the body has two columns."""
    out = [para("SupplementLabel", run("Supplementary Information"))] if v.si else []
    out += [para("Title", run(title)), para("Author", authors)]
    out += [para("Affiliation", a) for a in affiliations]
    out.append(para("CorrespondingAuthor", corresponding))
    out.append(para("DateLine", dateline))
    if v.si:  # no abstract or keywords in the supplement
        return out
    out.append(labelled("Abstract", "Abstract", abstract))
    if keywords is not None:
        out.append(labelled("Keywords", "Keywords", keywords))
    return out


def end_title_block(v: Variant, paragraphs: list[str]) -> list[str]:
    """Put the break into two columns (continuous) after the title block; the one-column layout needs none."""
    if v.si:
        return paragraphs
    last = paragraphs[-1]
    marker = "</w:pPr>"
    i = last.index(marker)
    paragraphs[-1] = last[:i] + sect_pr(v, cols=1, first=True) + last[i:]
    return paragraphs


BACK_MATTER = (
    ("Supporting Information", "What the supplementary information contains."),
    ("Author contributions", "Who did what, for example in CRediT roles."),
    ("Conflicts of interest", "There are no conflicts to declare."),
    ("Funding", "Funders and grant numbers."),
    ("Data availability", "Where the data and the code are kept."),
    ("Acknowledgements", "People and facilities that helped."),
)
NOTICE = "This preprint has not been peer reviewed. Licence: CC BY 4.0."


def template_body(v: Variant) -> str:
    authors = (
        run("First Author") + sup("1,2") + orcid("0000-0000-0000-0000", "rIdOrcid") + run(", Second Author")
        + sup("2,*") + run(" and Third Author") + sup("1")
    )
    paras = title_block(
        v,
        title="Title of the article",
        authors=authors,
        affiliations=[sup("1") + run("Department, Institution, Postcode City, Country"),
                      sup("2") + run("Department, Institution, Postcode City, Country")],
        corresponding=sup("*") + run("Corresponding author: name@example.org"),
        dateline=run("Version 1, day month year"),
        abstract=run("Abstract of one paragraph. Replace this text."),
        keywords=run("keyword; keyword; keyword"),  # its bottom border is the rule under the title block
    )
    paras = end_title_block(v, paras)
    paras += [
        para("Heading1", run("Introduction")),
        para("FirstParagraph", run("The first paragraph after a heading has no indent (style First Paragraph); "
                                   "the next ones are in the style Body Text.")),
        para("BodyText", run("Body text. Headings are numbered by the styles Heading 1 to 3; the style Heading "
                             "Unnumbered is for the statements after the conclusions and the references.")),
    ]
    if not v.si:  # the statements after the conclusions, in the usual order; delete those that do not apply
        paras += [x for heading, text in BACK_MATTER
                  for x in (para("HeadingUnnumbered", run(heading)), para("FirstParagraph", run(text)))]
    paras += [
        para("HeadingUnnumbered", run("References")),
        para("Bibliography", run("(1)") + "<w:r><w:tab/></w:r>" + run("Reference list, written by Zotero with "
                                                                      "the American Chemical Society style.")),
    ]
    final = sect_pr(v, cols=1 if v.si else 2, first=v.si, continuous=not v.si)
    return f'{HEAD}<w:document {NS}><w:body>{"".join(paras)}{final}</w:body></w:document>'


# ------------------------------------------------------------------ package
CT_MAIN = {
    "dotx": "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml",
}
WML = "application/vnd.openxmlformats-officedocument.wordprocessingml"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def content_types(kind: str, media: dict[str, bytes]) -> str:
    defaults = '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    defaults += '<Default Extension="xml" ContentType="application/xml"/>'
    if any(n.endswith(".png") for n in media):
        defaults += '<Default Extension="png" ContentType="image/png"/>'
    overrides = [
        ("/word/document.xml", CT_MAIN[kind]),
        ("/word/styles.xml", f"{WML}.styles+xml"),
        ("/word/numbering.xml", f"{WML}.numbering+xml"),
        ("/word/settings.xml", f"{WML}.settings+xml"),
        ("/word/fontTable.xml", f"{WML}.fontTable+xml"),
        ("/word/header1.xml", f"{WML}.header+xml"),
        ("/word/header2.xml", f"{WML}.header+xml"),
        ("/word/footer1.xml", f"{WML}.footer+xml"),
        ("/word/footer2.xml", f"{WML}.footer+xml"),
        ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"),
        ("/docProps/app.xml", "application/vnd.openxmlformats-officedocument.extended-properties+xml"),
    ]
    body = "".join(f'<Override PartName="{p}" ContentType="{t}"/>' for p, t in overrides)
    return f'{HEAD}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">{defaults}{body}</Types>'


def package_rels() -> str:
    return (
        f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/'
        'core-properties" Target="docProps/core.xml"/>'
        f'<Relationship Id="rId3" Type="{REL}/extended-properties" Target="docProps/app.xml"/>'
        "</Relationships>"
    )


def document_rels(extra: list[tuple[str, str, str, str | None]]) -> str:
    """extra: (id, type, target, target mode)."""
    rels = [
        ("rIdStyles", "styles", "styles.xml", None),
        ("rIdNumbering", "numbering", "numbering.xml", None),
        ("rIdSettings", "settings", "settings.xml", None),
        ("rIdFonts", "fontTable", "fontTable.xml", None),
        ("rIdHeader", "header", "header1.xml", None),
        ("rIdHeaderFirst", "header", "header2.xml", None),
        ("rIdFooter", "footer", "footer1.xml", None),
        ("rIdFooterFirst", "footer", "footer2.xml", None),
        *extra,
    ]
    body = "".join(
        f'<Relationship Id="{i}" Type="{REL}/{t}" Target="{escape(g)}"' + (f' TargetMode="{m}"' if m else "") + "/>"
        for i, t, g, m in rels
    )
    return f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>'


def core_xml(title: str, creator: str = "") -> str:
    return (
        f'{HEAD}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f"<dc:title>{escape(title)}</dc:title>"
        + (f"<dc:creator>{escape(creator)}</dc:creator>" if creator else "")
        + f"<dc:description>preprint-style v{VERSION}</dc:description>"
        "</cp:coreProperties>"
    )


def app_xml() -> str:
    return (
        f'{HEAD}<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f"<Application>preprint-style build_dotx.py</Application><AppVersion>{VERSION}</AppVersion>"
        '<Template>preprint-style.dotx</Template></Properties>'
    )


def write_package(
    path: Path,
    v: Variant,
    kind: str,
    document: str,
    title: str,
    running: tuple[str, str],
    media: dict[str, bytes] | None = None,
    extra_rels: list[tuple[str, str, str, str | None]] | None = None,
    notice: str = "",
    creator: str = "",
) -> None:
    media = media or {}
    parts: list[tuple[str, bytes]] = [
        ("[Content_Types].xml", content_types(kind, media).encode()),
        ("_rels/.rels", package_rels().encode()),
        ("docProps/core.xml", core_xml(title, creator).encode()),
        ("docProps/app.xml", app_xml().encode()),
        ("word/document.xml", document.encode()),
        ("word/_rels/document.xml.rels", document_rels(extra_rels or []).encode()),
        ("word/styles.xml", styles_xml(v).encode()),
        ("word/numbering.xml", numbering_xml(v).encode()),
        ("word/settings.xml", settings_xml().encode()),
        ("word/fontTable.xml", font_table_xml().encode()),
        ("word/header1.xml", header_xml(v, *running).encode()),
        ("word/header2.xml", empty_header_xml().encode()),
        ("word/footer1.xml", footer_xml(v).encode()),
        ("word/footer2.xml", footer_xml(v, notice).encode()),
        *((f"word/media/{n}", data) for n, data in sorted(media.items())),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        for name, data in parts:
            info = zipfile.ZipInfo(name, ZIP_DATE)
            info.compress_type = zipfile.ZIP_STORED if name.endswith(".png") else zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 0
            z.writestr(info, data)


def build(folder: Path) -> list[Path]:
    written = []
    for v in VARIANTS:
        path = folder / f"{v.stem}.dotx"
        right = "Supplementary Information" if v.si else "Author et al."
        write_package(path, v, "dotx", template_body(v), f"preprint-style template ({v.stem})", ("Short title", right),
                      extra_rels=[("rIdOrcid", "hyperlink", "https://orcid.org/0000-0000-0000-0000", "External")],
                      notice=NOTICE)
        written.append(path)
    return written


def parts(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare a fresh build with the files in word/")
    args = parser.parse_args()
    if not args.check:
        for p in build(WORD):
            print(p.relative_to(ROOT))
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fresh = build(Path(tmp))
        bad = 0
        for f in fresh:
            kept = WORD / f.name
            if not kept.exists():
                print(f"missing: word/{f.name}")
                bad += 1
            elif kept.read_bytes() == f.read_bytes():
                print(f"identical file: word/{f.name}")
            elif parts(kept) == parts(f):
                print(f"identical XML parts: word/{f.name}")
            else:
                print(f"DIFFERENT: word/{f.name}")
                bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
