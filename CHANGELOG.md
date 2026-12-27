# Changelog

Versions follow [semantic versioning](https://semver.org). A change that alters how an existing document looks is at
least a minor version.

## 0.1.2 (2026-12-28)

- Example figures drawn with figure-style v0.5.0: ticks 4 and 2 pt long, tick labels 4.5 pt from the axis, a colour
  bar without tick marks, and panel letters above the y-axis titles. The LaTeX and Word examples, their PDFs and the
  pictures in `docs/` built again. The class, the templates and the citation style are unchanged apart from their
  version.
- DOI of version 0.1.1 in `README.md` and `CITATION.cff`.

## 0.1.1 (2026-12-27)

- Example figures drawn with figure-style v0.4.0 (inward minor ticks, smooth heat map); every numeric axis starts
  and ends on a major tick, and nothing touches the frame. The LaTeX and Word examples, their PDFs and the pictures
  in `docs/` built again. The citation style is unchanged apart from its version.
- Supplement: figures and tables narrower than the text block are centred, in LaTeX and Word, with captions as wide
  as the float; a caption of one line is centred (`singlelinecheck` in the class with `si`), a longer one justified
  with its last line flush left. The Word supplement template centres figures.
- Checks on GitHub Actions install `texlive-publishers` and `texlive-plain-generic`; `tools/check_latex.py` prints
  the LaTeX errors when latexmk fails.
- Zenodo DOIs of version 0.1.0 and of all versions in `README.md` and `CITATION.cff`.

## 0.1.0 (2026-12-27)

First version.

- LaTeX class `preprintstyle.cls` on top of `article`: two columns of 85 mm in a 177.8 mm text block; A4 or US
  letter; options `si` (one column across the block, body 11 / 14 pt, no abstract), `lineno` and `noplaceholders`;
  title block with affiliations, the corresponding author, optional ORCID iDs (`\orcid`) and a date line
  (`\version`, `\date`); abstract and keywords across the full width; an optional notice above the page number on
  page 1 (`\preprintnotice`); numbered sans-serif headings; 8 pt sans-serif captions and tables with booktabs rules;
  `\ph` and `\panel`; cleveref; ACS references with titles and DOIs through achemso; PDF title and authors from
  the title block.
- Word templates `preprint-style.dotx` and `preprint-style-si.dotx` with the same layout and styles, written by
  `tools/build_dotx.py`; `tools/check_dotx.py` lists every style and the sections.
- Examples of the main text and the supplementary information in LaTeX and Word, with dummy content and two
  figures drawn with figure-style v0.3.0; the Word examples exported to PDF by Word, with title and authors written
  in by `tools/pdf_info.py`.
- Zotero citation style `word/preprint-style-acs.csl` ("ACS (preprint-style)", CC BY-SA 3.0), derived from the CSL
  "American Chemical Society" style so that Word references read as the LaTeX ones; `tools/check_csl.py` compares
  them entry by entry with pandoc.
- `SHA256SUMS` for the four distributed files, `tools/checksums.py` to write and verify it.
- Checks on GitHub Actions: LaTeX examples and option variants with TeX Live, every word of the example PDFs inside
  the text block (`tools/check_bbox.py`), the citation style, reproducible Word templates.
