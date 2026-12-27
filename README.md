# preprint-style

One look for preprints, supplementary information and drafts, in LaTeX and in Word: the same page, columns, fonts,
sizes, spacing, headings, captions, tables and references. Figures drawn at their printed size with
[figure-style](https://github.com/almakhmudov/figure-style) go in at 100 %.

![Page 1 of the example in LaTeX (left) and in Word (right)](docs/latex-word.png)

The examples, with dummy content: the main text in [LaTeX](latex/example/main.pdf) and in
[Word, exported to PDF](word/example.pdf); the supplementary information in [LaTeX](latex/example/supplement.pdf)
and in [Word, exported to PDF](word/example-si.pdf), compared in [`docs/latex-word-si.png`](docs/latex-word-si.png).

## Files

| file | what it is |
|---|---|
| `latex/preprintstyle.cls` | the LaTeX class (pdfLaTeX) |
| `word/preprint-style.dotx` | Word template, A4, two columns |
| `word/preprint-style-si.dotx` | Word template, A4, supplementary information: one column across the text block |
| `word/preprint-style-letter.dotx`, `word/preprint-style-si-letter.dotx` | the same on US letter paper |
| `word/preprint-style-acs.csl` | Zotero citation style "ACS (preprint-style)": references as in the LaTeX class |
| `SHA256SUMS` | checksums of these six files for this version |
| `latex/example/`, `word/example.docx`, `word/example-si.docx` | the examples and their figures |
| `tools/` | generator and checker of the Word templates, checks of the LaTeX examples |

## Use in a project

Copy the files into the project, pinned to one version, so that a manuscript looks the same when the style changes
later. Each file names its version: the class in `\ProvidesClass` and in its first line, the templates in their
document properties (File, Properties) and in `word/styles.xml`.

```sh
v=v0.1.0
curl -LO https://raw.githubusercontent.com/almakhmudov/preprint-style/$v/latex/preprintstyle.cls
curl -LO https://raw.githubusercontent.com/almakhmudov/preprint-style/$v/word/preprint-style.dotx
curl -LO https://raw.githubusercontent.com/almakhmudov/preprint-style/$v/word/preprint-style-acs.csl
```

To check later that the copies are still those of the version, compare them with that version's `SHA256SUMS`:

```sh
curl -sL https://raw.githubusercontent.com/almakhmudov/preprint-style/$v/SHA256SUMS -o SHA256SUMS.preprint-style
shasum -a 256 preprintstyle.cls preprint-style.dotx   # the same values as in SHA256SUMS.preprint-style
```

In a clone of this repository, `python tools/checksums.py --verify path/to/preprintstyle.cls` does the comparison
by file name, after `git checkout v0.1.0`.

## Page

The numbers are the same in LaTeX and Word.

| | A4 | US letter |
|---|---|---|
| text block | 177.8 x 249.1 mm (59 lines) | 177.8 x 232.1 mm (55 lines) |
| margins: top, bottom, left and right | 23.0, 24.9, 16.1 and 16.1 mm | 23.0, 24.3, 19.05 and 19.05 mm |
| two columns | 85 mm, gutter 7.8 mm | 85 mm, gutter 7.8 mm |
| supplement | one column of 177.8 mm, body 10 / 13 pt | the same |
| one column (drafts, LaTeX only) | 140 mm, centred | 140 mm, centred |
| running head, page number | baselines 14.5 mm from the top and 14 mm from the foot | the same |

The text block is 7 in (177.8 mm), the widest ACS double-column figure. Single-column figures of ACS (84.7 mm),
RSC (83 mm) and AIP (85 mm) fit the 85 mm column, and double-column figures of RSC (171 mm) and AIP (170 mm) fit
the text block. The supplement is as wide as the main text: one column across the 177.8 mm block, with 1 pt more
leading (10 / 13 pt) for the long line, so that a figure drawn for the full width of the main text keeps its size.
The draft option `onecolumn` keeps a measure of 140 mm; its full-width figures and tables (`figure*`, `table*`)
take the whole block.

## Type

| element | LaTeX | Word | size / leading |
|---|---|---|---|
| body, abstract | TeX Gyre Termes | Times New Roman | 10 / 12 pt, justified, indent 1 em |
| maths | newtxmath | Cambria Math (see below) | 10 pt |
| title | TeX Gyre Heros bold | Arial bold | 17 / 20 pt |
| authors | Heros | Arial | 10 / 13 pt |
| affiliations, corresponding author | Heros | Arial | 8 / 10 pt |
| labels (Abstract, Keywords, article type) | Heros bold capitals, tracked 0.5 pt | Arial bold capitals, tracked 0.5 pt | 8 pt |
| heading 1, 2, 3 | Heros bold, bold, italic | Arial bold, bold, italic | 11 / 13, 10 / 12, 10 / 12 pt |
| captions, tables | Heros, label bold | Arial, label bold | 8 / 10 pt |
| references | Termes | Times New Roman | 8 / 10 pt, ragged right |
| running head, page number | Heros, grey | Arial, grey | 8 pt |
| code | TeX Gyre Cursor | Courier New | 10 pt |

Headings are numbered 1, 1.1 and 1.1.1 (S1, S1.1 and S1.1.1 in the supplement); the number sits in a box of fixed
width, so that a heading of two lines hangs. Links to web addresses and DOIs are blue (`#0072B2`, the blue of
figure-style); links within the document (references to figures, tables, equations and citations) are black in
both programs, because Word cannot colour them.

## LaTeX

```latex
\documentclass[cleveref]{preprintstyle}   % options below
\title{Title of the article}
\runningtitle{Short title}                % running head, left
\runningauthor{Author et al.}             % running head, right
\articletype{Preprint}                    % optional label above the title
\author[1,2]{First Author}
\author[2,*]{Second Author}               % * marks the corresponding author
\affiliation[1]{Department, Institution, Postcode City, Country}
\affiliation[2]{Department, Institution, Postcode City, Country}
\email{name@example.org}
\begin{abstract} ... \end{abstract}
\keywords{keyword; keyword}
\begin{document}
\maketitle
...
\bibliography{references}
\end{document}
```

| option | effect |
|---|---|
| `twocolumn` (default), `onecolumn` | two columns of 85 mm, or one of 140 mm (drafts) |
| `a4paper` (default), `letterpaper` | paper size |
| `si` | supplementary information: one column across the 177.8 mm block, body 10 / 13 pt; S before the numbers of sections, equations, figures, tables and pages; a "Supplementary Information" label above the title; no abstract or keywords (a warning if given), so one rule closes the title block |
| `lineno` | line numbers for review copies |
| `final` | every `\ph{}` left in the text is an error, so the build fails |
| `cleveref` | loads cleveref after hyperref (`\cref`, `\Cref`; "Figure 1", "Table 1", "Eq. (1)") |

| command | effect |
|---|---|
| `\ph{text}` | placeholder in bold red; the log counts the placeholders left; also in headings and captions |
| `\panel{a}` | a panel letter as in figure-style: (a) |
| `\cite{key}` | superscript number; write it before the punctuation, it moves after it |

The class loads amsmath, newtxmath, siunitx, mhchem (version 4), booktabs, graphicx, microtype, caption, titlesec,
fancyhdr, enumitem, xcolor, achemso and hyperref; tables are set in the sans-serif font at 8 pt with booktabs rules
(0.75 pt above and below, 0.5 pt under the header). Include figures at their natural size, without `width=`, so
that the 8 pt lettering stays 8 pt.

It needs pdfLaTeX and LaTeX 2023-11-01 or newer (TeX Live 2023 or later, or MiKTeX with the same packages); it was
tested with TeX Live 2025. Build with `latexmk -pdf main.tex`.

### References

ACS style with article titles and DOIs: `achemso.bst` through the achemso package (natbib, numbers in superscript,
sorted and compressed, reference numbers in parentheses). achemso writes its settings to `acs-<jobname>.bib` next
to the document; keep that file out of version control. Author lists longer than 15 names are cut to the first
author and "et al.".

## Word

Open a template (double click, or File, New from Template) to start a document. Apply the styles from the Styles
pane; the important ones:

| style | for |
|---|---|
| Article Type, Title, Author, Affiliation, Corresponding Author | the title block; superscripts by hand |
| Abstract, Keywords | the label in the character style Label, then a tab, then the text |
| Heading 1, 2, 3 | numbered headings |
| Heading Unnumbered | Acknowledgements, Data availability, References |
| First Paragraph, Body Text | the paragraph after a heading (no indent), and the others |
| Figure, caption, Caption Label | the paragraph that holds a picture, its caption, and the bold "Figure 1." or "Table 1." |
| Table Caption | the caption above a table: the caption style, kept on the page of the table below it |
| Table Text and the table style Booktabs | tables with rules as in LaTeX |
| Equation | Tab, the equation, Tab, the number: centred, number at the right edge of the column |
| List Bullet, List Number | lists |
| Bibliography | the reference list |
| Placeholder, Code, Run-in Heading, Hyperlink | character styles |

**Sections.** The title block is a section of one column; a continuous section break follows, and the text runs
in two columns. For a figure or table across both columns, insert a continuous section break before and after it
(Layout, Breaks, Continuous) and set the section between them to one column (Layout, Columns, One). In the
supplement template the text has one column across the whole block, so a figure of any width goes in at its place;
the title block has no abstract or keywords, and the bottom border of the Corresponding Author paragraph is the
rule under it.

**Running head.** Edit the header of the second page (double click it): short title at the left, authors at the
right. The first page has no running head.

**Captions.** Word's Insert Caption gives "Figure 1"; apply the character style Caption Label to "Figure 1." In the
supplement, write "Figure S" before the number field.

**Line numbers** are off. For a review copy: Layout, Line Numbers, Continuous, in each section of the text.

**Maths font.** Word sets equations in Cambria Math. STIX Two Math matches Times better and is installed with macOS
(`/System/Library/Fonts/Supplemental/STIXTwoMath.otf`); choose it as the default font for math regions in Word's
equation options. On Windows it must be installed first ([STIX fonts](https://github.com/stipub/stixfonts)). The
templates keep Cambria Math, which every copy of Word has.

**References.** Use Zotero with the citation style `word/preprint-style-acs.csl`, "ACS (preprint-style)". Install
it once: double-click the file, or in Zotero's settings, Cite, the + button, choose the file. Then choose it in
the Zotero tab of Word, Document Preferences. It writes the references as `achemso.bst` does in the LaTeX class:
superscript numbers, article titles as stored, the full journal name, year in bold, volume in italic, no issue
number, "DOI: ..." at the end; all authors up to 15, and from 16 the first author and "et al.".
`tools/check_csl.py` checks this entry by entry against the LaTeX output.

The paragraph style Bibliography shapes the list: 8 / 10 pt Times New Roman, the number in parentheses hanging
5 mm. This has not yet been tested with Zotero, which may set its own indent and spacing on the list; if it does,
select the list and apply the style Bibliography again.

The style is derived from "American Chemical Society" of the CSL repository (ACS Guide 2026 revision, commit
`a81be93` of 2026-08-28), which instead links the DOI, prints issue numbers, sets titles in title case, uses the
short journal name and lists all authors.

## Known differences between LaTeX and Word

- **Line breaks.** LaTeX breaks paragraphs as a whole and microtype stretches letters slightly, so it often needs a
  line less than Word for the same text. Hyphenation is on in both.
- **Floats.** LaTeX moves figures and tables to the top of a column or page; Word keeps them where they are in the
  text. A full-width table or figure in Word is a section of one column, at its place in the text.
- **Equations.** A numbered equation in Word is inline maths between tabs, so fractions are set smaller than in a
  LaTeX display. Cambria Math differs from newtxmath unless STIX Two Math is chosen (above).
- **Space above a caption at the top of a page.** Word keeps the 6 pt before a table caption at the top of a page;
  LaTeX does not.
- **Run-in headings** (`\paragraph`) have 3 pt above them in LaTeX; in Word they are the character style Run-in
  Heading at the start of a normal paragraph.
- **References.** The same text with `preprint-style-acs.csl`, checked for the example and for lists of 2, 15
  and 16 authors. A BibTeX entry with "and others" and fewer than 16 names prints "others" in LaTeX; Zotero
  has no such entry.
- **Tested with** TeX Live 2025, Microsoft Word for Mac and pandoc 3.15 (citeproc) for the citation style; not
  yet with Word for Windows or inside Zotero.

## Development

```sh
pixi run dotx            # write the Word templates, word/example.docx and word/example-si.docx
pixi run reproducible    # build again and compare: the same file, or the same XML parts
pixi run check-dotx      # list every style with font, size and spacing, and the sections
pixi run latex           # build the LaTeX examples (TeX Live on PATH)
pixi run check-latex     # examples, option variants, the final option, embedded fonts
pixi run -e figures figures   # draw the example figures with figure-style v0.3.0
pixi run -e figures compare   # docs/latex-word.png and docs/latex-word-si.png
pixi run check-csl       # the Zotero style against the LaTeX references (pandoc)
pixi run checksums       # write SHA256SUMS after a change to a distributed file
```

`word/example.pdf` and `word/example-si.pdf` are exported by Microsoft Word for Mac:
`osascript tools/word_to_pdf.applescript "$PWD/word/example.docx" "$PWD/word/example.pdf"`, and the same for
`example-si`.
The reasons behind the style, and what is still open, are in [`STYLE_GUIDE.md`](STYLE_GUIDE.md); changes in
[`CHANGELOG.md`](CHANGELOG.md). Versions are semantic, with tags `vX.Y.Z`.

## How to cite

"Cite this repository" on GitHub reads [`CITATION.cff`](CITATION.cff). Cite the version you used.

## Licence

MIT (see `LICENSE`), except `word/preprint-style-acs.csl`: like the CSL style it is derived from, it is under the
[Creative Commons Attribution-ShareAlike 3.0 licence](https://creativecommons.org/licenses/by-sa/3.0/), with the
attribution to its original authors kept in the file. The example references in `latex/example/example.bib` are real publications; their metadata
are from Crossref.
