# Changelog

Versions follow [semantic versioning](https://semver.org). A change that alters how an existing document looks is at
least a minor version.

## 0.1.0 (unreleased)

First version.

- LaTeX class `preprintstyle.cls` on top of `article`: two columns of 85 mm in a 177.8 mm text block, or one column
  of 140 mm for drafts; A4 or US letter; options `si` (one column across the block, 10 / 13 pt, no abstract),
  `lineno`, `final` and `cleveref`; title block with affiliations and the
  corresponding author, abstract and keywords across the full width; numbered sans-serif headings; 8 pt sans-serif
  captions and tables with booktabs rules; `\ph` and `\panel`; ACS references with titles and DOIs
  through achemso; PDF title and authors from the title block.
- Word templates with the same layout and styles, written by `tools/build_dotx.py`: A4 and letter, two columns and
  supplementary information; the style Table Caption keeps a caption with the table below it.
  `tools/check_dotx.py` lists every style and the sections.
- Examples of the main text and the supplementary information in LaTeX and Word, with dummy content and two
  figures drawn with figure-style v0.3.0; the Word examples exported to PDF by Word.
- Zotero citation style `word/preprint-style-acs.csl` ("ACS (preprint-style)", CC BY-SA 3.0), derived from the CSL
  "American Chemical Society" style so that Word references read as the LaTeX ones; `tools/check_csl.py` compares
  them entry by entry with pandoc.
- `SHA256SUMS` for the six distributed files, `tools/checksums.py` to write and verify it.
- Checks on GitHub Actions: LaTeX examples and option variants with TeX Live, reproducible Word templates.
