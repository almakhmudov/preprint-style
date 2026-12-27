# Changelog

Versions follow [semantic versioning](https://semver.org). A change that alters how an existing document looks is at
least a minor version.

## 0.1.0 (unreleased)

First version.

- LaTeX class `preprintstyle.cls` on top of `article`: two columns of 85 mm in a 177.8 mm text block, or one column
  of 140 mm; A4 or US letter; options `si`, `lineno`, `final` and `cleveref`; title block with affiliations and the
  corresponding author, abstract and keywords across the full width; numbered sans-serif headings; 8 pt sans-serif
  captions and tables with booktabs rules; `\ph`, `\panel` and `\summarybox`; ACS references with titles and DOIs
  through achemso; PDF title and authors from the title block.
- Word templates with the same layout and styles, written by `tools/build_dotx.py`: A4 and letter, two columns and
  supplementary information. `tools/check_dotx.py` lists every style and the sections.
- Examples in LaTeX and Word with dummy content and two figures drawn with figure-style v0.3.0; the Word example
  exported to PDF by Word.
- `SHA256SUMS` for the five distributed files, `tools/checksums.py` to write and verify it.
- Checks on GitHub Actions: LaTeX examples and option variants with TeX Live, reproducible Word templates.
