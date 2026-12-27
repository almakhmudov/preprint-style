# Style guide

The record of what this style decides and why. The settings themselves are in `latex/preprintstyle.cls` and
`tools/build_dotx.py`, which share these numbers; how to change them is in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Settled

- **One look in two programs.** LaTeX and Word have the same page, fonts, sizes, leading, space before and after,
  indents, rules and colours. Where Word cannot follow, the difference is listed in [`docs/word.md`](docs/word.md).
- **Page.**

  | | A4 | US letter (LaTeX only) |
  |---|---|---|
  | text block | 177.8 x 249.1 mm, 59 lines | 177.8 x 232.1 mm, 55 lines |
  | margins: top, bottom, left and right | 23.0, 24.9, 16.1 and 16.1 mm | 23.0, 24.3, 19.05 and 19.05 mm |
  | columns | two of 85 mm, gutter 7.8 mm | the same |
  | running head, page number | baselines 14.5 mm from the top and 14 mm from the foot | the same |

  The text block is 7 in, the widest ACS double-column figure. ACS, RSC and AIP single-column figures (84.7, 83
  and 85 mm) fit the 85 mm column, and RSC and AIP double-column figures (171 and 170 mm) the text block, as drawn
  with figure-style. The text height is a whole number of 12 pt lines; the bottom margin is what remains, slightly
  larger than the top.
- **Supplement.** One column across the 177.8 mm block, as wide as the main text, so that a full-width figure has
  the same size in both; S before every number; the label "Supplementary Information" above the title; no abstract
  or keywords. The body is 11 / 14 pt, which gives 111 to 121 characters in a full line of the example: still long,
  but readable with the extra leading. Figures and tables narrower than the block are centred with a caption as wide
  as they are, so that caption and float share their edges; a caption of one line is centred, a longer one justified
  with its last line flush left.
- **Fonts.** A Times design for text and maths (TeX Gyre Termes and newtxmath; Times New Roman), a Helvetica design
  for the title, headings, labels, captions, tables and running heads (TeX Gyre Heros; Arial), matching the Arial
  lettering of figure-style figures; code in a Courier design (TeX Gyre Cursor; Courier New). pdfLaTeX, so that the
  fonts are Type 1 and embedded.
- **Sizes.**

  | element | size / leading |
  |---|---|
  | body, abstract | 10 / 12 pt, justified, indent 1 em, no space between paragraphs (supplement 11 / 14 pt) |
  | title | 17 / 20 pt, bold sans |
  | authors | 10 / 13 pt sans |
  | affiliations, corresponding author, date line | 8 / 10 pt sans |
  | labels (Abstract, Keywords, Supplementary Information) | 8 pt bold sans capitals, tracked 0.5 pt |
  | heading 1; headings 2 and 3 | 12 / 14 pt; 10 / 12 pt; bold, bold and italic sans |
  | captions, tables, references, notes | 8 / 10 pt, as the lettering of the figures |
  | running head, page number, preprint notice | 8 pt grey sans |

- **Paragraphs.** Justified, hyphenated; no indent after a heading; no widows or orphans in LaTeX, widow control in
  Word; one space between sentences (`\frenchspacing`), as Word sets them.
- **Headings.** Numbered 1, 1.1, 1.1.1. Numbers in a box of fixed width (6, 8.5 and 11.5 mm; 8, 10.5 and 14 mm with
  the S of the supplement), so a long heading hangs. Space above and below: 12 / 4, 9 / 3 and 6 / 2 pt. The
  statements after the conclusions are unnumbered, in this order: Supporting Information, Author contributions,
  Conflicts of interest, Funding, Data availability, Acknowledgements. Supporting Information comes first as in ACS
  journals; the next ones, and Acknowledgements last before the references, follow the RSC article template.
- **Title block.** Across the full width, left aligned: title; authors with superscript affiliation marks, an
  asterisk for the corresponding author and an optional ORCID "iD"; affiliations one per line; the corresponding
  author's e-mail; a date line, "Version 2, 27 December 2026". Then abstract and keywords between two hairlines
  (0.5 pt, grey `#808080`), their labels in a column of 25 mm. No article-type label: on a preprint it states the
  obvious.
- **Page 1 notice.** An optional line above the page number on page 1 for the licence and "not peer reviewed";
  empty by default, because the preprint server may print its own.
- **ORCID.** A green (`#A6CE39`) bold "iD" in superscript after the name, linked to orcid.org. Text, not the logo,
  so that LaTeX needs no graphics package and Word no picture.
- **Captions.** 8 / 10 pt sans-serif, justified, with a bold label "Figure 1." or "Table 1.", number included;
  figure captions below the figure, table captions above the table.
