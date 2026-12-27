# preprint-style in Word

Two templates, both A4: `word/preprint-style.dotx` for the main text in two columns, and
`word/preprint-style-si.dotx` for the supplementary information in one column across the text block. Open one
(double click, or File, New from Template) to start a document. The examples are
[`word/example.docx`](../word/example.docx) and [`word/example-si.docx`](../word/example-si.docx).

## Styles

| style | for |
|---|---|
| Supplement Label, Title, Author, Affiliation, Corresponding Author | the title block; superscripts by hand |
| ORCID | the "iD" after an author's name; link it to https://orcid.org/ and the author's iD |
| Date Line | "Version 1, 27 December 2026" under the corresponding author |
| Abstract, Keywords | the label in the character style Label, then a tab, then the text |
| Heading 1, 2, 3 | numbered headings |
| Heading Unnumbered | the statements after the conclusions, and References |
| First Paragraph, Body Text | the paragraph after a heading (no indent), and the others |
| Figure, caption, Caption Label | the paragraph that holds a picture, its caption, and the bold "Figure 1." |
| Table Caption | the caption above a table, kept on the page of the table |
| Table Text and the table style Booktabs | tables with rules as in LaTeX |
| Equation | Tab, the equation, Tab, the number: centred, number at the right edge of the column |
| List Bullet, List Number | lists |
| Bibliography | the reference list |
| Preprint Notice | the line above the page number on page 1 (in the first-page footer) |
| Placeholder, Code, Run-in Heading, Hyperlink | character styles |

The main template lists the statements after the conclusions in the usual order: Supporting Information, Author
contributions, Conflicts of interest, Funding, Data availability, Acknowledgements. Delete those that do not apply.

**Page 1.** Edit the Date Line, or delete it. In the supplement its bottom border is the rule under the title
block; if you delete it, give the Corresponding Author paragraph a bottom border. The licence and "not peer
reviewed" line sits in the first-page footer (double click the foot of page 1) in the style Preprint Notice; delete
the text to leave it empty.

**Sections.** In the main template the title block is a section of one column; a continuous section break follows,
and the text runs in two columns. For a figure or table across both columns, insert a continuous section break
before and after it (Layout, Breaks, Continuous) and set the section between them to one column.

**Supplement.** The text has one column across the whole block. A figure is centred. For a figure or table
narrower than the block, centre the table and give its caption a left and a right indent (Format, Paragraph) of half
the difference between the block and the float, so that the caption is as wide as the float and stands under or
above it. A caption of one line: set it centred.

**Running head.** Edit the header of the second page: short title at the left, authors at the right. The first page
has no running head.

**Captions.** Word's Insert Caption gives "Figure 1"; apply the character style Caption Label to "Figure 1.",
number included. In the supplement, write "Figure S" before the number field.

**Line numbers** are off. For a review copy: Layout, Line Numbers, Continuous, in each section of the text.

**Maths font.** Word sets equations in Cambria Math, which every copy of Word has. STIX Two Math is closer to Times
and comes with macOS; choose it as the default font for maths in Word's equation options. On Windows install it
first ([STIX fonts](https://github.com/stipub/stixfonts)).

## References with Zotero

Install `word/preprint-style-acs.csl` once: double click it, or in Zotero's settings, Cite, the + button. Then
choose "ACS (preprint-style)" in the Zotero tab of Word, Document Preferences. It writes the references as
`achemso.bst` does in LaTeX: superscript numbers, article titles as stored, the full journal name, year in bold,
volume in italic, no issue number, "DOI: ..." at the end; all authors up to 15, and from 16 the first author and
"et al.". `tools/check_csl.py` checks this entry by entry against the LaTeX output.

The paragraph style Bibliography shapes the list: 8 / 10 pt, the number in parentheses hanging. This has not yet
been tested inside Zotero, which may set its own indent and spacing; if it does, apply the style Bibliography to
the list again.

The style is derived from "American Chemical Society" of the CSL repository (commit `a81be93` of 2026-08-28),
which instead links the DOI, prints issue numbers, sets titles in title case, uses the short journal name and
lists all authors.

## Known differences between LaTeX and Word

- **Line breaks.** LaTeX breaks paragraphs as a whole and microtype stretches letters slightly, so it often needs a
  line less than Word for the same text.
- **Floats.** LaTeX moves figures and tables to the top of a column or page; Word keeps them where they are in the
  text.
- **Equations.** A numbered equation in Word is inline maths between tabs, so fractions are smaller than in a LaTeX
  display; Cambria Math differs from newtxmath unless STIX Two Math is chosen.
- **Lists.** LaTeX puts 4 pt above and below a list; Word puts none.
- **Run-in headings** have 3 pt above them in LaTeX; in Word they are a character style in a normal paragraph.
- **Space above a caption at the top of a page.** Word keeps the 6 pt before a table caption there; LaTeX does not.
- **DOIs.** Word may break a DOI at a hyphen, which can then read as part of the DOI; LaTeX breaks it without a
  hyphen.
- **Last page.** Neither program balances the two columns of the last page.
- **References.** The same text, checked for the example and for lists of 2, 15 and 16 authors. A BibTeX entry with
  "and others" and fewer than 16 names prints "others" in LaTeX; Zotero has no such entry.
- **PDF properties.** Word for Mac leaves the title and authors out of the PDF it exports; `tools/pdf_info.py`
  writes them in.
- **Tested with** TeX Live 2025, Microsoft Word for Mac and pandoc 3.15 (citeproc) for the citation style; not yet
  with Word for Windows or inside Zotero.
