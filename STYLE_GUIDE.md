# Style guide

The record of what this style decides and why. The settings themselves are in `latex/preprintstyle.cls` and
`tools/build_dotx.py`, which share their numbers; change both together, then rebuild the templates and the examples.

## Settled

- **One look in two programs.** LaTeX and Word have the same page, columns, fonts, sizes, leading, space before and
  after, indents, rules and colours. Where Word cannot follow, the difference is listed in the README.
- **Text block.** 177.8 mm (7 in), the widest ACS double-column figure; two columns of 85 mm with a gutter of
  7.8 mm. ACS, RSC and AIP single-column figures (84.7, 83 and 85 mm) and the RSC and AIP double-column figures (171
  and 170 mm) go in at 100 %, as drawn with figure-style.
- **Text height.** A whole number of 12 pt lines: 59 on A4, 55 on US letter. Top margin 23 mm; the bottom margin is
  what remains (24.9 and 24.3 mm), slightly larger than the top. Left and right margins equal.
- **Supplement.** One column across the 177.8 mm block, as wide as the main text, so that a full-width figure has
  the same size in both. The long line (about 110 characters) gets 1 pt more leading: body 10 / 13 pt.
- **One column (drafts, LaTeX only).** A measure of 140 mm, about 80 to 90 characters of body text, centred on the
  page; full-width floats keep the 177.8 mm block.
- **Fonts.** A Times design for text and maths (TeX Gyre Termes and newtxmath; Times New Roman), a Helvetica design
  for the title, headings, labels, captions, tables and running heads (TeX Gyre Heros; Arial), matching the Arial
  lettering of figure-style figures. Code in a Courier design (TeX Gyre Cursor; Courier New), so that both programs
  have it. pdfLaTeX, so that the fonts are Type 1 and embedded.
- **Sizes.** Body 10 / 12 pt; small text (`\small`) 9 / 11 pt; captions, tables, references, notes,
  affiliations 8 / 10 pt, as the 8 pt lettering of the figures; title 17 / 20 pt; heading 1 11 / 13 pt, headings 2
  and 3 10 / 12 pt.
- **Paragraphs.** Justified, hyphenated, indented by 1 em (10 pt), without space between them; no indent after a
  heading. No widows or orphans in LaTeX; widow control in Word.
- **Headings.** Sans-serif bold, numbered 1, 1.1, 1.1.1; the third level in italic. Numbers in a box of fixed width
  (6, 8.5 and 11.5 mm; 8, 10.5 and 14 mm with the S of the supplement), so a long heading hangs. Space above and
  below: 12 / 4, 9 / 3 and 6 / 2 pt. Unnumbered headings for acknowledgements, data availability and references.