- **Tables.** 8 / 10 pt sans-serif; booktabs rules, 0.75 pt above and below, 0.5 pt under the header row; no
  vertical rules; text flush with the ends of the rules.
- **Equations.** Centred, numbered "(1)" at the right edge of the column.
- **Colours.** Blue `#0072B2` (figure-style blue, Okabe-Ito) for links to web addresses and DOIs and for the
  supplement label; red `#CC0000` for placeholders; grey `#666666` for running heads, page numbers, the notice and
  line numbers.
- **Links.** Web addresses and DOIs in blue; cross-references and citations in black, because Word cannot colour
  its cross-reference fields and Zotero's citations.
- **Running heads.** Pages after the first: short title at the left, authors (or "Supplementary Information") at the
  right, no rule. Page number centred at the foot of every page; S1, S2 in the supplement.
- **Placeholders.** Bold red; the LaTeX option `noplaceholders` turns any placeholder left into an error.
- **References.** ACS style with article titles and DOIs and superscript citations: `achemso.bst` with natbib in
  LaTeX, without natbib's 1 pt kern before the number; in Word, `word/preprint-style-acs.csl`, derived from the CSL
  "American Chemical Society" style so that it writes the same text. Reference list 8 / 10 pt, ragged right, the
  number in parentheses hanging.
- **Floats (LaTeX).** Up to 90 % of a page for floats at the top, at least 7 % text, float pages at least 80 % full
  and filled from the top. `\raggedbottom`.
- **Distribution.** Projects copy the files pinned to a tag; each file names its version; `SHA256SUMS` lists the
  checksums of the four distributed files (the class, two templates, the citation style).
- **Versions.** Semantic versions with tags `vX.Y.Z`. A change that alters how an existing document looks is at
  least a minor version.

## Provisional

- Header and footer distances in Word (10.65 and 13.2 mm) are measured so that the baselines fall where LaTeX puts
  them; they depend on how Word places a line of exact height, measured with Word for Mac in December 2026.
- Lists: 5 mm indent, no space between items, 4 pt above and below the list in LaTeX.
- The Word paragraph style Bibliography for lists inserted by Zotero: not yet tested inside Zotero.

## To be decided

- Maths font in Word: Cambria Math (every Word has it) or STIX Two Math (closer to Times). Cambria Math for now.
- A style for footnotes beyond their size (8 / 10 pt).
- A thesis or report variant.

## Decision log

- 2026-12-27: name, scope and licence; a class of its own on top of `article`, not REVTeX; pdfLaTeX with TeX Gyre
  Termes, newtxmath and TeX Gyre Heros, Times New Roman and Arial in Word; A4 by default with a letter option; two
  columns of about 85 mm in a text block of about 178 mm; 10 / 12 pt body; captions and tables 8 pt sans-serif;
  numbered sans-serif headings; references with achemso.bst and a matching Zotero style; versions pinned by
  copying files, with checksums.
- 2026-12-27, in building version 0.1.0: text block 177.8 mm with a 7.8 mm gutter; 59 / 55 lines; internal links
  black; code in TeX Gyre Cursor and Courier New. (Superseded: Word templates for letter paper as separate files;
  in the supplement templates a Keywords line whose border is the rule under the title block.)
- 2026-12-27: in Word a CSL style derived from the CSL "American Chemical Society" style that matches achemso.bst,
  rather than moving LaTeX towards the CSL repository's details. The CSL file keeps its CC BY-SA 3.0 licence.
- 2026-12-27: no summary or "Significance" box: a preprint does not need one.
- 2026-12-27: the supplement as wide as the main text, one column of 177.8 mm, without abstract or keywords.
- 2026-12-27, after an editorial review: the supplement body 11 / 14 pt (10 / 13 gave 125 to 135 characters a
  line); narrow floats in the supplement flush left with captions as wide as they are; heading 1 12 / 14 pt; a
  date and version line, optional ORCID iDs and an optional page-1 notice; no article-type label; statements
  after the conclusions in the order above; `\frenchspacing`; no kern before superscript citations; bold caption
  numbers in Word. Removed for simplicity: the one-column draft option (no Word twin, and the source of a fault
  that moved full-width floats into the margin), the letter-paper Word templates (LaTeX keeps `letterpaper`), and
  the `cleveref` option (cleveref is always loaded). The option `final` is renamed `noplaceholders`, because
  `final` is a standard LaTeX option. A check that every word of the example PDFs lies inside the text block.
- 2026-12-27, for version 0.1.1: narrow floats in the supplement centred, with captions as wide as the float and
  centred with it (a caption of one line centred, a longer one justified); supersedes "flush left" above.