- **Title block.** Across the full width, left aligned: optional label (article type, or "Supplementary
  Information"), title, authors with superscript affiliation marks and an asterisk for the corresponding author,
  affiliations one per line, the corresponding author's e-mail. Then abstract and keywords between two hairlines
  (0.5 pt, grey `#808080`), with their labels in a column of 25 mm.
- **Labels.** Abstract, Keywords and the article type: sans-serif bold capitals,
  8 pt, tracked by 0.5 pt (60/1000 em in LaTeX). The article type in blue.
- **Captions.** 8 / 10 pt sans-serif, justified, with a bold label "Figure 1." or "Table 1."; figure captions below
  the figure, table captions above the table.
- **Tables.** 8 / 10 pt sans-serif; rules as booktabs: 0.75 pt above and below, 0.5 pt under the header row, no
  vertical rules; text flush with the ends of the rules.
- **Equations.** Centred, numbered "(1)" at the right edge of the column.
- **Colours.** Blue `#0072B2` (figure-style blue, Okabe-Ito) for links to web addresses and DOIs and for the article
  type; red `#CC0000` for placeholders; grey `#666666` for running heads and line numbers.
- **Links.** Web addresses and DOIs in blue; cross-references and citations in black, because Word cannot colour
  its cross-reference fields and Zotero's citations, and both programs should look alike.
- **Running heads.** Pages after the first: short title at the left, authors (or "Supplementary Information") at the
  right, 8 pt grey sans-serif, no rule. Page number centred at the foot of every page; S1, S2 in the supplement.
- **Placeholders.** Bold red; the LaTeX option `final` turns any placeholder left into an error.
- **References.** ACS style with article titles and DOIs, numbered superscript citations: `achemso.bst` with
  natbib in LaTeX; in Word, `word/preprint-style-acs.csl`, derived from the CSL "American Chemical Society" style
  so that it writes the same text as achemso (DOI as "DOI: ...", no issue numbers, all authors up to 15 and the
  first author with "et al." from 16, titles and journal names as stored). Reference list 8 / 10 pt, ragged right, the
  number in parentheses in a hanging indent.
- **Floats (LaTeX).** Up to 90 % of a page for floats at the top, at least 7 % text, float pages at least 80 % full
  and filled from the top, so that a figure is rarely alone on a page in the middle of white space. `\raggedbottom`.
- **Supplement.** Option `si` and the templates `*-si.dotx`: one column across the text block, S before every
  number, the label "Supplementary Information" above the title, no abstract or keywords; one rule closes the title
  block.
- **Distribution.** Projects copy the files pinned to a tag; each file names its version; `SHA256SUMS` lists the
  checksums of the five distributed files for each version.
- **Versions.** Semantic versions with tags `vX.Y.Z`. A change that alters how an existing document looks is at
  least a minor version.

## Provisional

- Header and footer distances in Word (10.65 and 13.2 mm) are measured so that the baselines fall where LaTeX puts
  them (14.5 mm from the top, 14 mm from the foot); they depend on how Word places a line of exact height and were
  measured with Word for Mac (version current on 2026-12-27).
- Lists: 5 mm indent, no space between items, 4 pt above and below the list in LaTeX.
- The Word paragraph style Bibliography for lists inserted by Zotero: not yet tested with Zotero, which may set its
  own indents and spacing.

## To be decided

- Maths font in Word: Cambria Math (every Word has it) or STIX Two Math (closer to Times; part of macOS, to be
  installed on Windows). The templates keep Cambria Math for now.
- A style for footnotes beyond their size (8 / 10 pt).
- A thesis or report variant.

## Decision log

- 2026-12-27: name, scope and licence; a class of its own on top of `article`, not REVTeX; pdfLaTeX with TeX Gyre
  Termes, newtxmath and TeX Gyre Heros, Times New Roman and Arial in Word; A4 by default with a letter option; two
  columns of about 85 mm with a gutter of about 8 mm in a text block of about 178 mm; 10 / 12 pt body; captions and
  tables 8 pt sans-serif; numbered sans-serif headings; references with achemso.bst and Zotero's ACS style; options
  si, lineno, final; versions pinned by copying files, with checksums; the Word template also in two columns.
- 2026-12-27, in building version 0.1.0: text block 177.8 mm with a 7.8 mm gutter, so that ACS double-column and
  AIP single-column figures fit exactly; 59 / 55 lines; one-column measure 140 mm with full-width floats at
  177.8 mm; internal links black; code in TeX Gyre Cursor and Courier New; Word templates for letter paper as
  separate files; the rule under the title block is the bottom border of the Keywords paragraph in Word, so the
  supplement templates keep a Keywords line.
- 2026-12-27: references: achemso.bst in LaTeX, and in Word a CSL style derived from the CSL "American Chemical
  Society" style that matches its output, rather than moving LaTeX towards the CSL repository's ACS Guide 2026
  details. The CSL file keeps its CC BY-SA 3.0 licence.
- 2026-12-27: no summary or "Significance" box: a preprint does not need one. `\summarybox` and the Word
  styles Summary Box Title and Summary Box are removed.
- 2026-12-27: the supplement as wide as the main text: one column of 177.8 mm instead of 140 mm, body 10 / 13 pt
  for the long line; no abstract or keywords in the supplement. The draft option `onecolumn` keeps 140 mm. A Word
  example of the supplement, exported by Word, beside the LaTeX one.
